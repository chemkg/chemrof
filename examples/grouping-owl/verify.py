"""Run OWLAPI and HermiT on the public request and additional counterexamples."""

import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from chemrof.grouping.owl import compile_groupings


HERE = Path(__file__).resolve().parent
BASE = "https://example.org/grouping/"


def verification_request():
    request = json.loads((HERE / "request.json").read_text())
    # One untranslated conjunct, one missing disjunct and two cardinality probes.
    rules = [
        {"id": "Partial", "type": "GroupingByGenusAndDifferentiae", "genus": "CHEBI:35381",
         "differentiae": [{"on_property": "chemrof:carbon_atom_count", "min_value": 2},
                          {"smarts_string": "[OH]"}]},
        {"id": "IncompleteUnion", "type": "GroupingByUnion",
         "union_of_classes": ["chemrof:AldoseUnit", "unmapped"]},
        {"id": "AtLeastThree", "type": "GroupingByGenusAndGroupCount", "genus": "CHEBI:47778",
         "counted_group": "chemrof:CarboxylicEsterGroup", "min_value": 3},
        {"id": "NoEsters", "type": "GroupingByGenusAndGroupCount", "genus": "CHEBI:47778",
         "counted_group": "chemrof:CarboxylicEsterGroup", "max_value": 0},
    ]
    request["records"].extend(rules)
    request["iri_map"]["classes"].update({r["id"]: BASE + r["id"] for r in rules})
    return request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--classpath", help="optional OWLAPI + HermiT classpath, e.g. a ROBOT jar")
    args = parser.parse_args()
    verify(verification_request(), HERE / "entailments.txt", args.classpath)
    verify(json.loads((HERE / "purine.json").read_text()), HERE / "purine.txt", args.classpath)


def verify(request, cases, classpath):
    print(cases.name, flush=True)
    result = compile_groupings(request)
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        ontology = directory / "compiled.ofn"
        ontology.write_text(result["ontology"])
        if not classpath:
            cp_file = directory / "classpath"
            subprocess.run(["mvn", "-q", "-f", str(HERE / "pom.xml"),
                            "org.apache.maven.plugins:maven-dependency-plugin:3.6.1:build-classpath",
                            f"-Dmdep.outputFile={cp_file}"], check=True)
            classpath = cp_file.read_text().strip()
        subprocess.run(["java", "-cp", classpath, str(HERE / "Verify.java"), str(ontology),
                        str(cases)], check=True)


if __name__ == "__main__":
    main()
