"""Run chemrof's auto-naming on the GO stereodescriptor test set and compare.

For each row of go_stereodescriptor_examples.tsv, the stereo-free parent is
seeded into :func:`chemrof.converter.saturate.saturate` under ``parent_name``,
and the name chemrof derives for the row's stereoisomer is compared with the
GO rule's expected form. The systematic name from the openclatura enricher
(chemrof's other naming path) is reported alongside when openclatura is
installed.

Usage::

    uv run --with openclatura python tests/data/stereodescriptors/compare_naming.py > results.tsv
"""

import csv
import sys
from pathlib import Path

from rdkit import Chem, RDLogger

from chemrof.converter.autochain import _strip_stereo
from chemrof.converter.saturate import saturate

RDLogger.DisableLog("rdApp.*")
HERE = Path(__file__).parent


def chemrof_name(smiles: str, parent_name: str) -> str:
    """The name chemrof's stereo generator + derive_names give this stereoisomer."""
    target = Chem.MolToSmiles(Chem.MolFromSmiles(smiles))
    parent = Chem.MolToSmiles(_strip_stereo(Chem.MolFromSmiles(smiles)))
    graph = saturate([{"structure": parent, "name": parent_name}], generators=("stereo",))
    for e in graph:
        mol = Chem.MolFromSmiles(e.get("smiles_string", ""))
        if mol is not None and Chem.MolToSmiles(mol) == target:
            return e["name"]
    return "(not generated)"


def openclatura_name(smiles: str) -> str:
    try:
        from openclatura import name
    except ImportError:
        return ""
    result = name(smiles)
    return result.name if result.ok else ""


def main() -> None:
    with open(HERE / "go_stereodescriptor_examples.tsv") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    out = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    out.writerow(["section", "go_expected", "chebi_id", "chebi_label", "chemrof_name", "agree", "openclatura_name"])
    for r in rows:
        got = chemrof_name(r["smiles"], r["parent_name"])
        out.writerow(
            [r["section"], r["go_expected"], r["chebi_id"], r["chebi_label"], got,
             "yes" if got == r["go_expected"] else "no", openclatura_name(r["smiles"])]
        )


if __name__ == "__main__":
    main()
