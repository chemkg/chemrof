"""Contract, mapping, and partial translation regressions for the JSON compiler."""

import json
from pathlib import Path
import subprocess
import sys

import pyhornedowl
import pytest
from jsonschema import Draft202012Validator

from chemrof.grouping.owl import RequestError, compile_groupings


DEMO = Path(__file__).resolve().parents[1] / "examples" / "grouping-owl" / "request.json"


@pytest.fixture
def request_v1():
    return json.loads(DEMO.read_text())


def test_public_rules_and_cli(request_v1):
    expected = compile_groupings(request_v1)
    validator = Draft202012Validator(json.loads(DEMO.with_name("interface-v1.schema.json").read_text()))
    validator.validate(request_v1)
    validator.validate(expected)
    assert [row["status"] for row in expected["records"]] == ["equivalent"] * 7 + ["partial", "skipped"]
    assert expected["coverage"]["by_reason"] == {"procedural_condition": 2, "procedural_rule": 2}
    result = subprocess.run([sys.executable, "-m", "chemrof.grouping.owl"], input=DEMO.read_text(),
                            text=True, capture_output=True, check=True)
    assert json.loads(result.stdout) == expected


def test_extra_condition_on_boolean(request_v1):
    row = request_v1["records"][0]
    row["future_filter"] = True
    result = compile_groupings(request_v1)["records"][0]
    assert result["status"] == "partial"
    assert len(result["axioms"]) == 2
    assert all(a.startswith("SubClassOf(") for a in result["axioms"])
    assert result["diagnostics"] == [{"code": "unsupported_condition", "path": "future_filter"}]


def test_partial_union_and_extra_constraint(request_v1):
    rule = request_v1["records"][1]
    rule["union_of_classes"][1] = "unknown"
    result = compile_groupings(request_v1)["records"][1]
    assert result["axioms"] == [
        "SubClassOf(<https://w3id.org/chemrof/AldoseUnit> <https://w3id.org/chemrof/AldoseOrKetose>)"
    ]
    rule["smarts_string"] = "C"
    assert compile_groupings(request_v1)["records"][1]["axioms"] == []


def test_necessary_only_union_never_promotes_members(request_v1):
    rule = request_v1["records"][1]
    rule["definition_complete"] = False
    result = compile_groupings(request_v1)["records"][1]
    assert result["status"] == "partial"
    assert len(result["axioms"]) == 1 and "ObjectUnionOf" in result["axioms"][0]
    assert result["diagnostics"][0]["code"] == "necessary_only"
    rule["union_of_classes"][1] = "unknown"
    assert compile_groupings(request_v1)["records"][1]["axioms"] == []


@pytest.mark.parametrize("change,code", [
    ({"min_value": True}, "invalid_bound"),
    ({"max_value": None}, "invalid_bound"),
    ({"min_value": 7}, "invalid_bounds"),
    ({"on_property": "absent"}, "unmapped_descriptor"),
    ({"on_property": "chemrof:is_neutral_form"}, "datatype_mismatch"),
])
def test_invalid_ranges_keep_only_genus(request_v1, change, code):
    request_v1["records"][2].update(change)
    result = compile_groupings(request_v1)["records"][2]
    assert result["status"] == "partial"
    assert len(result["axioms"]) == 1 and "CHEBI_35381" in result["axioms"][0]
    assert result["diagnostics"][0]["code"] == code


def test_partial_mixed_rule_and_missing_relation(request_v1):
    rule = request_v1["records"][6]
    rule["differentiae"].append({"on_property": "chemrof:elemental_charge", "value": "1",
                                 "min_value": 0, "value_datatype": "xsd:integer"})
    del request_v1["iri_map"]["object_properties"]["counted_group"]
    result = compile_groupings(request_v1)["records"][6]
    assert {d["path"] for d in result["diagnostics"]} == {
        "differentiae[0].counted_group", "differentiae[2].min_value"
    }
    assert len(result["axioms"]) == 2
    assert any("DataHasValue" in a for a in result["axioms"])
    assert all("Cardinality" not in a and "EquivalentClasses" not in a for a in result["axioms"])


def test_empty_and_unmapped_operands(request_v1):
    request_v1["records"][0]["intersection_of_classes"] = []
    del request_v1["iri_map"]["classes"]["CHEBI:18133"]
    result = compile_groupings(request_v1)
    assert result["records"][0]["diagnostics"][0]["code"] == "invalid_operands"
    assert result["records"][2]["diagnostics"] == [{"code": "unmapped_class", "path": "id"}]
    assert "CHEBI_18133" not in result["ontology"]


def test_unsupported_procedural_type_preserves_asserted_parent(request_v1):
    rule = request_v1["records"][-1]
    rule["type"] = "other:GroupingByIntersection"
    rule["subtype_of"] = ["CHEBI:33709"]
    result = compile_groupings(request_v1)["records"][-1]
    assert result["status"] == "partial" and len(result["axioms"]) == 1
    assert result["diagnostics"][0] == {"code": "unsupported_rule", "path": "type"}


def test_literal_remains_one_literal(request_v1):
    text = 'A "\\)" SubClassOf(<urn:test:A> <urn:test:B>)'
    rule = request_v1["records"][3]
    rule.update(value=text, value_datatype="xsd:string")
    request_v1["iri_map"]["data_properties"][rule["on_property"]]["datatype"] = "xsd:string"
    request_v1["records"] = [rule]
    result = compile_groupings(request_v1)
    parsed = pyhornedowl.open_ontology_from_string(result["ontology"], "ofn")
    equivalent, = [c.component for c in parsed.get_axioms()
                   if isinstance(c.component, pyhornedowl.model.EquivalentClasses)]
    expression, = [x for x in equivalent.first if isinstance(x, pyhornedowl.model.ObjectIntersectionOf)]
    restriction, = [x for x in expression.first if isinstance(x, pyhornedowl.model.DataHasValue)]
    assert restriction.l.literal == text
    assert len(parsed.get_classes()) == 2


@pytest.mark.parametrize("iri", ["http://example.org/X> Bad(", "http://example.org/X\n",
                                 "CHEBI:1234", "relative", "https://", "urn:"])
def test_invalid_iri_rejected(request_v1, iri):
    request_v1["iri_map"]["classes"]["CHEBI:17855"] = iri
    with pytest.raises(RequestError):
        compile_groupings(request_v1)


def test_collisions_rejected(request_v1):
    mapping = request_v1["iri_map"]
    iri = mapping["data_properties"]["chemrof:carbon_atom_count"]["iri"]
    mapping["object_properties"]["counted_group"] = iri
    with pytest.raises(RequestError, match="data and an object property"):
        compile_groupings(request_v1)
    del mapping["object_properties"]
    request_v1["records"].append(dict(request_v1["records"][0], id="alias"))
    mapping["classes"]["alias"] = mapping["classes"]["CHEBI:33856"]
    with pytest.raises(RequestError, match="multiple definitions"):
        compile_groupings(request_v1)


def test_duplicate_operands_reduce_to_one_class(request_v1):
    rule = request_v1["records"][0]
    a, b = rule["intersection_of_classes"]
    classes = request_v1["iri_map"]["classes"]
    classes[b] = classes[a]
    assert "IntersectionOf" not in compile_groupings(request_v1)["records"][0]["axioms"][0]
    classes[a] = classes[b] = classes[rule["id"]]
    result = compile_groupings(request_v1)["records"][0]
    assert result["status"] == "skipped"
    assert result["diagnostics"][0]["code"] == "tautological_definition"


@pytest.mark.parametrize("source", ['{"version":1,"version":1}', '{"version":true,"records":[],"iri_map":{}}',
                                    '{"version":2,"records":[],"iri_map":{}}', '{"version":NaN}'])
def test_cli_rejects_invalid_request(source):
    result = subprocess.run([sys.executable, "-m", "chemrof.grouping.owl"], input=source,
                            text=True, capture_output=True)
    assert result.returncode == 2 and not result.stdout
    assert json.loads(result.stderr)["error"]
