"""Tests for the identifier policy and content-based grouping identifiers."""

from pathlib import Path

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from chemrof.cli.main import app
from chemrof.grouping.evaluate import load_definitions
from chemrof.grouping.identifier import assigned_id, canonical_form, grouping_ids
from chemrof.identifier_policy import IdentifierPolicy

ROOT = Path(__file__).parent.parent
EXAMPLES = ROOT / "src" / "data" / "examples" / "valid"
CONFIG = ROOT / "config.yaml"

ACID = {"id": "CHEBI:33575", "type": "GroupingBySmarts", "genus": "CHEBI:23367", "smarts_string": "[CX3](=O)[OX2H1]"}
GROUP = {"id": "CHEBI:46883", "type": "MolecularComponentGroupingClass", "smarts_string": "[CX3](=O)[OX2H1]"}
DIACID = {"id": "CHEBI:35692", "type": "GroupingByGenusAndGroupCount", "name": "dicarboxylic acid",
          "genus": "CHEBI:33575", "counted_group": "CHEBI:46883", "min_value": 2, "max_value": 2}

#: The recommended defaults, and the alternative Chris may choose: hash as the id, Merkle references.
DEFAULT = IdentifierPolicy()
HASH_AS_ID = IdentifierPolicy.load(**{"grouping.id_mode": "hash_as_id", "grouping.references": "hash"})
#: A different hash: algorithm, encoding, length and version tag all changed.
OTHER_HASH = IdentifierPolicy.model_validate(
    {"grouping": {"hash": {"version": "x2", "algorithm": "sha512", "encoding": "hex", "length": 32}}})
POLICIES = [pytest.param(DEFAULT, id="default"), pytest.param(HASH_AS_ID, id="hash_as_id"),
            pytest.param(OTHER_HASH, id="other_hash")]


def _id(diacid: dict, policy: IdentifierPolicy = DEFAULT, acid: dict = ACID) -> str:
    return grouping_ids([acid, GROUP, diacid], policy)[diacid["id"]]


@pytest.fixture(scope="module")
def definitions() -> list[dict]:
    return load_definitions(EXAMPLES)


def test_config_yaml_illustrates_the_defaults():
    assert IdentifierPolicy.load(CONFIG) == DEFAULT


def test_unknown_config_key_is_an_error():
    with pytest.raises(ValidationError):
        IdentifierPolicy.model_validate({"grouping": {"hash": {"bits": 100}}})


@pytest.mark.parametrize("policy", POLICIES)
def test_format(policy):
    h = _id(DIACID, policy)
    hp = policy.grouping.hash
    assert h.startswith(hp.version)
    assert len(h) == len(hp.version) + hp.length


def test_hash_settings_change_the_hash():
    assert _id(DIACID) != _id(DIACID, OTHER_HASH)


@pytest.mark.parametrize("policy", POLICIES)
@pytest.mark.parametrize("change", [
    {"name": "diacid"},
    {"description": "two carboxy groups"},
    {"classification_examples": [{"smiles_string": "OC(=O)CC(O)=O", "expected_member": True}]},
    {"min_value": 2.0},
    {"max_value": "2"},
    {"genus": "http://purl.obolibrary.org/obo/CHEBI_33575"},
])
def test_non_logical_changes_keep_the_hash(policy, change):
    assert _id({**DIACID, **change}, policy) == _id(DIACID, policy)


@pytest.mark.parametrize("policy", POLICIES)
def test_own_id_is_not_hashed(policy):
    assert _id({**DIACID, "id": "chemrof:Diacid"}, policy) == _id(DIACID, policy)


@pytest.mark.parametrize("policy", POLICIES)
@pytest.mark.parametrize("change", [
    {"min_value": 3},
    {"max_value": None},
    {"type": "GroupingByGenusAndRangeRestriction"},
    {"counted_group": "chemrof:CarboxylateGroup"},
])
def test_logical_changes_change_the_hash(policy, change):
    assert _id({**DIACID, **change}, policy) != _id(DIACID, policy)


def test_excluded_slots_are_configurable():
    """Moving 'description' out of the excluded list makes it count (it then needs a role)."""
    slots = DEFAULT.grouping.slots.model_dump()
    slots["excluded"] = [s for s in slots["excluded"] if s != "description"]
    slots["string"] = slots["string"] + ["description"]
    policy = IdentifierPolicy.model_validate({"grouping": {"slots": slots}})
    assert _id({**DIACID, "description": "x"}, policy) != _id({**DIACID, "description": "y"}, policy)


def test_set_valued_slots_are_unordered():
    a = {"id": "chemrof:X", "type": "GroupingByIntersection", "intersection_of_classes": ["CHEBI:1", "CHEBI:2"]}
    b = {**a, "intersection_of_classes": ["CHEBI:2", "CHEBI:1", "CHEBI:2"]}
    assert grouping_ids([a])["chemrof:X"] == grouping_ids([b])["chemrof:X"]


def test_differentiae_are_unordered():
    d1 = {"on_property": "chemrof:carbon_atom_count", "min_value": 27}
    d2 = {"on_property": "chemrof:ring_count", "max_value": 4}
    a = {"id": "chemrof:X", "type": "GroupingByGenusAndDifferentiae", "genus": "CHEBI:1", "differentiae": [d1, d2]}
    b = {**a, "differentiae": [d2, d1]}
    assert grouping_ids([a])["chemrof:X"] == grouping_ids([b])["chemrof:X"]


def test_reference_mode_controls_the_cascade():
    edited_acid = {**ACID, "smarts_string": "C(=O)[OH]"}
    assert _id(DIACID, DEFAULT, edited_acid) == _id(DIACID, DEFAULT)
    assert _id(DIACID, HASH_AS_ID, edited_acid) != _id(DIACID, HASH_AS_ID)


@pytest.mark.parametrize("policy,class_id,expected", [
    (DEFAULT, "CHEBI:15889", "CHEBI:15889"),
    (DEFAULT, "chemrof:AldoseOrKetose", "chemrof:AldoseOrKetose"),
    (DEFAULT, None, "chemrof.grouping:g1abc"),
    (HASH_AS_ID, "CHEBI:15889", "CHEBI:15889"),
    (HASH_AS_ID, "chemrof:AldoseOrKetose", "chemrof.grouping:g1abc"),
    (IdentifierPolicy.load(**{"grouping.preserve_id_prefixes": [], "grouping.id_mode": "hash_as_id"}),
     "CHEBI:15889", "chemrof.grouping:g1abc"),
])
def test_assigned_id(policy, class_id, expected):
    assert assigned_id(class_id, "g1abc", policy) == expected


def test_unknown_slot_is_an_error():
    with pytest.raises(ValueError, match="no role"):
        canonical_form({**DIACID, "new_logical_slot": 1}, DEFAULT.expand)


def test_unknown_prefix_is_an_error():
    with pytest.raises(ValueError, match="unknown prefix"):
        DEFAULT.expand("NOPE:1")


@pytest.mark.parametrize("policy,expected", [
    (DEFAULT, "chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N.racemate"),
    (IdentifierPolicy.model_validate({"molecule": {"prefix": "ik", "namespace": "https://example.org/ik/",
                                                   "qualifier_separator": "/", "qualifiers": {"racemate": "rac"}}}),
     "ik:QNAYBMKLOCPYGJ-REOHCLBHSA-N/rac"),
])
def test_molecule_curie(policy, expected):
    assert policy.molecule_curie("QNAYBMKLOCPYGJ-REOHCLBHSA-N", "racemate") == expected
    prefix, local = expected.split(":")
    assert policy.expand(expected) == policy.molecule.namespace + local


def test_molecule_curie_rejects_unknown_qualifier_and_nonstandard_key():
    with pytest.raises(ValueError, match="unknown qualifier"):
        DEFAULT.molecule_curie("QNAYBMKLOCPYGJ-REOHCLBHSA-N", "tautomer")
    with pytest.raises(ValueError, match="standard"):
        DEFAULT.molecule_curie("QNAYBMKLOCPYGJ-REOHCLBHNA-N")
    anykey = IdentifierPolicy.load(**{"molecule.inchikey": "any"})
    assert anykey.molecule_curie("QNAYBMKLOCPYGJ-REOHCLBHNA-N").endswith("NA-N")


@pytest.mark.parametrize("policy", POLICIES)
def test_no_collisions_in_example_definitions(definitions, policy):
    ids = grouping_ids(definitions, policy)
    assert len(set(ids.values())) == len(definitions)


class TestCLI:
    runner = CliRunner()

    def _rows(self, *args):
        result = self.runner.invoke(app, ["grouping-id", "-d", str(EXAMPLES), *args])
        assert result.exit_code == 0, result.output
        return [line.split("\t") for line in result.output.strip().splitlines()]

    def test_grouping_id_defaults(self, definitions):
        [row] = self._rows("--config", str(CONFIG), "--only", "CHEBI:15889")
        assert row == ["CHEBI:15889", "sterol", grouping_ids(definitions)["CHEBI:15889"], "CHEBI:15889"]

    def test_grouping_id_overrides(self, definitions):
        [row] = self._rows("--config", str(CONFIG), "--id-mode", "hash_as_id", "-r", "hash",
                           "--only", "chemrof:AldoseOrKetose")
        h = grouping_ids(definitions, HASH_AS_ID)["chemrof:AldoseOrKetose"]
        assert row[2:] == [h, f"chemrof.grouping:{h}"]

    def test_grouping_id_config_file(self, tmp_path):
        cfg = tmp_path / "c.yaml"
        cfg.write_text("identifiers:\n  grouping:\n    hash: {version: z9, length: 8}\n")
        rows = self._rows("--config", str(cfg))
        assert all(r[2].startswith("z9") and len(r[2]) == 10 for r in rows)

    def test_grouping_id_canonical(self, definitions):
        rows = self._rows("--config", str(CONFIG), "--canonical")
        assert len(rows) == len(definitions)
        assert all(len(r) == 5 and r[4].startswith("{") for r in rows)


def test_predicate_version_changes_identity():
    a = dict(ACID, predicate="acid@1")
    b = dict(a, predicate="acid@2")
    assert grouping_ids([a]) != grouping_ids([b])
