"""Representation invariance: a grouping verdict must not depend on how a molecule is written.

Each classification example is rewritten (renumbered atoms, Kekulé and aromatic
forms, random-rooted SMILES, explicit hydrogens, InChI round trip) and the verdict
on every variant must equal the verdict on the original. The default run checks a
seeded sample of examples (``invariance.sample`` in config.yaml); ``just
check-invariance`` checks them all.
"""

import doctest
from pathlib import Path

import pytest
from rdkit import Chem
from typer.testing import CliRunner

from chemrof.cli.main import app
from chemrof.grouping import evaluate, invariance
from chemrof.grouping.evaluate import GroupingRegistry
from chemrof.grouping.invariance import (
    InvarianceConfig,
    check_example,
    check_invariance,
    classification_examples,
    sample_examples,
    variants,
)

ROOT = Path(__file__).parent.parent
EXAMPLES = ROOT / "src" / "data" / "examples" / "valid"
CONFIG = InvarianceConfig.load(ROOT / "config.yaml")
#: Variant kinds that must give back the same molecule (InChI may normalise it).
FAITHFUL_KINDS = ("renumber", "kekule", "aromatic", "random_smiles", "explicit_h")

runner = CliRunner()


@pytest.fixture(scope="module")
def registry() -> GroupingRegistry:
    return GroupingRegistry.from_directory(EXAMPLES, cache=False)


def _sampled():
    pairs = classification_examples(GroupingRegistry.from_directory(EXAMPLES))
    for class_id, ex in sample_examples(pairs, CONFIG.sample, CONFIG.seed):
        yield pytest.param(class_id, ex, id=f"{class_id}|{ex.get('example_entity')}")


@pytest.mark.parametrize("class_id,example", list(_sampled()))
def test_verdict_is_representation_invariant(registry, class_id, example):
    """Every variant of a sampled example gets the verdict the original gets."""
    rows = check_example(registry, class_id, example, CONFIG)
    failures = [(r["variant"], r["variant_smiles"], r["original_member"], r["variant_member"])
                for r in rows if r["status"] == "FAIL"]
    assert not failures


def test_config_section_is_valid():
    assert CONFIG.sample > 0 and CONFIG.n > 0
    assert set(CONFIG.variants) <= set(invariance.VARIANT_KINDS)
    for e in CONFIG.expected_failures:
        assert e.note.strip(), f"expected failure {e} needs a note"


@pytest.mark.parametrize("smiles", [
    "Oc1ccccc1Br",  # phenol
    "Nc1ncnc2[nH]cnc12",  # adenine: aromatic [nH]
    "[NH3+]CC(=O)[O-]",  # zwitterion
    "C[C@H](N)C(=O)O",  # stereocentre
    "CCCCCCCC/C=C\\CCCCCCCC(=O)O",  # double-bond stereo
])
@pytest.mark.parametrize("kind", FAITHFUL_KINDS)
def test_variants_are_the_same_molecule(smiles, kind):
    mol = Chem.MolFromSmiles(smiles)
    config = InvarianceConfig(variants=(kind,), n=3)
    vs = list(variants(mol, config))
    assert vs and all(v.kind == kind for v in vs)
    for v in vs:
        assert Chem.MolToSmiles(Chem.RemoveHs(v.mol)) == Chem.MolToSmiles(mol)


def test_variants_are_reproducible():
    mol = Chem.MolFromSmiles("CC(C)Cc1ccc(cc1)C(C)C(=O)O")
    first = [(v.label, v.smiles) for v in variants(mol, CONFIG)]
    assert first == [(v.label, v.smiles) for v in variants(mol, CONFIG)]
    other_seed = CONFIG.model_copy(update={"seed": CONFIG.seed + 1})
    assert first != [(v.label, v.smiles) for v in variants(mol, other_seed)]


def test_unstandardised_representations_change_verdicts():
    """Why the evaluator standardises its input (``standard_form``): without it these
    representation changes alter the verdict, as the first sweep found."""
    # an aromatic SMARTS misses the Kekulé form of a phenol
    phenol = Chem.MolFromSmiles("Oc1ccccc1")
    kekule = next(v.mol for v in variants(phenol, InvarianceConfig(variants=("kekule",))))
    assert not kekule.HasSubstructMatch(Chem.MolFromSmarts("[OX2H1]c"))
    reg = GroupingRegistry([{"id": "phenol", "type": "GroupingBySmarts", "genus": "CHEBI:23367",
                             "smarts_string": "[OX2H1]c"}])
    assert reg.is_member_mol("phenol", kekule)
    # the uncharger cannot remove a proton written as an explicit atom
    glycinium = Chem.AddHs(Chem.MolFromSmiles("[NH3+]CC(=O)O"))
    assert Chem.GetFormalCharge(evaluate.neutral_parent(glycinium)) == 1
    assert GroupingRegistry.from_directory(EXAMPLES).is_member_mol("CHEBI:33719", glycinium)
    # SMARTS D (explicit connections) counts explicit hydrogens: a methyl is no longer D1
    ethane = Chem.AddHs(Chem.MolFromSmiles("CC"))
    assert not ethane.HasSubstructMatch(Chem.MolFromSmarts("[#6D1]"))
    reg = GroupingRegistry([{"id": "methyl", "type": "GroupingBySmarts", "genus": "CHEBI:23367",
                             "smarts_string": "[#6D1]"}])
    assert reg.is_member_mol("methyl", ethane)


def test_inchi_failures_are_weak(registry):
    """InChI neutralises the zwitterion: reported as weak_fail, not FAIL."""
    rows = check_example(registry, "CHEBI:35238", {"smiles_string": "[NH3+]CC(=O)[O-]",
                                                   "example_entity": "CHEBI:57305"}, CONFIG)
    inchi = [r for r in rows if r["variant_kind"] == "inchi"]
    assert [r["status"] for r in inchi] == ["weak_fail"]
    assert {r["status"] for r in rows if r["variant_kind"] != "inchi"} == {"pass"}


def test_expected_failure_is_reported_apart(registry):
    ex = {"smiles_string": "[NH3+]CC(=O)[O-]", "example_entity": "CHEBI:57305"}
    config = CONFIG.model_copy(update={"expected_failures": (invariance.ExpectedFailure(
        class_id="CHEBI:35238", example_entity="CHEBI:57305", variant="inchi", note="test"),)})
    rows = check_example(registry, "CHEBI:35238", ex, config)
    assert [r["status"] for r in rows if r["variant_kind"] == "inchi"] == ["expected_fail"]


def test_check_needs_uncached_registry():
    with pytest.raises(ValueError, match="cache=False"):
        check_example(GroupingRegistry.from_directory(EXAMPLES), "CHEBI:35238",
                      {"smiles_string": "NCC(O)=O"}, CONFIG)


def test_check_invariance_restricts_to_groupings(registry):
    rows = check_invariance(registry, CONFIG, {"CHEBI:33853"})
    assert rows and {r["class_id"] for r in rows} == {"CHEBI:33853"}


def test_doctests():
    assert doctest.testmod(invariance).failed == 0
    assert doctest.testmod(evaluate).failed == 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def test_cli_check_invariance_passes():
    result = runner.invoke(app, ["check-invariance", "-d", str(EXAMPLES), "-c", str(ROOT / "config.yaml"),
                                 "--grouping", "CHEBI:33853", "--variants", "renumber,kekule,explicit_h",
                                 "--n", "2"])
    assert result.exit_code == 0, result.output
    assert "0 FAIL" in result.output
    assert "kekule\t" in result.output and "inchi\t" not in result.output


def test_cli_check_invariance_reports_failures(monkeypatch):
    """Without standardisation the Kekulé form of a phenol is not a phenol: the check reports it."""
    monkeypatch.setattr(evaluate, "standard_form", lambda mol: mol)
    result = runner.invoke(app, ["check-invariance", "-d", str(EXAMPLES), "-c", str(ROOT / "config.yaml"),
                                 "--grouping", "CHEBI:33853", "--variants", "kekule"])
    assert result.exit_code == 1
    line = next(x for x in result.output.splitlines() if x.startswith("FAIL"))
    status, class_id, _name, _entity, _example, variant, original, got, smiles = line.split("\t")
    assert (class_id, variant, original, got) == ("CHEBI:33853", "kekule", "original=True", "variant=False")
    assert "=" in smiles  # the variant is written in Kekulé form


def test_cli_check_invariance_unknown_grouping():
    result = runner.invoke(app, ["check-invariance", "-d", str(EXAMPLES), "--grouping", "CHEBI:0"])
    assert result.exit_code != 0
