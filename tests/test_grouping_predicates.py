"""V2 keeps external evidence separate from the logical class definition."""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from linkml_runtime import SchemaView

from chemrof.grouping.owl import RequestError, compile_groupings

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "examples/grouping-owl"


@pytest.fixture
def request_v2():
    return json.loads((HERE / "predicates.json").read_text())


def test_contract_and_coverage(request_v2):
    validator = Draft202012Validator(json.loads((HERE / "interface-v2.schema.json").read_text()))
    result = compile_groupings(request_v2)
    validator.validate(request_v2)
    validator.validate(result)
    assert result["predicates"] == request_v2["predicates"]
    assert [r["status"] for r in result["records"]] == ["equivalent"] * 3 + ["partial"]
    assert not any(r["circular"] for r in result["records"])
    assert result["coverage"]["with_direct_predicates"] == 3
    assert result["coverage"]["with_predicates"] == 4
    intersection, smarts, procedure, partial = result["records"]
    assert intersection["external_predicates"] == []
    assert intersection["predicate_dependencies"] == smarts["external_predicates"] == ["purineSkeleton@1"]
    assert procedure["external_predicates"] == partial["external_predicates"] == ["neutralFiveN@1"]
    assert partial["diagnostics"] == [{"code": "unbound_predicate", "path": "differentiae[1].predicate"}]
    assert len(partial["axioms"]) == 2
    assert "Declaration(NamedIndividual(<urn:demo:neutralFiveN-v1>))" in result["ontology"]
    assert "Declaration(Class(<urn:demo:neutralFiveN-v1>))" not in result["ontology"]
    assert "ClassAssertion(<https://w3id.org/chemrof/Pattern> <urn:demo:neutralFiveN-v1>)" in result["ontology"]
    assert "ObjectHasValue(<https://w3id.org/chemrof/matchesStructuralPattern>" in result["ontology"]


@pytest.mark.parametrize("local", ["Pattern", "SMARTSPattern", "matchesStructuralPattern"])
def test_reserved_vocabulary(request_v2, local):
    iri = "https://w3id.org/chemrof/" + local
    request_v2["iri_map"]["classes"]["collision"] = iri
    with pytest.raises(RequestError, match="reserved pattern vocabulary"):
        compile_groupings(request_v2)
    del request_v2["iri_map"]["classes"]["collision"]
    request_v2["predicates"]["purineSkeleton@1"]["iri"] = iri
    with pytest.raises(RequestError, match="distinct and dedicated"):
        compile_groupings(request_v2)


def test_smarts_pattern_is_an_individual(request_v2):
    ontology = compile_groupings(request_v2)["ontology"]
    assert "ClassAssertion(<https://w3id.org/chemrof/SMARTSPattern> <urn:demo:purineSkeleton-v1>)" in ontology
    assert "SubClassOf(<https://w3id.org/chemrof/SMARTSPattern> <https://w3id.org/chemrof/Pattern>)" in ontology
    assert "Declaration(Class(<urn:demo:purineSkeleton-v1>))" not in ontology


def test_schema(request_v2):
    schema = SchemaView(str(ROOT / "src/chemrof/schema/chemrof.yaml"))
    for spec in request_v2["predicates"].values():
        assert set(spec) <= set(schema.class_slots("StructuralPredicate"))
    for name in ("GroupingBySmarts", "GroupingDifferentia"):
        assert schema.induced_slot("predicate", name).range == "StructuralPredicate"


@pytest.mark.parametrize("key", ["meaning", "scope", "conventions", "evaluator_version", "implementation",
                                  "kind", "iri", "smarts_string"])
def test_incomplete_contract(request_v2, key):
    del request_v2["predicates"]["purineSkeleton@1"][key]
    with pytest.raises(RequestError):
        compile_groupings(request_v2)


@pytest.mark.parametrize("change", [{"iri": "urn:demo:PurineNucleobase"}, {"iri": "urn:demo:neutralFiveN-v1"},
                                     {"iri": "bad"}, {"kind": "unknown"}, {"scope": " "}, {"code": "raise"}])
def test_bad_contract(request_v2, change):
    request_v2["predicates"]["purineSkeleton@1"].update(change)
    with pytest.raises(RequestError):
        compile_groupings(request_v2)


@pytest.mark.parametrize("change, reason", [
    ({"predicate": "unknown@2"}, "unbound_predicate"),
    ({"predicate": "neutralFiveN@1"}, "predicate_kind_mismatch"),
    ({"smarts_string": "C"}, "pattern_mismatch"),
    ({"predicate": None}, "unbound_predicate"),
])
def test_smarts_requires_agreement(request_v2, change, reason):
    request_v2["records"][1].update(change)
    row = compile_groupings(request_v2)["records"][1]
    assert row["status"] == "partial"
    assert row["diagnostics"][0]["code"] == reason
    assert row["external_predicates"] == []
    assert len(row["axioms"]) == 1 and "urn:demo:Molecule" in row["axioms"][0]


def test_no_implicit_completeness_or_version(request_v2):
    del request_v2["records"][1]["definition_complete"]
    assert compile_groupings(request_v2)["records"][1]["status"] == "partial"
    request_v2["predicates"]["alias"] = request_v2["predicates"].pop("neutralFiveN@1")
    with pytest.raises(RequestError):
        compile_groupings(request_v2)


def test_mixed_and_inert(request_v2, tmp_path):
    sentinel = tmp_path / "sentinel"
    request_v2["predicates"]["neutralFiveN@1"]["implementation"] = f"open('{sentinel}', 'w')"
    rule = request_v2["records"][2]
    request_v2["iri_map"]["data_properties"] = {"n": {"iri": "urn:demo:n", "datatype": "xsd:integer"}}
    rule["differentiae"].extend([{"predicate": "purineSkeleton@1"}, {"on_property": "n", "min_value": 5}])
    row = compile_groupings(request_v2)["records"][2]
    assert row["status"] == "equivalent"
    assert "DataSomeValuesFrom" in row["axioms"][0]
    assert len(row["external_predicates"]) == 2
    rule["differentiae"][0]["value"] = True
    row = compile_groupings(request_v2)["records"][2]
    assert row["status"] == "partial"
    assert row["external_predicates"] == ["purineSkeleton@1"]
    assert row["diagnostics"][0]["code"] == "ambiguous_predicate"
    assert not sentinel.exists()


def test_circular_alias(request_v2):
    request_v2["iri_map"]["classes"]["alias"] = "urn:demo:PurineNucleobase"
    request_v2["records"][1]["genus"] = "alias"
    result = compile_groupings(request_v2)
    assert [r["circular"] for r in result["records"]] == [True, True, False, False]
