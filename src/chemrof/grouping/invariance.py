"""Representation invariance of grouping classification.

Whether a molecule belongs to a grouping class is a fact about the molecule, not
about how it happens to be written. This module writes each classification example
in other ways and checks that the evaluator's verdict does not change.

The variant kinds:

``renumber``
    the atoms in a random order (``Chem.RenumberAtoms``)
``kekule``
    alternating single and double bonds, aromatic flags cleared
    (``Chem.Kekulize(..., clearAromaticFlags=True)``), as a molfile reader gives
``aromatic``
    the Kekulé form re-aromatised (``Chem.SetAromaticity``)
``random_smiles``
    a non-canonical SMILES written from a random root atom, parsed again
``explicit_h``
    hydrogens as explicit atoms (``Chem.AddHs``)
``resonance``
    a delocalised positive charge drawn on each other atom that can carry it
    (:func:`chemrof.charge_scope.resonance_forms`); none for most molecules
``inchi``
    a round trip through standard InChI. InChI normalises tautomers and some
    charges, so this is a weaker check, reported apart from the others.

Which kinds run, how many random variants and the seed are set in the
``invariance:`` section of ``config.yaml``, read by :meth:`InvarianceConfig.load`.

>>> config = InvarianceConfig(n=2)
>>> [v.label for v in variants(Chem.MolFromSmiles("Oc1ccccc1"), config)]
['renumber#0', 'renumber#1', 'kekule', 'aromatic', 'random_smiles#0', 'random_smiles#1', 'explicit_h', 'inchi']

Variants are reproducible: the random ones depend only on the seed and the molecule.

>>> phenol = Chem.MolFromSmiles("Oc1ccccc1")
>>> [v.smiles for v in variants(phenol, config) if v.kind == "random_smiles"]
['c1(O)ccccc1', 'Oc1ccccc1']
>>> [v.smiles for v in variants(phenol, config) if v.kind == "random_smiles"]
['c1(O)ccccc1', 'Oc1ccccc1']
>>> next(v.smiles for v in variants(phenol, config) if v.kind == "kekule")
'OC1=CC=CC=C1'
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Literal, Optional

import yaml
from pydantic import BaseModel, ConfigDict
from rdkit import Chem

from chemrof.charge_scope import resonance_forms
from chemrof.grouping.evaluate import GroupingRegistry, metaclass_of, perceive_aromaticity

#: Section of config.yaml holding the invariance settings.
CONFIG_SECTION = "invariance"

VariantKind = Literal["renumber", "kekule", "aromatic", "random_smiles", "explicit_h", "resonance", "inchi"]
VARIANT_KINDS: tuple[str, ...] = ("renumber", "kekule", "aromatic", "random_smiles", "explicit_h", "resonance", "inchi")
#: Kinds that may legitimately change the molecule; their failures are reported apart.
WEAK_KINDS = frozenset({"inchi"})


class ExpectedFailure(BaseModel):
    """A known limitation: this example may change verdict under this variant kind."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    class_id: str
    example_entity: str
    variant: VariantKind
    note: str


class InvarianceConfig(BaseModel):
    """Which variants to generate, how many, and from which seed.

    >>> InvarianceConfig().variants[:2]
    ('renumber', 'kekule')
    >>> InvarianceConfig.load(None, n=3).n
    3
    >>> InvarianceConfig(variants=("rot13",))  # doctest: +ELLIPSIS
    Traceback (most recent call last):
    ...
    pydantic_core._pydantic_core.ValidationError: 1 validation error for InvarianceConfig
    ...
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    variants: tuple[VariantKind, ...] = VARIANT_KINDS  # type: ignore[assignment]
    #: Random renumberings and random SMILES per molecule.
    n: int = 5
    seed: int = 42
    #: Classification examples checked by the default test run (the full sweep checks all).
    sample: int = 60
    expected_failures: tuple[ExpectedFailure, ...] = ()

    @classmethod
    def load(cls, path: Optional[Path] = None, **overrides) -> "InvarianceConfig":
        """Read the ``invariance:`` section of a config file; *overrides* that are not None win."""
        data: dict = {}
        if path is not None:
            data = (yaml.safe_load(Path(path).read_text()) or {}).get(CONFIG_SECTION) or {}
        data.update({k: v for k, v in overrides.items() if v is not None})
        return cls.model_validate(data)

    def expected(self, class_id: str, example_entity: str, kind: str) -> Optional[ExpectedFailure]:
        """The expected-failure entry covering this example and variant kind, if any."""
        for e in self.expected_failures:
            if (e.class_id, e.example_entity, e.variant) == (class_id, example_entity, kind):
                return e
        return None


@dataclass(frozen=True)
class Variant:
    """One way of writing a molecule."""

    kind: str
    index: Optional[int]
    mol: Chem.Mol

    @property
    def label(self) -> str:
        return self.kind if self.index is None else f"{self.kind}#{self.index}"

    @property
    def smiles(self) -> str:
        """The variant as written: atom order and bond types kept (not canonical)."""
        return Chem.MolToSmiles(self.mol, canonical=False)


def _rng(mol: Chem.Mol, seed: int) -> random.Random:
    """A generator seeded by the config seed and the molecule, independent of run order."""
    return random.Random(f"{seed}:{Chem.MolToSmiles(mol)}")


def renumberings(mol: Chem.Mol, n: int, rng: random.Random) -> list[Chem.Mol]:
    """*n* copies of *mol* with the atoms in random orders.

    >>> [Chem.MolToSmiles(m) for m in renumberings(Chem.MolFromSmiles("CCO"), 2, random.Random(0))]
    ['CCO', 'CCO']
    """
    out = []
    for _ in range(n):
        order = list(range(mol.GetNumAtoms()))
        rng.shuffle(order)
        out.append(Chem.RenumberAtoms(mol, order))
    return out


def kekule_form(mol: Chem.Mol) -> Chem.Mol:
    """*mol* with Kekulé bonds and no aromatic flags.

    >>> m = kekule_form(Chem.MolFromSmiles("c1ccccc1"))
    >>> any(a.GetIsAromatic() for a in m.GetAtoms())
    False
    """
    m = Chem.Mol(mol)
    Chem.Kekulize(m, clearAromaticFlags=True)
    return m


def aromatic_form(mol: Chem.Mol) -> Chem.Mol:
    """The Kekulé form of *mol*, aromaticity perceived again (see ``perceive_aromaticity``).

    >>> Chem.MolToSmiles(aromatic_form(Chem.MolFromSmiles("C1=CC=CC=C1")), canonical=False)
    'c1ccccc1'
    """
    return perceive_aromaticity(kekule_form(mol))


def random_smiles(mol: Chem.Mol, n: int, rng: random.Random) -> list[str]:
    """*n* non-canonical SMILES of *mol*, each started from a random root atom.

    Uses RDKit's ``doRandom`` writer with a seed, so the strings are reproducible.

    >>> sorted({Chem.CanonSmiles(s) for s in random_smiles(Chem.MolFromSmiles("OCC=C"), 4, random.Random(1))})
    ['C=CCO']
    """
    return list(Chem.MolToRandomSmilesVect(mol, n, randomSeed=rng.randrange(2**31)))


def inchi_round_trip(mol: Chem.Mol) -> Optional[Chem.Mol]:
    """*mol* written as standard InChI and read back; None if InChI cannot represent it.

    >>> Chem.MolToSmiles(inchi_round_trip(Chem.MolFromSmiles("CC(=O)[O-].[Na+]")))
    'CC(=O)[O-].[Na+]'
    >>> inchi_round_trip(Chem.MolFromSmiles("*CC")) is None  # R groups have no InChI
    True
    """
    inchi = Chem.MolToInchi(mol)
    if not inchi:
        return None
    return Chem.MolFromInchi(inchi)


def variants(mol: Chem.Mol, config: InvarianceConfig) -> Iterator[Variant]:
    """The variants of *mol* that *config* asks for, in the order of ``VARIANT_KINDS``."""
    rng = _rng(mol, config.seed)
    kinds = set(config.variants)
    if "renumber" in kinds:
        for i, m in enumerate(renumberings(mol, config.n, rng)):
            yield Variant("renumber", i, m)
    if "kekule" in kinds:
        yield Variant("kekule", None, kekule_form(mol))
    if "aromatic" in kinds:
        yield Variant("aromatic", None, aromatic_form(mol))
    if "random_smiles" in kinds:
        for i, s in enumerate(random_smiles(mol, config.n, rng)):
            yield Variant("random_smiles", i, Chem.MolFromSmiles(s))
    if "explicit_h" in kinds:
        yield Variant("explicit_h", None, Chem.AddHs(mol))
    if "resonance" in kinds:
        for i, m in enumerate(resonance_forms(mol)):
            yield Variant("resonance", i, m)
    if "inchi" in kinds:
        m = inchi_round_trip(mol)
        if m is not None:
            yield Variant("inchi", None, m)


def classification_examples(registry: GroupingRegistry, class_ids: Optional[set[str]] = None) -> list[tuple[str, dict]]:
    """Every (class id, classification example) pair, optionally for some classes only."""
    return [
        (class_id, ex)
        for class_id, d in registry.definitions.items()
        if class_ids is None or class_id in class_ids
        for ex in d.get("classification_examples", [])
    ]


def sample_examples(pairs: list[tuple[str, dict]], k: int, seed: int) -> list[tuple[str, dict]]:
    """A reproducible sample of *k* pairs (all of them if there are fewer).

    >>> sample_examples([("a", {}), ("b", {}), ("c", {})], 2, 0)
    [('b', {}), ('c', {})]
    """
    if k >= len(pairs):
        return list(pairs)
    picked = sorted(random.Random(seed).sample(range(len(pairs)), k))
    return [pairs[i] for i in picked]


def check_example(registry: GroupingRegistry, class_id: str, example: dict, config: InvarianceConfig) -> list[dict]:
    """Compare the verdict on every variant of one example with the verdict on the original.

    ``status`` is ``pass``, ``FAIL`` (a main-check variant changed the verdict),
    ``weak_fail`` (only the InChI round trip did) or ``expected_fail`` (a configured,
    annotated limitation).

    *registry* must be built with ``cache=False``; with the cache on, variants with
    the same canonical SMILES would reuse the original's verdict.
    """
    if registry.cache:
        raise ValueError("check_example needs a registry built with cache=False")
    d = registry.definitions[class_id]
    mol = Chem.MolFromSmiles(example["smiles_string"])
    original = registry.is_member_mol(class_id, mol)
    rows = []
    for v in variants(mol, config):
        got = registry.is_member_mol(class_id, v.mol)
        entity = example.get("example_entity", "")
        if got == original:
            status = "pass"
        elif config.expected(class_id, entity, v.kind):
            status = "expected_fail"
        elif v.kind in WEAK_KINDS:
            status = "weak_fail"
        else:
            status = "FAIL"
        rows.append({
            "class_id": class_id,
            "class_name": d.get("name", ""),
            "metaclass": metaclass_of(d),
            "example_entity": entity,
            "example_name": example.get("name", ""),
            "smiles": example["smiles_string"],
            "variant": v.label,
            "variant_kind": v.kind,
            "variant_smiles": v.smiles,
            "original_member": original,
            "variant_member": got,
            "status": status,
        })
    return rows


def check_invariance(
    registry: GroupingRegistry,
    config: InvarianceConfig,
    class_ids: Optional[set[str]] = None,
    sample: Optional[int] = None,
) -> list[dict]:
    """Check every (or a sample of) classification example under every configured variant."""
    pairs = classification_examples(registry, class_ids)
    if sample is not None:
        pairs = sample_examples(pairs, sample, config.seed)
    return [row for class_id, ex in pairs for row in check_example(registry, class_id, ex, config)]
