"""Check the current definitions on molecules no label covers.

The keep rule consults the held-out labels at every try, so their score is slightly optimistic. This
draws random structural classes and, for each, accepted molecules that were never labelled, and has them
reviewed blind. The verdicts are written to a file of their own and are never used for scoring.

    uv run python autoresearch/audit.py autoresearch/audit.tsv
"""

from __future__ import annotations

import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import typer

import evaluate as ev
import labels as lab


def main(output: Path, classes: int = 80, per_class: int = 8, seed: int = 20261223, jobs: int = 10) -> None:
    """Write one row per audited molecule and print the precision they imply."""
    bench = ev.Benchmark()
    reviewed, definitions = ev.ReviewedLabels(bench), bench.load()
    rng = random.Random(seed)
    eligible = sorted(c for c in reviewed.by_class if c in definitions and c not in reviewed.policy.origin_track_classes)
    predicted = bench.predict(definitions, eligible)
    bench.close()
    chosen: dict[str, list[int]] = {}
    for c in rng.sample(eligible, len(eligible)):
        labelled = {r["molecule"] for r in reviewed.by_class[c]} | {c}
        pool = [int(i) for i in np.flatnonzero(predicted[c]) if bench.ids[i] not in labelled]
        if len(pool) >= per_class and len(chosen) < classes:
            chosen[c] = rng.sample(pool, per_class)
    with ThreadPoolExecutor(jobs) as pool_:
        replies = list(pool_.map(lambda c: lab.judge(bench, c, [bench.labels["keys"][i] for i in chosen[c]], reviewed.policy, reviewed.settings), chosen))
    rows, shares = [], []
    for c, reply in zip(chosen, replies):
        verdicts = {v["n"]: v for v in reply["verdicts"]}
        for n, i in enumerate(chosen[c], 1):
            rows.append({"class_id": c, "name": bench.labels["names"][c], "molecule": bench.ids[i], "stars": int(bench.stars[i]),
                         "chebi_member": bool(bench.members(c)[i]), "verdict": verdicts[n]["verdict"], "reason": verdicts[n]["reason"], "smiles": bench.labels["keys"][i]})
        decided = [verdicts[n]["verdict"] for n in range(1, len(chosen[c]) + 1) if verdicts[n]["verdict"] in ("IN", "OUT")]
        if decided:
            shares.append(decided.count("IN") / len(decided))
    ev.write_rows(output, rows)
    print(f"{len(chosen)} classes, {len(rows)} molecules: {sum(r['verdict'] == 'IN' for r in rows)} IN, {sum(r['verdict'] == 'OUT' for r in rows)} OUT, "
          f"{sum(r['verdict'] not in ('IN', 'OUT') for r in rows)} undecided; mean precision {sum(shares) / len(shares):.3f}, standard error {np.std(shares, ddof=1) / len(shares) ** .5:.3f}")


if __name__ == "__main__":
    typer.run(main)
