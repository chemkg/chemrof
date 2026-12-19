"""Tests for `chemrof add`: the new-entry pipeline and its CLI."""

import gzip
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from chemrof.add.llm import extract_answer
from chemrof.add.pipeline import add_structure, duplicate_hits, policy_id, read_structure
from chemrof.add.policy import AddPolicy
from chemrof.add.reference import ReferenceSet
from chemrof.cli.main import app
from chemrof.identifier_policy import IdentifierPolicy

# A miniature ChEBI: L-alanine and its relatives, propanoic acid, and two classes.
MOLECULES = [
    # id, name, stars, smiles, inchikey, charge
    ("1", "L-alanine", "3", "C[C@H](N)C(=O)O", "QNAYBMKLOCPYGJ-REOHCLBHSA-N", "0"),
    ("2", "alanine", "3", "CC(N)C(=O)O", "QNAYBMKLOCPYGJ-UHFFFAOYSA-N", "0"),
    ("3", "propanoic acid", "3", "CCC(=O)O", "XBDQKXXYIPTUBI-UHFFFAOYSA-N", "0"),
    ("4", "butanoic acid", "3", "CCCC(=O)O", "FERIUCNNQQJTOY-UHFFFAOYSA-N", "0"),
    ("5", "butanoate", "3", "CCCC(=O)[O-]", "FERIUCNNQQJTOY-UHFFFAOYSA-M", "-1"),
]
CLASSES = [("10", "alpha-amino acid"), ("11", "short-chain fatty acid"), ("12", "short-chain fatty acid anion")]
IS_A = [("1", "2"), ("2", "10"), ("3", "11"), ("4", "11"), ("5", "12")]


def _write(path: Path, header: list[str], rows: list[tuple]) -> None:
    with gzip.open(path, "wt") as fh:
        fh.write("\t".join(header) + "\n")
        for row in rows:
            fh.write("\t".join(row) + "\n")


@pytest.fixture
def chebi_dir(tmp_path: Path) -> Path:
    """ChEBI flat files in the release format, written to a temporary directory."""
    _write(tmp_path / "compounds.tsv.gz", ["id", "name", "status_id", "stars"],
           [(i, n, "1", s) for i, n, s, *_ in MOLECULES] + [(i, n, "1", "3") for i, n in CLASSES])
    _write(tmp_path / "structures.tsv.gz",
           ["compound_id", "molfile", "smiles", "standard_inchi_key", "default_structure"],
           [(i, "", smi, key, "true") for i, _, _, smi, key, _ in MOLECULES])
    _write(tmp_path / "chemical_data.tsv.gz", ["compound_id", "charge"],
           [(i, c) for i, *_, c in MOLECULES])
    _write(tmp_path / "relation.tsv.gz", ["relation_type_id", "init_id", "final_id", "status_id"],
           [("5", c, p, "1") for c, p in IS_A])
    return tmp_path


@pytest.fixture
def ref(chebi_dir: Path) -> ReferenceSet:
    return ReferenceSet.from_chebi_flat_files(chebi_dir)


@pytest.fixture
def policy() -> AddPolicy:
    return AddPolicy.model_validate({"groupings": None, "neighbours": {"min_similarity": 0.2}})


def test_reference_loads(ref: ReferenceSet):
    assert len(ref.molecules) == 5
    assert ref.name("CHEBI:10") == "alpha-amino acid"
    assert ref.ancestors("CHEBI:1") == {"CHEBI:2", "CHEBI:10"}


def test_reference_exclude(chebi_dir: Path):
    ref = ReferenceSet.from_chebi_flat_files(chebi_dir, exclude=["CHEBI:1"])
    assert "CHEBI:1" not in set(ref.molecules.id)
    assert ref.by_key("QNAYBMKLOCPYGJ-REOHCLBHSA-N") == []
    assert "CHEBI:1" not in ref.parents


def test_exact_duplicate(ref: ReferenceSet, policy: AddPolicy):
    rec = add_structure("N[C@@H](C)C(O)=O", ref, policy)
    assert rec["status"] == "duplicate"
    assert rec["entity"]["id"] == "CHEBI:1"
    assert rec["name"] == "L-alanine"


def test_stereo_parent_and_derived_name(ref: ReferenceSet, policy: AddPolicy):
    """D-alanine is new; alanine (stereo-agnostic) is found and becomes its only parent."""
    rec = add_structure("C[C@@H](N)C(=O)O", ref, policy)
    assert rec["status"] == "new"
    verdicts = {h["id"]: h["verdict"] for h in rec["duplicates"]["input"]}
    assert verdicts["CHEBI:2"] == "stereo-agnostic form"
    assert verdicts["CHEBI:1"] == "stereoisomer"
    assert [p["id"] for p in rec["proposed_parents"]] == ["CHEBI:2"]
    assert rec["name"] == "D-alanine"
    assert any(f["relation"] == "enantiomer" and f["known_as"] == ["CHEBI:1"] for f in rec["forms"])


def test_conjugate_base_name_and_definition(ref: ReferenceSet, policy: AddPolicy):
    rec = add_structure("CCC(=O)[O-]", ref, policy)
    assert rec["name"] == "propanoic acid(1-)"
    assert rec["forms"][0]["known_as"] == ["CHEBI:3"]
    assert rec["proposed_parents"][0]["id"] == "CHEBI:12"   # voted by butanoate, an anion
    assert rec["definition"]["template"] == (
        "A short-chain fatty acid anion that is the conjugate base of propanoic acid; major species at pH 7.3.")


def test_charge_sign_matching(ref: ReferenceSet):
    """Without charge matching the neutral acids outvote the anion."""
    loose = AddPolicy.model_validate({"groupings": None, "neighbours": {
        "min_similarity": 0.2, "match_charge_sign": False, "max_parents": 1}})
    rec = add_structure("CCC(=O)[O-]", ref, loose)
    assert rec["proposed_parents"][0]["id"] == "CHEBI:11"


def test_ids_follow_policy(ref: ReferenceSet, policy: AddPolicy):
    idp = IdentifierPolicy.model_validate({"molecule": {"prefix": "x.ik"}})
    rec = add_structure("CCCCC(=O)O", ref, policy, idp)
    assert rec["entity"]["id"] == "x.ik:NQPDZGIKBAWPEJ-UHFFFAOYSA-N"


@pytest.mark.parametrize("saturate_id,expected", [
    ("INCHIKEY:QNAYBMKLOCPYGJ-REOHCLBHSA-N", "chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N"),
    ("chemrof:zwitterion-QNAYBMKLOCPYGJ-REOHCLBHSA-N", "chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N.zwitterion"),
    ("chemrof:smiles-abc", "chemrof:smiles-abc"),
])
def test_policy_id(saturate_id, expected):
    assert policy_id(saturate_id, IdentifierPolicy()) == expected


def test_zwitterion_is_not_a_duplicate_of_the_neutral_form(ref: ReferenceSet):
    hits = duplicate_hits("QNAYBMKLOCPYGJ-REOHCLBHSA-N", "C[C@H]([NH3+])C(=O)[O-]", ref, True)
    assert hits[0]["id"] == "CHEBI:1"
    assert hits[0]["verdict"].startswith("same InChIKey, different structure")


def test_sulfoxide_is_not_a_zwitterion(ref: ReferenceSet, policy: AddPolicy):
    rec = add_structure("CCS(C)=O", ref, policy)
    assert rec["computed"]["zwitterion"] is False
    assert not rec["entity"]["id"].endswith(".zwitterion")


def test_salt_components(ref: ReferenceSet, policy: AddPolicy):
    rec = add_structure("N[C@@H](C)C(O)=O.Cl", ref, policy)
    assert any(f["known_as"] == ["CHEBI:1"] for f in rec["forms"])


def test_invalid_structure(ref: ReferenceSet, policy: AddPolicy):
    rec = add_structure("C1CC", ref, policy)
    assert rec["status"] == "invalid"


def test_molfile_input(ref: ReferenceSet, policy: AddPolicy, tmp_path: Path):
    from rdkit import Chem

    path = tmp_path / "x.mol"
    path.write_text(Chem.MolToMolBlock(Chem.MolFromSmiles("CCC(=O)O")))
    mol, issues = read_structure(str(path))
    assert Chem.MolToSmiles(mol) == "CCC(=O)O"
    assert add_structure(str(path), ref, policy)["entity"]["id"] == "CHEBI:3"


def test_extract_answer():
    assert extract_answer("thinking... <answer>x</answer> <answer>2-ethylimidazole</answer>") == "2-ethylimidazole"


def test_cli_add(chebi_dir: Path, tmp_path: Path):
    config = tmp_path / "config.yaml"
    config.write_text(yaml.safe_dump({"add": {"groupings": None, "neighbours": {"min_similarity": 0.2}}}))
    tsv = tmp_path / "in.tsv"
    tsv.write_text("label\tstructure\nA\tCCC(=O)[O-]\nB\tC1CC\n")
    out = tmp_path / "out.yaml"
    result = CliRunner().invoke(app, ["add", "-i", str(tsv), "-r", str(chebi_dir), "-c", str(config),
                                      "--no-llm", "-o", str(out)])
    assert result.exit_code == 0, result.output
    records = yaml.safe_load(out.read_text())
    assert [r["label"] for r in records] == ["A", "B"]
    assert records[0]["name"] == "propanoic acid(1-)"
    assert records[1]["status"] == "invalid"


def test_generated_stereo_parent(ref: ReferenceSet, policy: AddPolicy):
    """With no stereo-agnostic form known, the generated one is proposed as a new parent."""
    on = AddPolicy.model_validate({"groupings": None, "neighbours": {"generated_stereo_parent": True}})
    rec = add_structure("CC[C@H](C)C(=O)O", ref, on)   # (S)-2-methylbutanoic acid
    parent = rec["proposed_parents"][0]
    assert parent["source"].startswith("generated stereo-agnostic form")
    assert parent["inchikey"] == "WLAMNBDJUVNPJU-UHFFFAOYSA-N"


@pytest.fixture
def registry():
    from chemrof.grouping.evaluate import GroupingRegistry

    return GroupingRegistry([
        {"id": "CHEBI:11", "type": "GroupingBySmarts", "name": "short-chain fatty acid", "genus": "CHEBI:23367",
         "smarts_string": "[CH2][CX3](=O)[OX2H1]"},
        {"id": "chemrof:Acid", "type": "GroupingBySmarts", "name": "acid helper", "genus": "CHEBI:23367",
         "smarts_string": "[CX3](=O)[OX2H1]"},
    ])


@pytest.mark.parametrize("vote,grouping_parents,sources", [
    (True, False, {"neighbour vote"}),
    (False, True, {"grouping definition"}),
    (False, False, set()),
])
def test_placement_sources(ref: ReferenceSet, registry, vote, grouping_parents, sources):
    """Similarity voting and grouping-definition parents are switched independently."""
    policy = AddPolicy.model_validate({"groupings": None, "grouping_parents": grouping_parents,
                                       "neighbours": {"min_similarity": 0.2, "vote": vote}})
    rec = add_structure("CCCCC(=O)O", ref, policy, registry=registry)  # pentanoic acid
    assert {p["source"] for p in rec["proposed_parents"]} == sources
    assert bool(rec["neighbours"]) == vote
    if grouping_parents:  # the helper class is a member but has no CHEBI id, so it is not proposed
        assert [p["id"] for p in rec["proposed_parents"]] == ["CHEBI:11"]


def test_grouping_parent_exclude(ref: ReferenceSet, registry):
    policy = AddPolicy.model_validate({"groupings": None, "grouping_parents": True, "neighbours": {"vote": False},
                                       "grouping_parent_exclude": ["CHEBI:11"]})
    assert add_structure("CCCCC(=O)O", ref, policy, registry=registry)["proposed_parents"] == []


def test_stereo_parent_wins_over_groupings(ref: ReferenceSet, registry):
    """With stereo_parent_only, a stereo-agnostic form in the reference is the only parent."""
    policy = AddPolicy.model_validate({"groupings": None, "grouping_parents": True, "neighbours": {"vote": False}})
    rec = add_structure("C[C@@H](N)C(=O)O", ref, policy, registry=registry)  # D-alanine
    assert [p["id"] for p in rec["proposed_parents"]] == ["CHEBI:2"]
