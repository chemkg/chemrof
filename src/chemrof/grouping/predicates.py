"""Shared structural predicates for grouping differentiae that ChEMROF has no slot for.

A grouping definition is data. Its differentiae normally name ChEMROF slots
(``chemrof:carbon_number``), computed in :mod:`chemrof.grouping.properties`: **tier 1**.
When a class needs a structural feature the schema does not name, the differentia may
name a predicate from this library instead, in the same ``on_property`` slot: **tier 2**.
The genus is still inherited from the definition's ``genus``, so a predicate says only
what distinguishes the class, never the whole class.

Rules for this file:

- A predicate describes a structural feature that several classes could use. It is not
  named after a class.
- Predicates are built by composing the classes below (:class:`Has`, :class:`Count`,
  :class:`AllOf`, :class:`AnyOf`, :class:`Not`).
- Free code goes in :class:`FreeCode`, which makes every definition using it **tier 3**.

Predicates are looked up by local name, so the prefix a definition writes them with is
not fixed here.

>>> hydroxy = Count("[OX2H]")
>>> hydroxy(Chem.MolFromSmiles("OCC(O)CO"))
3
>>> AllOf(Has("[OX2H]"), Not(Has("a")))(Chem.MolFromSmiles("Oc1ccccc1"))
False
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Callable, Union

from rdkit import Chem

from chemrof.charge_scope import entity_form


@lru_cache(maxsize=None)
def pattern(smarts: str) -> Chem.Mol:
    """The compiled query for *smarts*."""
    query = Chem.MolFromSmarts(smarts)
    if query is None:
        raise ValueError(f"invalid SMARTS: {smarts}")
    return query


class Predicate:
    """A named feature of a molecule: true/false, or a number to restrict to a range."""

    #: 2 for compositions of library predicates, 3 for free code
    tier = 2

    def __call__(self, mol: Chem.Mol) -> Union[bool, int]:
        raise NotImplementedError


@dataclass(frozen=True)
class Has(Predicate):
    """The molecule matches a SMARTS pattern."""

    smarts: str

    def __call__(self, mol: Chem.Mol) -> bool:
        return mol.HasSubstructMatch(pattern(self.smarts), useChirality=True)


@dataclass(frozen=True)
class Count(Predicate):
    """Distinct atoms matching the first atom of a SMARTS pattern."""

    smarts: str

    def __call__(self, mol: Chem.Mol) -> int:
        matches = mol.GetSubstructMatches(pattern(self.smarts), uniquify=False, maxMatches=100000)
        return len({m[0] for m in matches})


@dataclass(frozen=True)
class ComponentCount(Predicate):
    """Number of covalently separate components, so more than one for a salt, solvate or mixture.

    >>> ComponentCount()(Chem.MolFromSmiles("CC(=O)[O-].[Na+]"))
    2
    """

    def __call__(self, mol: Chem.Mol) -> int:
        return len(Chem.GetMolFrags(mol))


@dataclass(frozen=True)
class RingSystemSize(Predicate):
    """Rings in the largest fused ring system: rings joined by a shared bond, or by a bridge.

    With *all_carbon*, only systems made of carbon alone are counted.

    >>> RingSystemSize()(Chem.MolFromSmiles("c1ccc2ccccc2c1-c1ccccc1"))
    2
    >>> RingSystemSize(all_carbon=True)(Chem.MolFromSmiles("c1ccc2[nH]ccc2c1"))
    0
    """

    all_carbon: bool = False

    def __call__(self, mol: Chem.Mol) -> int:
        info = mol.GetRingInfo()
        systems: list[tuple[set[int], set[int], int]] = []
        for atoms, bonds in zip(info.AtomRings(), info.BondRings()):
            joined = [s for s in systems if s[1] & set(bonds)]
            systems = [s for s in systems if not s[1] & set(bonds)]
            systems.append((set(atoms).union(*(s[0] for s in joined)), set(bonds).union(*(s[1] for s in joined)), 1 + sum(s[2] for s in joined)))
        return max((n for atoms, _, n in systems
                    if not self.all_carbon or all(mol.GetAtomWithIdx(i).GetAtomicNum() == 6 for i in atoms)), default=0)


@dataclass(frozen=True)
class InForm(Predicate):
    """The entity has one of the charge forms or compositions of :mod:`chemrof.charge_scope`.

    >>> InForm(("NEUTRAL",))(Chem.MolFromSmiles("CC(=O)[O-]")), InForm(("SALT",))(Chem.MolFromSmiles("CC(=O)[O-].[Na+]"))
    (False, True)
    """

    forms: tuple[str, ...]

    def __call__(self, mol: Chem.Mol) -> bool:
        return entity_form(mol) in self.forms


class AllOf(Predicate):
    """Every part holds."""

    def __init__(self, *parts: Predicate):
        self.parts = parts
        self.tier = max(p.tier for p in parts)

    def __call__(self, mol: Chem.Mol) -> bool:
        return all(p(mol) for p in self.parts)


class AnyOf(AllOf):
    """At least one part holds."""

    def __call__(self, mol: Chem.Mol) -> bool:
        return any(p(mol) for p in self.parts)


class Not(Predicate):
    """The part does not hold."""

    def __init__(self, part: Predicate):
        self.part = part
        self.tier = part.tier

    def __call__(self, mol: Chem.Mol) -> bool:
        return not self.part(mol)


@dataclass(frozen=True)
class FreeCode(Predicate):
    """Tier 3 escape hatch: arbitrary code, with the reason no composition works."""

    function: Callable[[Chem.Mol], Union[bool, int]]
    reason: str
    tier = 3

    def __call__(self, mol: Chem.Mol) -> Union[bool, int]:
        return self.function(mol)


#: Local name -> predicate.
PREDICATES: dict[str, Predicate] = {
    "is_neutral_form": InForm(("NEUTRAL",)),
    "is_neutral_form_or_permanent_ion": InForm(("NEUTRAL", "PERMANENT_ION")),
    "is_salt": InForm(("SALT", "PERMANENT_ION_SALT")),
    "is_ordinary_salt": InForm(("SALT",)),
    "is_permanent_ion_salt": InForm(("PERMANENT_ION_SALT",)),
    "is_solvate": InForm(("SOLVATE",)),
    "is_mixture": InForm(("MIXTURE", "DETACHED_PROTON")),
    "component_count": ComponentCount(),
    "fused_ring_system_size": RingSystemSize(),
    "carbocyclic_ring_system_size": RingSystemSize(all_carbon=True),
}


def local_name(curie: str) -> str:
    """
    >>> local_name("chemrof:has_macrocycle")
    'has_macrocycle'
    """
    return curie.split(":", 1)[-1]
