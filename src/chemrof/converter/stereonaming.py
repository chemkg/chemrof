"""Stereodescriptors for derived names, following IUPAC and ChEBI practice.

chemrof names a generated stereoisomer by putting a stereodescriptor on the
name of its stereo-agnostic parent (see
:func:`chemrof.converter.saturate.derive_names`). Which descriptor system to
use depends on the kind of stereocentre, as in IUPAC and ChEBI names (and the
GO stereodescriptor rules, GO ontology call 2026-12-07):

* **D/L** (Fischer) at the alpha carbon of an alpha-amino acid, its residues
  and N-substituted derivatives (IUPAC-IUB AA-3).
* **D/L** at C2 of a triose or C3 sugar acid -- glyceraldehyde, glycerate and
  their phosphates (IUPAC 2-Carb-3).
* **sn-** for a glycerol whose C2 is the stereocentre (IUPAC-IUB lipid
  nomenclature, Lip-1.13).
* **CIP** (R)/(S) for every other stereocentre.

D/L and sn- are assigned from the 3D arrangement by comparison with a
reference molecule (L-alanine, D-glyceraldehyde), never from the CIP label:
L-alanine is (S) but L-cysteine is (R).

Only molecules with a single stereocentre and no other stereo element are
named; anything else needs relative descriptors (erythro/threo, meso, allo,
cyclitol 1D/1L) or locants that cannot be put on a parent name mechanically.

>>> from rdkit import Chem
>>> stereo_name(Chem.MolFromSmiles("C[C@@H](N)C(=O)O"), "alanine")
'D-alanine'
>>> stereo_name(Chem.MolFromSmiles("N[C@@H](CS)C(=O)O"), "cysteine")   # L-cysteine is (R)
'L-cysteine'
>>> stereo_name(Chem.MolFromSmiles("C[C@H](O)C(=O)[O-]"), "lactate")
'(S)-lactate'
>>> stereo_name(Chem.MolFromSmiles("CC(=O)N[C@@H](CCC(=O)O)C(=O)O"), "N-acetylglutamate")
'N-acetyl-L-glutamate'
>>> stereo_name(Chem.MolFromSmiles("O=P(O)(O)OC[C@@H](O)C(=O)O"), "3-phosphoglycerate")
'3-phospho-D-glycerate'
>>> stereo_name(Chem.MolFromSmiles("O=P(O)(O)OC[C@H](O)CO"), "glycerol 3-phosphate")
'sn-glycerol 3-phosphate'
>>> stereo_name(Chem.MolFromSmiles("O=P(O)(O)OC[C@@H](O)CO"), "glycerol 3-phosphate")
'sn-glycerol 1-phosphate'
"""

from __future__ import annotations

import re
from functools import cache
from itertools import permutations

from rdkit import Chem
from rdkit.Chem import rdCIPLabeler

# Trivial-name stems that carry a D/L descriptor. The descriptor goes directly
# in front of the stem, after any substituent prefixes: N-acetyl-L-glutamate,
# 3-phospho-D-glycerate, L-cysteinylglycine.
_FISCHER_STEMS = (
    "alan", "arginin", "asparag", "aspart", "citrullin", "cystein", "dopa",
    "glutam", "glycer", "histidin", "homocystein", "homoserin", "isoleucin",
    "kynurenin", "leucin", "lupin", "lys", "methionin", "ornithin", "phenylalan",
    "pipecol", "prolin", "pyrrolysin", "selenocystein", "serin", "seryl",
    "threonin", "thyroxin", "tryptophan", "tyrosin", "valin",
)  # fmt: skip
_STEM_RE = re.compile("|".join(sorted(_FISCHER_STEMS, key=len, reverse=True)), re.IGNORECASE)
_GLYCEROL_RE = re.compile(r"^glycerol [13]-(?P<rest>.+)$")


def cip_labels(mol: Chem.Mol) -> dict[int, str]:
    """CIP labels of the stereocentres, by atom index, from RDKit's new CIP labeler.

    The legacy labels (``FindMolChiralCenters``) are approximate and wrong for
    e.g. sulfoxides and cyclitols, so they are not used here. Pseudoasymmetric
    centres (lower-case r/s) are left out: they are not chirality centres.

    >>> cip_labels(Chem.MolFromSmiles("C[S@](=O)CC[C@H](N)C(=O)O"))   # L-methionine (S)-S-oxide
    {1: 'S', 5: 'S'}
    """
    mol = Chem.Mol(mol)
    rdCIPLabeler.AssignCIPLabels(mol)
    return {
        a.GetIdx(): a.GetProp("_CIPCode")
        for a in mol.GetAtoms()
        if a.HasProp("_CIPCode") and a.GetProp("_CIPCode") in ("R", "S")
    }


def absolute_configuration(mol: Chem.Mol) -> str | None:
    """The ``absolute_configuration`` slot value, e.g. ``(R)``, for a single-stereocentre molecule.

    >>> absolute_configuration(Chem.MolFromSmiles("C[C@H](O)C(=O)O"))
    '(S)'
    >>> absolute_configuration(Chem.MolFromSmiles("O[C@H](C(=O)O)[C@@H](O)C(=O)O")) is None
    True
    """
    labels = cip_labels(mol)
    return f"({next(iter(labels.values()))})" if len(labels) == 1 else None


def stereo_name(mol: Chem.Mol, parent_name: str) -> str | None:
    """Name a single-stereocentre stereoisomer after its stereo-agnostic parent.

    Returns None when the molecule has no stereocentre, or more than one stereo
    element (stereocentres plus stereo double bonds).
    """
    labels = cip_labels(mol)
    double_bonds = [b for b in mol.GetBonds() if b.GetStereo() != Chem.BondStereo.STEREONONE]
    if len(labels) != 1 or double_bonds:
        return None
    (centre, cip), = labels.items()
    scheme = stereo_scheme(mol, centre)
    if scheme == "sn":
        name = _sn_name(mol, centre, parent_name)
        if name:
            return name
    elif scheme in ("amino acid", "triose"):
        return _insert_fischer(parent_name, fischer_label(mol, centre, scheme))
    return f"({cip})-{parent_name}"


def stereo_scheme(mol: Chem.Mol, centre: int) -> str:
    """Which descriptor system a carbon stereocentre takes: amino acid, triose, sn or cip.

    >>> stereo_scheme(Chem.MolFromSmiles("C[C@H](N)C(=O)O"), 1)
    'amino acid'
    >>> stereo_scheme(Chem.MolFromSmiles("OC[C@@H](O)C=O"), 2)
    'triose'
    >>> stereo_scheme(Chem.MolFromSmiles("OC[C@@H](O)COP(=O)(O)O"), 2)
    'sn'
    >>> stereo_scheme(Chem.MolFromSmiles("C[C@H](O)C(=O)O"), 1)    # lactate: not a sugar
    'cip'
    >>> stereo_scheme(Chem.MolFromSmiles("NC[C@H](C)C(=O)O"), 2)   # a beta-amino acid
    'cip'
    """
    return _classify(mol, centre)[0]


def fischer_label(mol: Chem.Mol, centre: int, scheme: str) -> str:
    """D or L for an amino acid or triose stereocentre, by comparison with a reference.

    An alpha-amino acid is L when its N, carbonyl carbon, side chain and H are
    arranged as in L-alanine; a triose C2 is D when its O, C1 (carbonyl), C3
    and H are arranged as in D-glyceraldehyde.

    >>> fischer_label(Chem.MolFromSmiles("N[C@@H](C[SeH])C(=O)O"), 1, "amino acid")   # L-selenocysteine, (R)
    'L'
    >>> fischer_label(Chem.MolFromSmiles("OC[C@@H](O)C=O"), 2, "triose")
    'D'
    """
    scheme_, order = _classify(mol, centre)
    assert scheme_ == scheme and scheme in ("amino acid", "triose"), (scheme_, scheme)
    same = _handedness(mol, centre, order) == _reference_handedness(scheme)
    if scheme == "amino acid":
        return "L" if same else "D"
    return "D" if same else "L"


# -- classification ----------------------------------------------------------


def _classify(mol: Chem.Mol, centre: int) -> tuple[str, list[int]]:
    """The scheme for a stereocentre, and its neighbours in the scheme's reference order.

    Neighbour order (heavy atoms; the H is implicit and last):
    amino acid: N, carbonyl C, side chain; triose: O, C1, C3; sn: O, end, end.
    """
    atom = mol.GetAtomWithIdx(centre)
    if atom.GetAtomicNum() != 6 or _num_hs(atom) != 1:
        return "cip", []
    nbrs = _heavy_neighbors(atom)
    nitrogens = [n for n in nbrs if n.GetAtomicNum() == 7]
    oxygens = [n for n in nbrs if n.GetAtomicNum() == 8]
    acyl = [n for n in nbrs if _is_acyl_carbon(n, centre)]
    if len(nitrogens) == 1 and len(acyl) == 1:
        (n,), (c,) = nitrogens, acyl
        (side,) = [x for x in nbrs if x.GetIdx() not in (n.GetIdx(), c.GetIdx())]
        return "amino acid", [n.GetIdx(), c.GetIdx(), side.GetIdx()]
    if len(oxygens) != 1 or nitrogens:
        return "cip", []
    o = oxygens[0]
    carbons = [x for x in nbrs if x.GetIdx() != o.GetIdx()]
    ends = [x for x in carbons if _is_ch2_o(x, centre)]
    if len(acyl) == 1 and len(ends) == 1:
        return "triose", [o.GetIdx(), acyl[0].GetIdx(), ends[0].GetIdx()]
    if len(ends) == 2:
        return "sn", [o.GetIdx(), ends[0].GetIdx(), ends[1].GetIdx()]
    return "cip", []


def _is_acyl_carbon(atom: Chem.Atom, centre: int) -> bool:
    """C(=O)X with X not carbon: an aldehyde, acid, ester, amide, thioester or acyl group."""
    if atom.GetAtomicNum() != 6:
        return False
    double_o = any(
        b.GetBondType() == Chem.BondType.DOUBLE and b.GetOtherAtom(atom).GetAtomicNum() == 8
        for b in atom.GetBonds()
    )
    others = [n for n in _heavy_neighbors(atom) if n.GetIdx() != centre]
    return double_o and not any(n.GetAtomicNum() == 6 for n in others)


def _is_ch2_o(atom: Chem.Atom, centre: int) -> bool:
    """A CH2 bonded to the centre and to one oxygen (a primary alcohol, ether or ester)."""
    others = [n for n in _heavy_neighbors(atom) if n.GetIdx() != centre]
    return (
        atom.GetAtomicNum() == 6
        and _num_hs(atom) == 2
        and len(others) == 1
        and others[0].GetAtomicNum() == 8
    )


# -- handedness ----------------------------------------------------------------


def _handedness(mol: Chem.Mol, centre: int, order: list[int]) -> bool:
    """Chirality sense of a centre with its neighbours listed in ``order`` (H last).

    Only meaningful when compared with the value for a reference molecule.
    """
    mol_h = Chem.AddHs(mol, onlyOnAtoms=(centre,))
    atom = mol_h.GetAtomWithIdx(centre)
    (h,) = [n.GetIdx() for n in atom.GetNeighbors() if n.GetAtomicNum() == 1]
    bond_order = [b.GetOtherAtomIdx(centre) for b in atom.GetBonds()]
    wanted = [*order, h]
    odd = _parity(tuple(bond_order.index(i) for i in wanted))
    clockwise = atom.GetChiralTag() == Chem.ChiralType.CHI_TETRAHEDRAL_CW
    return clockwise != odd


def _parity(perm: tuple[int, ...]) -> bool:
    """True for an odd permutation.

    >>> _parity((0, 1, 2, 3)), _parity((1, 0, 2, 3))
    (False, True)
    """
    return sum(1 for i, j in permutations(range(len(perm)), 2) if i < j and perm[i] > perm[j]) % 2 == 1


@cache
def _reference_handedness(scheme: str) -> bool:
    """Handedness of the reference: L-alanine for amino acids, D-glyceraldehyde for trioses."""
    smiles = {"amino acid": "C[C@H](N)C(=O)O", "triose": "OC[C@@H](O)C=O"}[scheme]
    mol = Chem.MolFromSmiles(smiles)
    (centre,) = cip_labels(mol)
    return _handedness(mol, centre, _classify(mol, centre)[1])


# -- names -----------------------------------------------------------------------


def _insert_fischer(parent_name: str, label: str) -> str:
    """Put D/L in front of the trivial-name stem, after any substituent prefixes.

    >>> _insert_fischer("N-acetylglutamate", "L")
    'N-acetyl-L-glutamate'
    >>> _insert_fischer("glyceraldehyde 3-phosphate", "D")
    'D-glyceraldehyde 3-phosphate'
    >>> _insert_fischer("2-aminobutanoate", "L")    # no known stem: descriptor goes first
    'L-2-aminobutanoate'
    """
    matches = list(_STEM_RE.finditer(parent_name))
    if not matches:
        return f"{label}-{parent_name}"
    i = matches[-1].start()
    before = parent_name[:i]
    joiner = "-" if before and before[-1].isalnum() else ""
    return f"{before}{joiner}{label}-{parent_name[i:]}"


def _sn_name(mol: Chem.Mol, centre: int, parent_name: str) -> str | None:
    """``sn-glycerol N-X`` for a glycerol substituted at one primary carbon only.

    In the Fischer projection of an sn-glycerol, with the C2 oxygen to the
    left, the top carbon is C1: the arrangement of L-glyceraldehyde, with C1
    in the place of the aldehyde.
    """
    match = _GLYCEROL_RE.match(parent_name)
    o, end_a, end_b = _classify(mol, centre)[1]
    if not match or _num_hs(mol.GetAtomWithIdx(o)) != 1:
        return None
    substituted = [e for e in (end_a, end_b) if not _is_primary_alcohol(mol.GetAtomWithIdx(e))]
    if len(substituted) != 1:
        return None
    other = end_b if substituted[0] == end_a else end_a
    # sn-1 is the end that, in C1's place, gives L-glyceraldehyde's arrangement
    is_sn1 = _handedness(mol, centre, [o, substituted[0], other]) != _reference_handedness("triose")
    return f"sn-glycerol {1 if is_sn1 else 3}-{match['rest']}"


def _is_primary_alcohol(atom: Chem.Atom) -> bool:
    (o,) = [n for n in atom.GetNeighbors() if n.GetAtomicNum() == 8]
    return _num_hs(o) == 1


def _num_hs(atom: Chem.Atom) -> int:
    """Hydrogens on an atom, implicit or as explicit H atoms."""
    return atom.GetTotalNumHs(includeNeighbors=True)


def _heavy_neighbors(atom: Chem.Atom) -> list[Chem.Atom]:
    return [n for n in atom.GetNeighbors() if n.GetAtomicNum() != 1]
