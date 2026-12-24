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

from chemrof.charge_scope import (COMPOSITIONS, SALTS, charge_form, covers, entity_form, neutral_parent, principal_form, read_records,
                                  read_scopes, resonance_forms, validate_records)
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


# -- one verdict for every resonance form ------------------------------------------------------

DELOCALISED = [
    # the same ion drawn two ways, and its form
    ("rhodamine 110", "Nc1ccc2c(-c3ccccc3C(=O)O)c3ccc(N)cc3[o+]c2c1", "[NH2+]=c1ccc2c(-c3ccccc3C(=O)O)c3ccc(N)cc3oc-2c1", "PERMANENT_ION"),
    ("pelargonidin", "Oc1ccc(cc1)-c1[o+]c2cc(O)cc(O)c2cc1O", "[OH+]=C1C=CC(C=C1)=C1Oc2cc(O)cc(O)c2C=C1O", "PERMANENT_ION"),
    ("thionine", "Nc1ccc2nc3ccc(N)cc3[s+]c2c1", "Nc1ccc2nc3ccc(=[NH2+])cc-3sc2c1", "PERMANENT_ION"),
    ("4-amino-1-methylpyridinium", "C[n+]1ccc(N)cc1", "CN1C=CC(=[NH2+])C=C1", "PERMANENT_ION"),
    ("methylene blue cation", "CN(C)c1ccc2nc3ccc(N(C)C)cc3[s+]c2c1", "CN(C)c1ccc2nc3ccc(=[N+](C)C)cc-3sc2c1", "PERMANENT_ION"),
    ("4-(dimethylamino)pyridinium", "CN(C)c1cc[nH+]cc1", "C[N+](C)=c1cc[nH]cc1", "CATION"),
    ("metformin(1+)", "CN(C)C(=[NH2+])NC(N)=N", "C[N+](C)=C(N)NC(N)=N", "CATION"),
    ("2-aminothiazolium", "Nc1[nH+]ccs1", "Nc1[nH]cc[s+]1", "CATION"),
    ("proflavine(1+)", "Nc1ccc2cc3ccc(N)cc3[nH+]c2c1", "[NH2+]=c1ccc2cc3ccc(N)cc3[nH]c-2c1", "CATION"),
]


@pytest.mark.parametrize("name,one,other,form", DELOCALISED, ids=[d[0] for d in DELOCALISED])
def test_the_form_does_not_depend_on_the_resonance_form_drawn(name, one, other, form):
    drawn = [Chem.MolFromSmiles(s) for s in (one, other)]
    drawn += [m for d in drawn for m in resonance_forms(d)]
    assert {charge_form(m) for m in drawn} == {form}
    assert len({Chem.MolToSmiles(principal_form(m)) for m in drawn}) == 1
    assert len({Chem.MolToSmiles(neutral_parent(m)) for m in drawn}) == 1


@pytest.mark.parametrize("smiles", ["c1ccc(-c2ccc3ccccc3[o+]2)cc1", "Oc1ccc2ccc(-c3ccccc3)[o+]c2c1", "Oc1cc(O)c2cc(O)c(-c3ccc(O)c(O)c3)[o+]c2c1"])
def test_flavyliums_are_permanent_with_or_without_hydroxy_groups(smiles):
    assert charge_form(Chem.MolFromSmiles(smiles)) == "PERMANENT_ION"


def test_verdicts_do_not_depend_on_the_resonance_form(registry):
    """Every class, on the delocalised ions above: moving the charge changes no verdict."""
    for name, one, other, _ in DELOCALISED:
        members = [{c for c in SCOPES if registry.is_member(c, s)} for s in (one, other)]
        assert members[0] == members[1], name


@pytest.mark.parametrize("name,smiles,form", [
    ("sodium tetraphenylborate", "[Na+].c1ccc([B-](c2ccccc2)(c2ccccc2)c2ccccc2)cc1", "PERMANENT_ION_SALT"),
    ("potassium ferrocyanide", "N#[C][Fe-4]([C]#N)([C]#N)([C]#N)([C]#N)[C]#N.[K+].[K+].[K+].[K+]", "PERMANENT_ION_SALT"),
    ("tetramethylammonium chloride", "C[N+](C)(C)C.[Cl-]", "PERMANENT_ION_SALT"),
    ("sodium acetate", "CC(=O)[O-].[Na+]", "SALT"),
    ("potassium chloride", "[K+].[Cl-]", "SALT"),
    ("acetic acid with hydrogen chloride", "CC(=O)O.Cl", "MIXTURE"),
    ("phenol with hydrogen chloride", "Oc1ccccc1.Cl", "MIXTURE"),
    ("nitrobenzene with hydrogen chloride", "O=[N+]([O-])c1ccccc1.Cl", "MIXTURE"),
    ("nitrobenzene with acetic acid", "O=[N+]([O-])c1ccccc1.CC(=O)O", "MIXTURE"),
    ("trimethylamine hydrochloride", "CN(C)C.Cl", "SALT"),
    ("trimethylamine N-oxide hydrochloride", "C[N+](C)(C)[O-].Cl", "SALT"),
    ("pyridine N-oxide hydrochloride", "[O-][n+]1ccccc1.Cl", "SALT"),
    ("pyridinium acetate, drawn uncharged", "c1ccncc1.CC(=O)O", "SALT"),
])
def test_kinds_of_salt(name, smiles, form):
    assert entity_form(Chem.MolFromSmiles(smiles)) == form


def test_moving_a_charge_is_not_moving_a_proton(registry):
    """A betaine whose cation is delocalised has no uncharged tautomer, so it is not a zwitterion."""
    betaine = "CN(C)c1cc[n+](CC(N)C(=O)[O-])cc1"
    assert charge_form(Chem.MolFromSmiles(betaine)) == "NEUTRAL"
    assert not registry.is_member("CHEBI:35238", betaine)  # amino-acid zwitterion
