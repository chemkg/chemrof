"""Exercise the compiler on the public repository corpus and check demo provenance."""

from collections import Counter
import json
from pathlib import Path

from rdkit import Chem

from chemrof.grouping.evaluate import GroupingRegistry, load_definitions
from chemrof.grouping.owl import compile_groupings
from chemrof.grouping.properties import compute_property


HERE = Path(__file__).resolve().parent


def public_map(records, roles):
    """A demo consumer's vocabulary policy, confined to this corpus experiment."""
    classes, descriptors = {}, {}
    prefixes = {"CHEBI": "http://purl.obolibrary.org/obo/CHEBI_", "chemrof": "https://w3id.org/chemrof/"}
    for record in records:
        ids = [record["id"]]
        for slot in ("intersection_of_classes", "union_of_classes", "subtype_of"):
            ids.extend(record.get(slot, []))
        for part in [record, *record.get("differentiae", [])]:
            ids.extend(part[k] for k in ("genus", "counted_group", "component_in_class") if k in part)
            if "on_property" in part:
                key = part["on_property"]
                datatype = part.get("value_datatype", "xsd:string") if "value" in part else "xsd:integer"
                binding = {"iri": "https://example.org/descriptor/" + key.split(":", 1)[1], "datatype": datatype}
                assert descriptors.setdefault(key, binding) == binding
        for ident in ids:
            prefix, local = ident.split(":", 1)
            classes[ident] = prefixes[prefix] + local
    return {"classes": classes, "data_properties": descriptors, "object_properties": roles}


def main():
    definitions = load_definitions(HERE.parents[1] / "src/data/examples/valid")
    registry = GroupingRegistry(definitions)
    request = json.loads((HERE / "request.json").read_text())
    for demo in request["records"]:
        source = registry.definitions[demo["id"]]
        assert demo == {k: v for k, v in source.items() if k not in {"description", "classification_examples"}}

    # Reconstruct the specimen premises used in entailments.txt from real SMILES.
    hexose = registry.definitions["CHEBI:18133"]
    specimens = {ex["example_entity"]: ex for ex in hexose["classification_examples"]}
    for ident, carbons, expected in [("CHEBI:167473", 6, True), ("CHEBI:16016", 3, False)]:
        ex = specimens[ident]
        smiles = ex["smiles_string"]
        assert ex["expected_member"] is expected
        assert registry.is_member(hexose["genus"], smiles)
        assert compute_property(hexose["on_property"], Chem.MolFromSmiles(smiles)) == carbons
        assert registry.is_member(hexose["id"], smiles) is expected
        print(ident, ex["name"], carbons, expected)

    request["records"] = definitions
    for map_name, mapping in [("demo", request["iri_map"]),
                              ("public corpus", public_map(definitions, request["iri_map"]["object_properties"]))]:
        response = compile_groupings(dict(request, iri_map=mapping))
        print(json.dumps({"map": map_name, "records": len(definitions),
                          "statuses": Counter(r["status"] for r in response["records"]),
                          "coverage": response["coverage"]}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
