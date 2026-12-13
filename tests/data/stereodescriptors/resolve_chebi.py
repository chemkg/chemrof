"""Fill ChEBI label, structure and CIP labels into the stereodescriptor test set.

Reads ChEBI from a local semsql build (``runoak -i sqlite:obo:chebi`` downloads
it to ~/.data/oaklib/chebi.db). Re-resolves the TSV; the input columns are
section, go_expected, parent_name, chebi_id and note::

    uv run python tests/data/stereodescriptors/resolve_chebi.py \\
        tests/data/stereodescriptors/go_stereodescriptor_examples.tsv > resolved.tsv
"""

import csv
import sqlite3
import sys
from pathlib import Path

from rdkit import Chem, RDLogger
from rdkit.Chem import FindMolChiralCenters, rdCIPLabeler

RDLogger.DisableLog("rdApp.*")
DB = sqlite3.connect(Path.home() / ".data/oaklib/chebi.db")


def value(curie: str, predicate: str) -> str:
    row = DB.execute(
        "select value from statements where subject=? and predicate=? limit 1", (curie, predicate)
    ).fetchone()
    return row[0] if row else ""


def resolve(row: dict) -> dict:
    curie = row["chebi_id"]
    row["chebi_label"] = value(curie, "rdfs:label")
    mol = Chem.MolFromSmiles(value(curie, "chemrof:smiles_string"))
    if mol is None:  # ChEBI SMILES RDKit cannot kekulize: rebuild from the InChI
        mol = Chem.MolFromInchi(value(curie, "chemrof:inchi_string"))
    assert mol is not None, curie
    row["smiles"] = Chem.MolToSmiles(mol)
    mol = Chem.MolFromSmiles(row["smiles"])  # atom indices below refer to this SMILES
    labelled = Chem.Mol(mol)
    rdCIPLabeler.AssignCIPLabels(labelled)
    row["cip"] = " ".join(
        f"{a.GetIdx()}{a.GetSymbol()}:{a.GetProp('_CIPCode')}" for a in labelled.GetAtoms() if a.HasProp("_CIPCode")
    )
    row["cip_legacy_rdkit"] = " ".join(f"{i}:{label}" for i, label in FindMolChiralCenters(mol))
    return row


def main(path: str) -> None:
    with open(path) as f:
        rows = [resolve(r) for r in csv.DictReader(f, delimiter="\t")]
    out = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
    out.writeheader()
    out.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1])
