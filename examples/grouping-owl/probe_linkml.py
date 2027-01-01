"""Reproduce the native linkml-owl experiment from a full ChEMROF checkout."""

import json
from importlib.metadata import version
from pathlib import Path

from chemrof.converter.owl_output import dicts_to_owl


def logical_axioms(record):
    ontology = dicts_to_owl([record])
    return [line.strip() for line in ontology.splitlines()
            if line.strip().startswith(("EquivalentClasses(", "SubClassOf("))]


if __name__ == "__main__":
    records = json.loads(Path(__file__).with_name("request.json").read_text())["records"]
    for record in records:
        print(record["type"], *logical_axioms(record), sep="\n")
    original = logical_axioms(records[0])
    with_extra = logical_axioms(dict(records[0], additional_condition="requires an external procedure"))
    assert original == with_extra
    print(f"linkml-owl {version('linkml-owl')}: the additional condition leaves the equivalence unchanged.")
