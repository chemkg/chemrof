"""Tests for declarative grouping definitions and their classification examples.

The grouping definitions in ``src/data/examples/valid`` are data: instances of the
ChEMROF grouping metaclasses. Each carries classification_examples (ChEBI molecules
with the expected membership). These tests evaluate every example.
"""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from chemrof.cli.main import app
from chemrof.grouping.evaluate import (
    METACLASSES,
    GroupingRegistry,
    check_examples,
    load_definitions,
)
from chemrof.grouping.properties import compute_property

EXAMPLES = Path(__file__).parent.parent / "src" / "data" / "examples" / "valid"


@pytest.fixture(scope="module")
def registry() -> GroupingRegistry:
    return GroupingRegistry.from_directory(EXAMPLES)


@pytest.fixture(scope="module")
def results(registry) -> list[dict]:
    return check_examples(registry)


def _example_ids():
    for d in load_definitions(EXAMPLES):
        for ex in d.get("classification_examples", []):
            yield pytest.param(d["id"], ex, id=f"{d['id']}|{ex.get('example_entity')}")


@pytest.mark.parametrize("class_id,example", list(_example_ids()))
def test_classification_example(registry, class_id, example):
    """The definition's verdict matches expected_member, unless a disagreement is recorded."""
    got = registry.is_member(class_id, example["smiles_string"])
    if example.get("known_definition_disagreement"):
        assert got != example["expected_member"], "recorded disagreement no longer occurs"
    else:
        assert got == example["expected_member"]


def test_every_grouping_has_positive_and_negative_examples(registry):
    for class_id in registry.classes():
        examples = registry.definitions[class_id].get("classification_examples", [])
        outcomes = {ex["expected_member"] for ex in examples if not ex.get("known_definition_disagreement")}
        assert outcomes == {True, False}, f"{class_id} needs agreeing positive and negative examples"


def test_all_genera_resolve(registry):
    """Every referenced class is either defined or a root; evaluating never hits a missing definition."""
    for class_id in registry.classes():
        registry.is_member(class_id, "CCO")


def test_an_entity_counts_because_a_component_is_a_member():
    reg = GroupingRegistry([
        {"id": "acid", "type": "GroupingBySmarts", "genus": "CHEBI:23367", "smarts_string": "[CX3](=O)[OX2H1]"},
        {"id": "carboxylate", "type": "AcidAnionGroupingClass", "conjugate_base_of": "acid"},
        {"id": "salt", "type": "GroupingByGenusAndPropertyValue", "genus": "CHEBI:23367", "on_property": "chemrof:is_salt", "value": "true"},
        {"id": "salt with acid", "type": "GroupingByGenusAndComponent", "genus": "salt", "component_in_class": "acid"},
        {"id": "acid salt", "type": "GroupingByGenusAndComponent", "genus": "salt", "component_in_class": "carboxylate"},
    ])
    sodium_acetate = "CC(=O)[O-].[Na+]"
    assert not reg.is_member("salt with acid", sodium_acetate)  # its part is the anion, as the OWL axiom says
    assert reg.is_member("salt with acid", "CC(=O)O.CC(=O)[O-].[Na+]")  # sodium diacetate has both
    assert reg.is_member("acid salt", sodium_acetate)
    assert not reg.is_member("acid salt", "CC(=O)O")  # not a salt
    assert not reg.is_member("acid salt", "CC[NH3+].[Cl-]")  # no carboxylate among the components


@pytest.mark.parametrize("d", [d for d in load_definitions(EXAMPLES) if d["type"].endswith("GroupingByGenusAndComponent")], ids=lambda d: d["id"])
def test_component_groupings_agree_with_has_part(registry, d):
    """A member has a component that is itself a member of the component class: what the OWL axiom states."""
    for ex in d["classification_examples"]:
        parts = [registry.is_member(d["component_in_class"], part) for part in ex["smiles_string"].split(".")]
        whole = registry.is_member(d["genus"], ex["smiles_string"])
        assert registry.is_member(d["id"], ex["smiles_string"]) == (whole and any(parts))


def test_a_dianion_is_not_the_xanthene_it_comes_from(registry):
    fluoresceinate = "[O-]C(=O)c1ccccc1-c1c2ccc(=O)cc-2oc2cc([O-])ccc12"
    assert not registry.is_member("chemrof:XanthenesSingleMolecule", fluoresceinate)
    assert not registry.is_member("chemrof:XanthenesPermanentIonSalts", f"C[N+](C)(C)C.C[N+](C)(C)C.{fluoresceinate}")


@pytest.mark.parametrize("class_id,name,smiles,member", [
    # any counter-anion, not only halides
    ("CHEBI:35273", "bretylium tosylate", "CC[N+](C)(C)Cc1ccccc1Br.Cc1ccc(S(=O)(=O)[O-])cc1", True),
    ("CHEBI:35273", "trimethylcetylammonium pentachlorophenate", "CCCCCCCCCCCCCCCC[N+](C)(C)C.[O-]c1c(Cl)c(Cl)c(Cl)c(Cl)c1Cl", True),
    ("CHEBI:35273", "tetramethylammonium bromide", "C[N+](C)(C)C.[Br-]", True),
    ("CHEBI:35273", "trimethylamine hydrochloride", "CN(C)C.Cl", False),
    ("CHEBI:35273", "sodium salt of a sulfobetaine precursor", "C[N+](C)(C)CC(=O)[O-].[Na+].[Cl-]", False),
    # a hydrochloride needs a proton on the base, not only a chloride and some nitrogen
    ("CHEBI:36807", "carbachol", "C[N+](C)(C)CCOC(N)=O.[Cl-]", False),
    ("CHEBI:36807", "thiamine chloride", "Cc1ncc(C[n+]2csc(CCO)c2C)c(N)n1.[Cl-]", False),
    ("CHEBI:36807", "thiamine chloride hydrochloride", "Cc1ncc(C[n+]2csc(CCO)c2C)c(N)n1.[Cl-].Cl", True),
    ("CHEBI:36807", "rhodamine 123, drawn as an iminium", "COC(=O)c1ccccc1-c1c2ccc(=[NH2+])cc-2oc2cc(N)ccc12.[Cl-]", False),
    ("CHEBI:36807", "methylamine hydrochloride as ions", "C[NH3+].[Cl-]", True),
    ("CHEBI:36807", "methylamine hydrochloride with a hydron", "CN.[H+].[Cl-]", True),
    ("CHEBI:36807", "hemihydrochloride of an aminooxy compound", "Cl.NOCC(=O)O.NOCC(=O)O", True),
    ("CHEBI:36807", "hydroxylamine hydrochloride: an inorganic base", "Cl.NO", False),
    ("CHEBI:36807", "nitrobenzene with hydrogen chloride", "O=[N+]([O-])c1ccccc1.Cl", False),
    # ChEBI files these as quaternary ammonium salts, not hydrochlorides: the proton is on the acid group
    ("CHEBI:36807", "betaine hydrochloride", "C[N+](C)(C)CC(=O)O.[Cl-]", False),
    ("CHEBI:35273", "betaine hydrochloride", "C[N+](C)(C)CC(=O)O.[Cl-]", True),
    ("chemrof:OrganicNitrogenBase", "nitrobenzene", "O=[N+]([O-])c1ccccc1", False),
    ("chemrof:OrganicNitrogenBase", "a nitrone", "CC=[N+]([O-])C", False),
    ("chemrof:OrganicNitrogenBase", "4-nitroaniline", "Nc1ccc(cc1)[N+](=O)[O-]", True),
    # ChEBI has classes of their own for the types whose aryl ring is joined to the pyran by another ring
    ("CHEBI:50753", "isoflavanone", "O=C1c2ccccc2OCC1c1ccccc1", True),
    ("CHEBI:50753", "medicarpin, a pterocarpan", "COc1ccc2c(c1)OC1c3ccc(O)cc3OCC21", False),
    ("CHEBI:50753", "coumestan", "O=c1oc2ccccc2c2oc3ccccc3c12", False),
])
def test_boundaries_of_three_reviewed_classes(registry, class_id, name, smiles, member):
    assert registry.is_member(class_id, smiles) == member


def test_metaclasses_cover_examples():
    found = {d["type"] for d in load_definitions(EXAMPLES)}
    assert found <= set(METACLASSES)
    assert {"GroupingByGenusAndGroupCount", "GroupingByGenusAndDifferentiae", "GroupingByIntersection",
            "GroupingByUnion", "AcidAnionGroupingClass", "BaseCationGroupingClass",
            "ZwitterionGroupingClass"} <= found


@pytest.mark.parametrize(
    "class_id,smiles,expected",
    [
        # charge-agnostic acid/base groupings: same parent, different ChEBI classes
        ("CHEBI:33709", "NCC(O)=O", True),  # glycine is an amino acid
        ("CHEBI:35238", "[NH3+]CC([O-])=O", True),  # glycine zwitterion
        ("CHEBI:33709", "[NH3+]CC([O-])=O", False),  # ... but not the neutral class
        ("CHEBI:37022", "NCC([O-])=O", True),  # glycinate
        ("CHEBI:33703", "[NH3+]CC(O)=O", True),  # glycinium
        ("CHEBI:35238", "NCC(O)=O", False),
        # fatty acid chain properties
        ("CHEBI:15904", "CCCCCCCCCCCCCCCC(O)=O", True),  # palmitic acid: long-chain
        ("CHEBI:59554", "CCCCCCCCCCCCCCCC(O)=O", False),
        ("CHEBI:57560", "CCCCCCCCCCCCCCCC([O-])=O", True),  # palmitate: long-chain fatty acid anion
        # specific charge state
        ("CHEBI:58342",
         "CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H]"
         "(n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]", True),  # acetyl-CoA(4-)
    ],
)
def test_membership(registry, class_id, smiles, expected):
    assert registry.is_member(class_id, smiles) is expected


def test_unknown_class(registry):
    with pytest.raises(KeyError):
        registry.is_member("CHEBI:0", "CCO")


def test_unsupported_metaclass():
    with pytest.raises(ValueError):
        GroupingRegistry([{"id": "x", "type": "ChemicalSaltByAnion"}])


@pytest.mark.parametrize(
    "prop,smiles,value",
    [
        ("chemrof:carbon_number", "CCCCC(=O)O", 5),
        ("chemrof:carbon_number_parity", "CCCCC(=O)O", "odd"),
        ("chemrof:is_branched", "CC(C)CCC(=O)O", True),
        ("chemrof:carbon_carbon_double_bond_number", "CC=CC=CC(=O)O", 2),
        ("chemrof:carbon_carbon_triple_bond_number", "CC#CCC(=O)O", 1),
        ("chemrof:carbon_number", "CCO", None),
        ("chemrof:heteroatom_count", "CCCC", 0),
        ("chemrof:carbon_carbon_double_bond_count", "c1ccccc1C=C", 1),
        ("chemrof:aromatic_ring_count", "c1ccc2ccccc2c1", 2),
        ("chemrof:heterocyclic_ring_system_size", "c1ccc2ccccc2c1", 0),
        ("chemrof:longest_chain_carbon_number", "OC(=O)CNC(=O)C(N)CSC(CCCC)CCC(=O)O", 8),
        ("chemrof:heterocyclic_ring_system_size", "O=c1cc(-c2cccnc2)oc2c1C1CCC3CCCCC3C1O2", 4),
    ],
)
def test_compute_property(prop, smiles, value):
    from rdkit import Chem

    assert compute_property(prop, Chem.MolFromSmiles(smiles)) == value


def test_no_failures(results):
    failures = [r for r in results if r["status"] == "FAIL"]
    assert not failures


class TestCli:
    runner = CliRunner()

    def test_check_groupings(self):
        result = self.runner.invoke(app, ["check-groupings", "--definitions", str(EXAMPLES)])
        assert result.exit_code == 0, result.output
        assert "0 fail" in result.output

    def test_check_groupings_fails_on_wrong_example(self, tmp_path):
        (tmp_path / "GroupingBySmarts-thing.yaml").write_text(
            "id: x:1\nname: thing\ngenus: CHEBI:23367\nsmarts_string: '[OX2H1]'\n"
            "classification_examples:\n"
            "  - example_entity: CHEBI:16236\n    smiles_string: CCO\n    expected_member: false\n"
        )
        result = self.runner.invoke(app, ["check-groupings", "--definitions", str(tmp_path)])
        assert result.exit_code == 1
        assert "FAIL" in result.output

    def test_classify_groupings(self):
        result = self.runner.invoke(
            app, ["classify-groupings", "CCCCCCCCCCCCCCCC(=O)O", "--definitions", str(EXAMPLES)]
        )
        assert result.exit_code == 0, result.output
        assert "CHEBI:15904" in result.output  # long-chain fatty acid
        assert "CHEBI:26607" in result.output  # saturated fatty acid
        assert "CHEBI:28868" not in result.output  # not the anion


def test_external_predicate_requires_explicit_evaluator():
    rule = {"id": "chemrof:X", "type": "GroupingBySmarts", "genus": "CHEBI:23367",
            "smarts_string": "C", "predicate": "carbon@1"}
    with pytest.raises(ValueError, match="external evaluator"):
        GroupingRegistry([rule]).is_member(rule["id"], "C")
