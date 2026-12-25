"""Compute the named ChEMROF properties that grouping definitions restrict.

Grouping class definitions (see ``chemrof.yaml``: GroupingByGenusAndRangeRestriction,
GroupingByGenusAndPropertyValue, GroupingByGenusAndDifferentiae) contain no code; they
name a ChEMROF property (``chemrof:carbon_number``) and a value or range. This module
is the one place where those properties are computed from a structure, using RDKit.

Whole-molecule properties:

>>> from rdkit import Chem
>>> m = Chem.MolFromSmiles("CCCCCCCCCCCCCCCC(=O)O")  # palmitic acid
>>> compute_property("chemrof:carbon_atom_count", m)
16
>>> compute_property("chemrof:heteroatom_count", m)
2
>>> compute_property("chemrof:elemental_charge", Chem.MolFromSmiles("CC(=O)[O-]"))
-1

Characteristic-chain properties are computed on the carbon skeleton attached to the
acyl carbon, so the CoA part of an acyl-CoA or the glycerol of a monoacylglycerol is
not counted:

>>> compute_property("chemrof:carbon_number", m)
16
>>> compute_property("chemrof:carbon_number_parity", m)
'even'
>>> oleic = Chem.MolFromSmiles("CCCCCCCC/C=C\\\\CCCCCCCC(=O)O")
>>> compute_property("chemrof:carbon_carbon_double_bond_number", oleic)
1
>>> compute_property("chemrof:is_branched", Chem.MolFromSmiles("CC(C)CC(=O)O"))  # isovaleric acid
True
>>> acetyl_coa = Chem.MolFromSmiles(
...     "CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H]"
...     "(n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O")
>>> compute_property("chemrof:carbon_number", acetyl_coa)
2

A chain property is undefined (None) when a molecule has more than one acyl chain:

>>> print(compute_property("chemrof:carbon_number", Chem.MolFromSmiles("CCCC(=O)OCC(COC(=O)CC)O")))
None
"""

from __future__ import annotations

from functools import lru_cache
from typing import Callable, Optional, Union

from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

from chemrof.grouping.predicates import PREDICATES, local_name

PropertyValue = Union[int, bool, str, None]

# The carbonyl carbon of a carboxylic acid, carboxylate, carboxylic ester or thioester
# (bonded to carbon, or a formyl CH). Amides are excluded so that the pantetheine amides
# of coenzyme A do not count as acyl chains.
ACYL_CARBON_SMARTS = (
    "[CX3;$(C[#6]),$([CH1])](=[OX1])"
    "[$([OX2H1]),$([OX1-]),$([OX2][#6]),$([SX2][#6])]"
)


@lru_cache(maxsize=None)
def _acyl_pattern() -> Chem.Mol:
    return Chem.MolFromSmarts(ACYL_CARBON_SMARTS)


def _carbon_component(mol: Chem.Mol, start: int) -> frozenset[int]:
    """Carbon atoms reachable from *start* through carbon-carbon bonds."""
    seen = {start}
    stack = [start]
    while stack:
        atom = mol.GetAtomWithIdx(stack.pop())
        for nbr in atom.GetNeighbors():
            if nbr.GetAtomicNum() == 6 and nbr.GetIdx() not in seen:
                seen.add(nbr.GetIdx())
                stack.append(nbr.GetIdx())
    return frozenset(seen)


def characteristic_chain(mol: Chem.Mol) -> Optional[frozenset[int]]:
    """Atom indices of the characteristic (acyl) carbon chain, or None.

    >>> sorted(characteristic_chain(Chem.MolFromSmiles("CCC(=O)O")))
    [0, 1, 2]
    >>> characteristic_chain(Chem.MolFromSmiles("CCO")) is None  # no acyl group
    True
    >>> len(characteristic_chain(Chem.MolFromSmiles("OC(=O)CCCCC(O)=O")))  # one chain, two acyl ends
    6
    """
    anchors = {match[0] for match in mol.GetSubstructMatches(_acyl_pattern())}
    components = {_carbon_component(mol, a) for a in anchors}
    if len(components) != 1:
        return None
    return next(iter(components))


def _longest_chain_carbon_number(mol: Chem.Mol) -> Optional[int]:
    """Carbons in the largest acyl carbon skeleton, or None with no acyl group.

    Unlike ``carbon_number`` this stays defined when a molecule has several acyl
    groups on separate skeletons, as a cysteinyl-glycine conjugate of a C20 acid has.

    >>> _longest_chain_carbon_number(Chem.MolFromSmiles("CCCCCC(SCC(N)C(=O)NCC(=O)O)CCCCC(=O)O"))
    11
    >>> _longest_chain_carbon_number(Chem.MolFromSmiles("CCO")) is None
    True
    """
    anchors = {match[0] for match in mol.GetSubstructMatches(_acyl_pattern())}
    return max((len(_carbon_component(mol, a)) for a in anchors), default=None)


def _chain_bond_count(mol: Chem.Mol, bond_type: Chem.BondType) -> Optional[int]:
    chain = characteristic_chain(mol)
    if chain is None:
        return None
    return sum(
        1
        for b in mol.GetBonds()
        if b.GetBondType() == bond_type
        and b.GetBeginAtomIdx() in chain
        and b.GetEndAtomIdx() in chain
    )


def _carbon_number(mol: Chem.Mol) -> Optional[int]:
    chain = characteristic_chain(mol)
    return None if chain is None else len(chain)


def _carbon_number_parity(mol: Chem.Mol) -> Optional[str]:
    n = _carbon_number(mol)
    return None if n is None else ("even" if n % 2 == 0 else "odd")


def _is_branched(mol: Chem.Mol) -> Optional[bool]:
    """True if any chain carbon has three or more chain-carbon neighbours.

    >>> _is_branched(Chem.MolFromSmiles("CCCCC(=O)O"))
    False
    """
    chain = characteristic_chain(mol)
    if chain is None:
        return None
    for idx in chain:
        n = sum(1 for nbr in mol.GetAtomWithIdx(idx).GetNeighbors() if nbr.GetIdx() in chain)
        if n > 2:
            return True
    return False


def _heterocyclic_ring_system_size(mol: Chem.Mol) -> int:
    """Rings in the largest ring system (rings joined by a shared atom) that has a ring heteroatom.

    ChEBI's heterobicyclic, heterotricyclic, ... classes count the rings of one ring
    system, not of the whole molecule: a pyridyl group next to a tetracyclic lactone does
    not make the molecule pentacyclic.

    >>> _heterocyclic_ring_system_size(Chem.MolFromSmiles("c1ccc2[nH]ccc2c1"))  # indole
    2
    >>> _heterocyclic_ring_system_size(Chem.MolFromSmiles("c1ccc(cc1)-c1ccncc1"))  # 4-phenylpyridine
    1
    >>> _heterocyclic_ring_system_size(Chem.MolFromSmiles("C1CCC2CCCCC2C1"))  # decalin: no heteroatom
    0
    """
    rings = [set(r) for r in mol.GetRingInfo().AtomRings()]
    systems: list[tuple[set[int], int]] = []
    for ring in rings:
        atoms, n = set(ring), 1
        for other in [s for s in systems if s[0] & atoms]:
            systems.remove(other)
            atoms |= other[0]
            n += other[1]
        systems.append((atoms, n))
    hetero = [n for atoms, n in systems if any(mol.GetAtomWithIdx(i).GetAtomicNum() != 6 for i in atoms)]
    return max(hetero, default=0)


def _bond_count(mol: Chem.Mol, bond_type: Chem.BondType) -> int:
    return sum(
        1
        for b in mol.GetBonds()
        if b.GetBondType() == bond_type
        and b.GetBeginAtom().GetAtomicNum() == 6
        and b.GetEndAtom().GetAtomicNum() == 6
    )


PROPERTIES: dict[str, Callable[[Chem.Mol], PropertyValue]] = {
    # whole molecule
    "chemrof:carbon_atom_count": lambda m: sum(1 for a in m.GetAtoms() if a.GetAtomicNum() == 6),
    "chemrof:heteroatom_count": lambda m: sum(1 for a in m.GetAtoms() if a.GetAtomicNum() not in (1, 6)),
    "chemrof:ring_count": rdMolDescriptors.CalcNumRings,
    "chemrof:aromatic_ring_count": rdMolDescriptors.CalcNumAromaticRings,
    "chemrof:heterocyclic_ring_system_size": _heterocyclic_ring_system_size,
    "chemrof:elemental_charge": Chem.GetFormalCharge,
    "chemrof:carbon_carbon_double_bond_count": lambda m: _bond_count(m, Chem.BondType.DOUBLE),
    "chemrof:carbon_carbon_triple_bond_count": lambda m: _bond_count(m, Chem.BondType.TRIPLE),
    # characteristic chain
    "chemrof:carbon_number": _carbon_number,
    "chemrof:carbon_number_parity": _carbon_number_parity,
    "chemrof:longest_chain_carbon_number": _longest_chain_carbon_number,
    "chemrof:is_branched": _is_branched,
    "chemrof:carbon_carbon_double_bond_number": lambda m: _chain_bond_count(m, Chem.BondType.DOUBLE),
    "chemrof:carbon_carbon_triple_bond_number": lambda m: _chain_bond_count(m, Chem.BondType.TRIPLE),
}


def compute_property(curie: str, mol: Chem.Mol) -> PropertyValue:
    """Compute the ChEMROF property, or shared predicate, named by *curie* for *mol*.

    >>> compute_property("chemrof:ring_count", Chem.MolFromSmiles("c1ccccc1"))
    1
    >>> compute_property("chemrof:no_such_property", Chem.MolFromSmiles("C"))
    Traceback (most recent call last):
    ...
    KeyError: 'no evaluator for property chemrof:no_such_property'
    """
    if curie not in PROPERTIES:
        if local_name(curie) in PREDICATES:
            return PREDICATES[local_name(curie)](mol)
        raise KeyError(f"no evaluator for property {curie}")
    return PROPERTIES[curie](mol)
