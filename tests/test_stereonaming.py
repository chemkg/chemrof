"""Tests for stereodescriptor naming against the GO stereodescriptor rules (2026-12-07).

The test set (tests/data/stereodescriptors/go_stereodescriptor_examples.tsv)
holds every example entity in the GO proposal, the D/L forms it drops, and a
few controls, resolved to ChEBI structures. Rows chemrof cannot yet name in
the GO form are strict xfails, each with the reason.
"""

import csv
import random
from pathlib import Path

import pytest
from rdkit import Chem

from chemrof.converter.saturate import saturate
from chemrof.converter.stereonaming import (
    absolute_configuration,
    cip_labels,
    stereo_name,
    stereo_scheme,
)

DATA = Path(__file__).parent / "data" / "stereodescriptors" / "go_stereodescriptor_examples.tsv"
ROWS = list(csv.DictReader(DATA.open(), delimiter="\t"))

_MULTI = "several stereo elements: needs erythro/threo, meso, allo, carbohydrate or cyclitol descriptors"
_COA = "CoA ester: chemrof's stereo-free parent also strips the CoA centres, so the acyl epimers are not enantiomers"
_LOCANT = "configuration right; GO form gives a locant that chemrof (and the ChEBI label) omits"
_PLACEMENT = "CIP descriptor goes in front of the whole name; GO puts it on the trivial parent"
_SN_CLASS = "sn- name derived only for a glycerol substituted at one primary carbon"
_PTERIN = "pterin side chains take carbohydrate-style D/L (L-sepiapterin); not implemented"

KNOWN_GAPS = {
    "L-saccharopine": _MULTI,
    "D-octopine": _MULTI,
    "gamma-glutamyl-L-cysteine": _MULTI,
    "D-alanyl-D-alanine": _MULTI,
    "glycocholate": _MULTI,
    "D-glucose": _MULTI,
    "L-fucose": _MULTI,
    "D-glucosamine": _MULTI,
    "D-ribose 5-phosphate": _MULTI,
    "UDP-D-galactose": _MULTI,
    "D-sorbitol": _MULTI,
    "D-mannitol": _MULTI,
    "D-arabinitol": _MULTI,
    "ribitol": _MULTI,
    "erythritol": _MULTI,
    "D-gluconate": _MULTI,
    "D-glucuronate": _MULTI,
    "L-iduronate": _MULTI,
    "D-glucarate": _MULTI,
    "L-tartrate": _MULTI,
    "D-tartrate": _MULTI,
    "meso-tartrate": _MULTI,
    "D-glucono-1,5-lactone": _MULTI,
    "L-ascorbate": _MULTI,
    "L-dehydroascorbate": _MULTI,
    "L-gulono-1,4-lactone": _MULTI,
    "D-threo-isocitrate": _MULTI,
    "D-erythro-isocitrate": _MULTI,
    "L-erythro-7,8-dihydrobiopterin": _MULTI,
    "L-sepiapterin": _PTERIN,
    "(6R)-L-erythro-5,6,7,8-tetrahydrobiopterin": _MULTI,
    "D-erythro-sphingosine": _MULTI,
    "1D-myo-inositol 3-phosphate": _MULTI,
    "D-pinitol": _MULTI,
    "1,2-diacyl-sn-glycerol 3-phosphate": _SN_CLASS,
    "1-acyl-sn-glycerol 3-phosphate": _SN_CLASS,
    "(2S)-2-hydroxycarboxylate": _LOCANT,
    "(3S)-3-hydroxyacyl-CoA": _COA,
    "O-acyl-(R)-carnitine": _PLACEMENT,
    "(R)-carnitinyl-CoA": _COA,
    "(S)-methylmalonyl-CoA": _COA,
    "(R)-methylmalonyl-CoA": _COA,
    "(3S)-3,6-diaminohexanoate": _LOCANT,
    "(S)-3-hydroxy-3-methylglutaryl-CoA": _COA,
    "(S)-hyoscyamine": _MULTI,
    "L-methionine (S)-S-oxide": _MULTI,
    "O-palmitoyl-(R)-carnitine": _PLACEMENT,
    "(2R,3S)-3-methylmalyl-CoA": _COA,
    "S-adenosyl-L-methionine": _MULTI,
    "(R)-S-lactoylglutathione": _MULTI,
    "threo-3-methyl-L-aspartate": _MULTI,
    "trans-4-hydroxy-L-proline": _MULTI,
    "meso-2,6-diaminopimelate": _MULTI,
    "1D-chiro-inositol": _MULTI,
}


def _params():
    for row in ROWS:
        marks = ()
        if row["go_expected"] in KNOWN_GAPS:
            marks = pytest.mark.xfail(strict=True, reason=KNOWN_GAPS[row["go_expected"]])
        yield pytest.param(row, id=f"{row['chebi_id']}:{row['go_expected']}", marks=marks)


def test_known_gaps_are_in_the_test_set():
    assert set(KNOWN_GAPS) <= {r["go_expected"] for r in ROWS}


@pytest.mark.parametrize("row", list(_params()))
def test_go_rule_name(row):
    """chemrof's name for the stereoisomer is the GO rule's expected form."""
    mol = Chem.MolFromSmiles(row["smiles"])
    assert stereo_name(mol, row["parent_name"]) == row["go_expected"]


def _single_centre_rows():
    """Named rows, less R-group classes: CIP for a centre bearing * depends on what * is."""
    for row in ROWS:
        mol = Chem.MolFromSmiles(row["smiles"])
        if stereo_name(mol, row["parent_name"]) is not None and "*" not in row["smiles"]:
            yield pytest.param(row, id=f"{row['chebi_id']}:{row['go_expected']}")


@pytest.mark.parametrize("row", list(_single_centre_rows()))
@pytest.mark.parametrize("explicit_h", [False, True])
def test_name_independent_of_smiles_form(row, explicit_h):
    """D/L and sn- come from the 3D arrangement, not from atom order or H handling."""
    mol = Chem.MolFromSmiles(row["smiles"])
    expected = stereo_name(mol, row["parent_name"])
    params = Chem.SmilesParserParams()
    params.removeHs = not explicit_h
    source = Chem.AddHs(mol) if explicit_h else mol
    rng = random.Random(0)
    for _ in range(10):
        Chem.rdBase.SeedRandomNumberGenerator(rng.randrange(2**31))
        variant = Chem.MolFromSmiles(Chem.MolToSmiles(source, doRandom=True, canonical=False), params)
        assert stereo_name(variant, row["parent_name"]) == expected


@pytest.mark.parametrize(
    "smiles,scheme",
    [
        ("N[C@@H](CC(=O)O)C(=O)O", "amino acid"),  # L-aspartate
        ("O=C(O)[C@@H]1CCCN1", "amino acid"),  # L-proline: ring N
        ("CC(=O)N[C@@H](C)C(=O)O", "amino acid"),  # N-acetyl-L-alanine: amide N
        ("NCC[C@H](N)CC(=O)O", "cip"),  # beta-lysine: not alpha
        ("OC[C@@H](O)C(=O)OP(=O)(O)O", "triose"),  # 3-phospho-D-glyceroyl phosphate
        ("OC[C@H](O)C(C)=O", "cip"),  # a ketone C1 is not a triose
        ("C[C@H](O)C=O", "cip"),  # lactaldehyde
        ("OC[C@H](O)COC(=O)C", "sn"),  # a monoacylglycerol
    ],
)
def test_stereo_scheme(smiles, scheme):
    mol = Chem.MolFromSmiles(smiles)
    (centre,) = cip_labels(mol)
    assert stereo_scheme(mol, centre) == scheme


@pytest.mark.parametrize(
    "smiles,expected",
    [
        ("C[S@](=O)CC[C@H](N)C(=O)O", {1: "S", 5: "S"}),  # legacy RDKit CIP calls the S (R)
        ("O[C@H]1[C@H](O)[C@H](O)[C@@H](O)[C@H](O)[C@H]1O", {1: "R", 2: "R", 4: "S", 6: "S", 8: "S", 10: "S"}),
    ],
)
def test_cip_labels_use_new_labeler(smiles, expected):
    """L-methionine (S)-S-oxide and 1D-chiro-inositol, where legacy CIP is wrong or silent."""
    assert cip_labels(Chem.MolFromSmiles(smiles)) == expected


def test_absolute_configuration_only_for_one_centre():
    assert absolute_configuration(Chem.MolFromSmiles("C[S@](=O)CC[C@H](N)C(=O)O")) is None
    assert absolute_configuration(Chem.MolFromSmiles("C[C@@H](O)C(=O)O")) == "(R)"


@pytest.mark.parametrize(
    "parent,parent_name,expected",
    [
        ("CC(N)C(=O)O", "alanine", {"L-alanine", "D-alanine", "rac-alanine"}),
        ("OCC(O)COP(=O)(O)O", "glycerol 3-phosphate", {"sn-glycerol 3-phosphate", "sn-glycerol 1-phosphate"}),
        ("CC(O)C(=O)O", "lactic acid", {"(S)-lactic acid", "(R)-lactic acid", "rac-lactic acid"}),
    ],
)
def test_saturate_names_stereoisomers(parent, parent_name, expected):
    """derive_names uses the GO/IUPAC descriptor system for generated stereoisomers."""
    graph = saturate([{"structure": parent, "name": parent_name}], generators=("stereo",))
    assert expected <= {e["name"] for e in graph}
