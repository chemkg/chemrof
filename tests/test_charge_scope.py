"""The definitions of mirrored classes behave as their recorded charge and salt scopes say.

``src/data/charge_scope/`` records which charge forms (``chebi.tsv``) and which salts, solvates and mixtures
(``salts.tsv``) each class covers. ``probes.tsv`` holds real entries of every form that meet each class's structure, or have a
component that does. A definition that accepts one outside its scope, or rejects one its scope covers, fails here.
"""

import csv
from collections import defaultdict
from pathlib import Path

import pytest
from rdkit import Chem

from chemrof.charge_scope import COMPOSITIONS, SALTS, covers, entity_form, read_records, read_scopes, validate_records
from chemrof.grouping.evaluate import GroupingRegistry, load_definitions, metaclass_of

ROOT = Path(__file__).resolve().parent.parent
RECORDS = ROOT / "src/data/charge_scope"
SCOPES = read_scopes(RECORDS / "chebi.tsv", RECORDS / "salts.tsv")
DEFINITIONS = {d["id"]: d for d in load_definitions(ROOT / "src/data/examples/valid")}
PROBES = defaultdict(list)
with open(ROOT / "src/data/charge_scope/probes.tsv") as fh:
    for _row in csv.DictReader(fh, delimiter="\t"):
        PROBES[_row["class_id"]].append(_row)


@pytest.fixture(scope="module")
def registry():
    return GroupingRegistry(DEFINITIONS.values())


def contradictions(class_id: str, registry: GroupingRegistry) -> list[str]:
    """Probes on which a definition and its recorded scope disagree."""
    out = []
    for p in PROBES[class_id]:
        mol = Chem.MolFromSmiles(p["smiles"])
        covered = covers(SCOPES[class_id], entity_form(mol), Chem.GetFormalCharge(mol))
        accepted = registry.is_member(class_id, p["smiles"])
        if accepted and not covered:
            out.append(f"accepts {p['form']} {p['molecule']} {p['smiles']}, outside its scope")
        if covered and not accepted and p["fits_structure"] == "true":
            out.append(f"rejects {p['form']} {p['molecule']} {p['smiles']}, which its scope covers")
    return out


def test_every_mirrored_class_has_a_scope():
    mirrored = {c for c, d in DEFINITIONS.items() if c.startswith("CHEBI:") and metaclass_of(d) != "MolecularComponentGroupingClass"}
    assert mirrored == set(SCOPES)


def test_scopes_are_valid():
    assert validate_records(read_records(RECORDS / "chebi.tsv").values()) == []
    assert validate_records(read_records(RECORDS / "salts.tsv").values(), SALTS) == []


def test_salts_that_count_are_kept_apart():
    """A class that takes in salts is a union of its single molecules and one helper class per kind."""
    taking = [c for c, s in SCOPES.items() if s["scope"] != "SALT" and any(covers(s, f, 0) for f in COMPOSITIONS)]
    assert taking
    for c in taking:
        parts = [DEFINITIONS[x] for x in DEFINITIONS[c]["union_of_classes"]]
        assert {metaclass_of(p) for p in parts[1:]} == {"GroupingByGenusAndComponent"}
        assert {p["component_in_class"] for p in parts[1:]} == {parts[0]["id"]}


@pytest.mark.parametrize("class_id", sorted(SCOPES))
def test_definition_follows_its_scope(class_id, registry):
    assert contradictions(class_id, registry) == []


@pytest.mark.parametrize("helper,forms", [
    ("chemrof:NeutralOrganicMolecule", {"NEUTRAL"}),
    ("chemrof:NeutralOrPermanentlyChargedOrganicMolecule", {"NEUTRAL", "PERMANENT_ION"}),
])
def test_the_check_notices_a_definition_that_ignores_charge(helper, forms):
    """If a scope's genus stopped restricting charge, most classes that use it would fail."""
    loose = {**DEFINITIONS, helper: {"id": helper, "type": "GroupingBySmarts", "genus": "CHEBI:23367", "smarts_string": "[#6]"}}
    users = [c for c in SCOPES if DEFINITIONS[c].get("genus") == helper and {p["form"] for p in PROBES[c]} - forms - set(COMPOSITIONS)]
    caught = [c for c in users if contradictions(c, GroupingRegistry(loose.values()))]
    assert users and caught == users


def test_the_check_notices_a_class_that_drops_or_adds_salts():
    c = "CHEBI:38835"  # xanthenes: salts of permanent ions count, ordinary salts do not
    parts = DEFINITIONS[c]["union_of_classes"]
    dropped = {**DEFINITIONS, c: {**DEFINITIONS[c], "type": "GroupingByUnion", "union_of_classes": parts[:1]}}
    assert any("rejects PERMANENT_ION_SALT" in p for p in contradictions(c, GroupingRegistry(dropped.values())))
    helper = parts[1]
    widened = {**DEFINITIONS, helper: {**DEFINITIONS[helper], "genus": "chemrof:Salt"}}
    assert any("accepts SALT" in p for p in contradictions(c, GroupingRegistry(widened.values())))
