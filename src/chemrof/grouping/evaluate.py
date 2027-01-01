"""Evaluate declarative grouping class definitions against structures.

A grouping definition is pure data: an instance of a ChEMROF grouping metaclass
(GroupingBySmarts, GroupingByGenusAndRangeRestriction, AcidAnionGroupingClass, ...)
loaded from YAML. :class:`GroupingRegistry` holds a set of such definitions, resolves
genus references between them, and decides membership of a molecule.

>>> reg = GroupingRegistry([
...     {"id": "CHEBI:46883", "type": "MolecularComponentGroupingClass", "smarts_string": "[CX3](=O)[OX2H1]"},
...     {"id": "CHEBI:33575", "type": "GroupingBySmarts", "genus": "CHEBI:23367",
...      "smarts_string": "[CX3](=O)[OX2H1]"},
...     {"id": "CHEBI:35692", "type": "GroupingByGenusAndGroupCount", "genus": "CHEBI:33575",
...      "counted_group": "CHEBI:46883", "min_value": 2, "max_value": 2},
...     {"id": "CHEBI:28965x", "type": "AcidAnionGroupingClass", "conjugate_base_of": "CHEBI:35692"},
... ])
>>> reg.is_member("CHEBI:35692", "OC(=O)CCC(O)=O")  # succinic acid
True
>>> reg.is_member("CHEBI:35692", "CC(O)=O")  # acetic acid: one carboxy group
False

Acid/base groupings are charge-agnostic about the grouping they refer to: the
molecule is neutralised and the neutral parent is tested.

>>> reg.is_member("CHEBI:28965x", "[O-]C(=O)CCC([O-])=O")  # succinate(2-)
True
>>> reg.is_member("CHEBI:28965x", "OC(=O)CCC(O)=O")  # the acid itself is not an anion
False
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Iterable, Optional

import yaml
from rdkit import Chem

from chemrof.charge_scope import neutral_parent, principal_form, same_protons
from chemrof.grouping.properties import PropertyValue, compute_property

#: Classes treated as satisfied by every molecule (the top of the genus chains).
ROOT_CLASSES = frozenset({"CHEBI:23367"})  # molecular entity

#: Grouping metaclasses this evaluator understands, mapped to their YAML file prefix.
METACLASSES = (
    "GroupingBySmarts",
    "GroupingByGenusAndRangeRestriction",
    "GroupingByGenusAndPropertyValue",
    "GroupingByGenusAndGroupCount",
    "GroupingByGenusAndDifferentiae",
    "GroupingByIntersection",
    "GroupingByUnion",
    "GroupingByGenusAndComponent",
    "AcidAnionGroupingClass",
    "BaseCationGroupingClass",
    "ZwitterionGroupingClass",
    "MolecularComponentGroupingClass",
)


@lru_cache(maxsize=None)
def _smarts(pattern: str) -> Chem.Mol:
    mol = Chem.MolFromSmarts(pattern)
    if mol is None:
        raise ValueError(f"invalid SMARTS: {pattern}")
    return mol


def standard_form(mol: Chem.Mol) -> Chem.Mol:
    """The representation grouping definitions are written against.

    SMARTS patterns and properties assume implicit hydrogens and RDKit's aromaticity
    model. A molecule can arrive written otherwise: Kekulé bonds from a molfile,
    hydrogens as explicit atoms, aromatic flags from another toolkit. Hydrogens are
    made implicit and aromaticity is perceived again, and a delocalised positive charge
    is put where :func:`chemrof.charge_scope.principal_form` has it, so the verdict does
    not depend on how the molecule was written or which resonance form was drawn.

    >>> kekule = Chem.MolFromSmiles("OC1=CC=CC=C1", sanitize=False)
    >>> Chem.MolToSmiles(standard_form(kekule))
    'Oc1ccccc1'
    >>> Chem.MolToSmiles(standard_form(Chem.AddHs(Chem.MolFromSmiles("[NH3+]CC(=O)O"))))
    '[NH3+]CC(=O)O'
    >>> Chem.MolToSmiles(standard_form(Chem.MolFromSmiles("CN1C=CC(=[NH+]C)C=C1")))
    'CNc1cc[n+](C)cc1'
    """
    return principal_form(perceive_aromaticity(Chem.RemoveHs(mol)))


def perceive_aromaticity(mol: Chem.Mol) -> Chem.Mol:
    """A copy of *mol* with aromaticity perceived afresh by RDKit's model.

    Aromatic flags already set are discarded first (they may come from another
    model). The hydrogen counts of the Kekulé form are then fixed on the atoms: an
    aromatic nitrogen whose hydrogen is left implicit loses it on re-perception, as
    the ``[nH]`` of adenine would, and the molecule can no longer be sanitized.

    >>> m = perceive_aromaticity(Chem.MolFromSmiles("Nc1ncnc2[nH]cnc12"))
    >>> Chem.MolToSmiles(m)
    'Nc1ncnc2[nH]cnc12'
    >>> Chem.MolToSmiles(Chem.MolFromSmiles(Chem.MolToSmiles(m)))  # still a valid molecule
    'Nc1ncnc2[nH]cnc12'
    """
    m = Chem.Mol(mol)
    Chem.Kekulize(m, clearAromaticFlags=True)
    for atom in m.GetAtoms():
        atom.SetNumExplicitHs(atom.GetTotalNumHs())
        atom.SetNoImplicit(True)
    m.UpdatePropertyCache()
    Chem.SetAromaticity(m)
    return m


def _norm(value: PropertyValue) -> str:
    """Normalise a computed property value for comparison with a YAML literal.

    >>> _norm(True), _norm(16), _norm("even")
    ('true', '16', 'even')
    """
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _in_range(value: PropertyValue, lo: Optional[int], hi: Optional[int]) -> bool:
    if value is None or isinstance(value, (bool, str)):
        return False
    return (lo is None or value >= lo) and (hi is None or value <= hi)


def metaclass_of(definition: dict) -> str:
    """The metaclass name of a definition, from its ``type`` (with or without prefix)."""
    return definition["type"].split(":")[-1]


class GroupingRegistry:
    """A set of grouping definitions that can classify molecules."""

    def __init__(self, definitions: Iterable[dict], cache: bool = True):
        self.definitions: dict[str, dict] = {}
        #: Reuse verdicts for molecules with the same canonical SMILES. Turn off to
        #: evaluate each representation afresh (see chemrof.grouping.invariance).
        self.cache = cache
        for d in definitions:
            if metaclass_of(d) not in METACLASSES:
                raise ValueError(f"{d['id']}: unsupported metaclass {d['type']}")
            self.definitions[d["id"]] = d
        self._cache: dict[tuple[str, str], bool] = {}
        self._components: dict[str, list[tuple[Chem.Mol, str]]] = {}

    @classmethod
    def from_directory(cls, directory: Path, cache: bool = True) -> "GroupingRegistry":
        """Load every ``<Metaclass>-<name>.yaml`` file for a supported metaclass."""
        return cls(load_definitions(directory), cache=cache)

    def classes(self) -> list[str]:
        """IDs of molecule grouping classes (counted groups excluded)."""
        return [
            k for k, d in self.definitions.items() if metaclass_of(d) != "MolecularComponentGroupingClass"
        ]

    def is_member(self, class_id: str, smiles: str) -> bool:
        """Decide whether the molecule written as *smiles* is a member of *class_id*."""
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            raise ValueError(f"cannot parse SMILES: {smiles}")
        return self.is_member_mol(class_id, mol)

    def is_member_mol(self, class_id: str, mol: Chem.Mol) -> bool:
        """Decide whether *mol* is a member of *class_id*, however it is written (see :func:`standard_form`)."""
        mol = standard_form(mol)
        return self._member(class_id, mol, Chem.MolToSmiles(mol))

    def _member(self, class_id: str, mol: Chem.Mol, key: str) -> bool:
        if class_id in ROOT_CLASSES:
            return True
        if not self.cache:
            return self._evaluate(self._definition(class_id), mol, key)
        if (class_id, key) not in self._cache:
            self._cache[(class_id, key)] = self._evaluate(self._definition(class_id), mol, key)
        return self._cache[(class_id, key)]

    def _definition(self, class_id: str) -> dict:
        if class_id not in self.definitions:
            raise KeyError(f"no definition for {class_id}")
        return self.definitions[class_id]

    def count_group(self, group_id: str, mol: Chem.Mol) -> int:
        """Occurrences of a counted group: distinct atoms matching its SMARTS's first atom.

        >>> reg = GroupingRegistry([{"id": "g", "type": "MolecularComponentGroupingClass",
        ...                          "smarts_string": "[OX2H][CX4]"}])
        >>> reg.count_group("g", Chem.MolFromSmiles("OCC(O)CO"))  # glycerol
        3
        """
        pattern = _smarts(self._definition(group_id)["smarts_string"])
        matches = mol.GetSubstructMatches(pattern, uniquify=True, maxMatches=100000)
        return len({m[0] for m in matches})

    def _genus(self, d: dict, mol: Chem.Mol, key: str) -> bool:
        return self._member(d["genus"], mol, key)

    def _differentia(self, diff: dict, mol: Chem.Mol) -> bool:
        lo, hi = diff.get("min_value"), diff.get("max_value")
        if diff.get("counted_group"):
            return _in_range(self.count_group(diff["counted_group"], mol), lo, hi)
        value = compute_property(diff["on_property"], mol)
        if diff.get("value") is not None:
            return value is not None and _norm(value) == str(diff["value"]).lower()
        return _in_range(value, lo, hi)

    def _evaluate(self, d: dict, mol: Chem.Mol, key: str) -> bool:
        if "predicate" in d or any("predicate" in diff for diff in d.get("differentiae", [])):
            raise ValueError("A versioned predicate requires a matching external evaluator")
        kind = metaclass_of(d)
        if kind == "GroupingBySmarts":
            pattern = _smarts(d["smarts_string"])
            return mol.HasSubstructMatch(pattern, useChirality=True) and self._genus(d, mol, key)
        if kind in ("GroupingByGenusAndRangeRestriction", "GroupingByGenusAndPropertyValue"):
            return self._differentia(d, mol) and self._genus(d, mol, key)
        if kind == "GroupingByGenusAndGroupCount":
            return self._differentia(d, mol) and self._genus(d, mol, key)
        if kind == "GroupingByGenusAndDifferentiae":
            return all(self._differentia(x, mol) for x in d["differentiae"]) and self._genus(d, mol, key)
        if kind == "GroupingByIntersection":
            return all(self._member(c, mol, key) for c in d["intersection_of_classes"])
        if kind == "GroupingByUnion":
            return any(self._member(c, mol, key) for c in d["union_of_classes"])
        if kind == "GroupingByGenusAndComponent":
            return self._genus(d, mol, key) and any(
                self._member(d["component_in_class"], m, state) for m, state in self._parts(mol, key))
        if kind in ("AcidAnionGroupingClass", "BaseCationGroupingClass", "ZwitterionGroupingClass"):
            return self._protonation_state(d, kind, mol)
        raise ValueError(f"{d['id']}: {kind} is not a molecule grouping")

    def _parts(self, mol: Chem.Mol, key: str) -> list[tuple[Chem.Mol, str]]:
        """:func:`components` with their SMILES, remembered for the molecules seen."""
        if key not in self._components:
            self._components[key] = [(m, Chem.MolToSmiles(m)) for m in components(mol)]
        return self._components[key]

    def _protonation_state(self, d: dict, kind: str, mol: Chem.Mol) -> bool:
        parent = neutral_parent(mol)
        charge, parent_charge = Chem.GetFormalCharge(mol), Chem.GetFormalCharge(parent)
        if kind == "AcidAnionGroupingClass":
            ok, ref = charge < parent_charge, d["conjugate_base_of"]
        elif kind == "BaseCationGroupingClass":
            ok, ref = charge > parent_charge, d["conjugate_acid_of"]
        else:
            charges = [a.GetFormalCharge() for a in mol.GetAtoms()]
            ok = charge == 0 and any(c > 0 for c in charges) and any(c < 0 for c in charges)
            ok, ref = ok and not same_protons(mol, parent), d["zwitterion_of"]
        return ok and self._member(ref, parent, Chem.MolToSmiles(parent))


def components(mol: Chem.Mol) -> list[Chem.Mol]:
    """The components of *mol*, each as it is: an acetate ion stays an ion, as ``has part`` says in OWL.

    >>> [Chem.MolToSmiles(m) for m in components(Chem.MolFromSmiles("CC(=O)[O-].[Na+]"))]
    ['CC(=O)[O-]', '[Na+]']
    """
    return list(Chem.GetMolFrags(mol, asMols=True))


def load_definitions(directory: Path) -> list[dict]:
    """Read grouping definitions from ``<Metaclass>-<name>.yaml`` files in *directory*.

    The metaclass is taken from the filename (as ``linkml-run-examples`` does) unless
    the file declares a ``type``.
    """
    definitions = []
    for path in sorted(Path(directory).glob("*.yaml")):
        metaclass = path.name.split("-", 1)[0]
        if metaclass not in METACLASSES:
            continue
        d = yaml.safe_load(path.read_text())
        d.setdefault("type", metaclass)
        definitions.append(d)
    return definitions


def check_examples(registry: GroupingRegistry) -> list[dict]:
    """Evaluate every classification example; one result row per example.

    ``status`` is ``pass`` when the definition agrees with ``expected_member``,
    ``known_disagreement`` when it disagrees and the example says so, and
    ``FAIL`` otherwise (including a recorded disagreement that no longer occurs).
    """
    rows = []
    for class_id, d in registry.definitions.items():
        for ex in d.get("classification_examples", []):
            got = registry.is_member(class_id, ex["smiles_string"])
            expected = bool(ex["expected_member"])
            flagged = bool(ex.get("known_definition_disagreement"))
            if got == expected and not flagged:
                status = "pass"
            elif got != expected and flagged:
                status = "known_disagreement"
            else:
                status = "FAIL"
            rows.append({
                "class_id": class_id,
                "class_name": d.get("name", ""),
                "metaclass": metaclass_of(d),
                "example_entity": ex.get("example_entity", ""),
                "example_name": ex.get("name", ""),
                "expected_member": expected,
                "evaluated_member": got,
                "status": status,
            })
    return rows
