"""Flag classes whose verdict depends on which tautomer is drawn.

Each labelled molecule is evaluated as ChEBI draws it and as the canonical tautomer of the
fixed canonicaliser (``tautomer_canonicaliser`` in config.yaml). One row per class with a flip,
either of the definition or of the reviewer's answers.

    uv run python autoresearch/tautomers.py autoresearch/tautomer_flips.tsv
"""

from __future__ import annotations

from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import typer
from rdkit import RDLogger

import evaluate as ev
from chemrof.conventions import ConventionSettings, canonical_tautomer
from chemrof.grouping.evaluate import GroupingRegistry
from prepare import ROOT


def canonical(smiles: list[str]) -> dict[str, str]:
    RDLogger.DisableLog("rdApp.*")
    settings = ConventionSettings.load(ROOT / "config.yaml").tautomer_canonicaliser
    return {s: canonical_tautomer(s, settings) for s in smiles}


def main(output: Path, jobs: int = 6) -> None:
    """Write the classes whose verdict flips between the drawn and the canonical tautomer."""
    bench = ev.Benchmark()
    reviewed, definitions = ev.ReviewedLabels(bench), bench.load()
    smiles = sorted({r["smiles"] for r in reviewed.rows})
    table: dict[str, str] = {}
    with ProcessPoolExecutor(jobs) as pool:
        for part in pool.map(canonical, [smiles[i::jobs * 8] for i in range(jobs * 8)]):
            table |= part
    answers: dict[tuple[str, str], set[str]] = defaultdict(set)
    for a in reviewed.answers:
        if a["convention"] == "TAUTOMER_OR_DRAWING":
            answers[a["class_id"], a["molecule"]].add(a["answer"])
    rows = []
    for c, labels in reviewed.by_class.items():
        if c not in definitions:
            continue
        registry = GroupingRegistry([definitions[x] for x in ev.closure(c, definitions)])
        changed = [r for r in labels if table[r["smiles"]] != r["smiles"]]
        flips = [r for r in changed if registry.is_member(c, r["smiles"]) != registry.is_member(c, table[r["smiles"]])]
        reviewer = [m for (x, m), given in answers.items() if x == c and {"IN", "OUT"} <= given]
        if flips or reviewer:
            rows.append({"class_id": c, "name": labels[0]["class_label"], "labels": len(labels), "redrawn": len(changed),
                         "definition_flips": len(flips), "lost_when_canonical": sum(registry.is_member(c, r["smiles"]) for r in flips),
                         "reviewer_flips": len(reviewer), "examples": " ".join([r["molecule"] for r in flips[:3]] + reviewer[:2])})
    rows.sort(key=lambda r: (-r["definition_flips"] / r["labels"], r["class_id"]))
    ev.write_rows(output, rows)
    print(f"{sum(table[s] != s for s in smiles)} of {len(smiles)} labelled molecules are redrawn; {len(rows)} classes flip, "
          f"{sum(r['definition_flips'] for r in rows)} definition verdicts and {sum(r['reviewer_flips'] for r in rows)} reviewer answers")


if __name__ == "__main__":
    typer.run(main)
