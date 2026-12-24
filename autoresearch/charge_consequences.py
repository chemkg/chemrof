"""What a change of recorded scopes did: entities that left or joined each class, by star rating, with examples.

Compares an earlier set of definitions, a YAML list, with those in the working tree. ``wrongly_accepted_before`` counts
what the earlier definition accepted outside the scope, ``left`` and ``joined`` the actual changes.

    uv run python autoresearch/charge_consequences.py out.tsv --before-file earlier.yaml
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

import numpy as np
import typer
import yaml

import evaluate as ev
from chemrof.charge_scope import read_scopes
from prepare import HERE, ROOT


KINDS = {"proton_ions": ("ANION", "CATION"), "permanent_ions": ("PERMANENT_ION",), "zwitterions": ("ZWITTERION",), "salts": ("SALT",), "permanent_ion_salts": ("PERMANENT_ION_SALT",), "solvates": ("SOLVATE",), "mixtures": ("MIXTURE", "DETACHED_PROTON")}


def main(output: Path, before_file: Path = typer.Option(..., help="YAML list of the definitions to compare with.")) -> None:
    """Write one row per mirrored class."""
    bench = ev.Benchmark()
    before = {d["id"]: d for d in yaml.safe_load(before_file.read_text())}
    after, scopes = bench.load(), read_scopes(ROOT / "src/data/charge_scope/chebi.tsv", ROOT / "src/data/charge_scope/salts.tsv")
    classes = sorted(scopes)
    old, new = bench.predict(before, classes), bench.predict(after, classes)
    conflicts_before = ev.scope_conflicts(bench, before, scopes, classes)
    conflicts_after = ev.scope_conflicts(bench, after, scopes, classes)
    bench.close()
    with open(HERE / "results.tsv") as fh:
        tries = {r["class_id"]: r["kept"] for r in csv.DictReader(fh, delimiter="\t") if r["run"] == "2" and "neutral name" in r["note"]}
    names, forms = bench.labels["names"], bench.charge_forms

    def show(mask: np.ndarray, n: int = 3) -> str:
        rows = sorted(np.flatnonzero(mask), key=lambda i: (-bench.stars[i], len(bench.labels["keys"][i])))
        return "; ".join(f"{bench.ids[i]} {names.get(bench.ids[i], '')}" for i in rows[:n])

    rows, stars = [], Counter()
    for c in classes:
        truth = bench.members(c)
        left, joined = old[c] & ~new[c], new[c] & ~old[c]
        leaked = conflicts_before[c][0]
        row = {"class_id": c, "name": names[c], "scope": scopes[c]["scope"], "permanent_ions": scopes[c]["permanent_ions"], "zwitterions": scopes[c]["zwitterions"],
               **{k: scopes[c][k] for k in ("salts", "permanent_ion_salts", "solvates", "mixtures")},
               "neutral_genus_try": tries.get(c, ""), "accepted_before": int(old[c].sum()), "accepted_after": int(new[c].sum()),
               "wrongly_accepted_before": int(leaked.sum()), **{f"wrongly_accepted_{f.lower()}": int((leaked & (forms == f)).sum()) for f in (*ev.CHARGE_FORMS, *ev.COMPOSITIONS) if f not in ("NEUTRAL", "MULTI_COMPONENT")},
               "wrongly_rejected_before": int(conflicts_before[c][1].sum()), "conflicts_after": int(conflicts_after[c][0].sum() + conflicts_after[c][1].sum())}
        for title, mask in (("left", left), ("joined", joined)):
            row[title], row[f"{title}_chebi_members"] = int(mask.sum()), int((mask & truth).sum())
            for s in (3, 2, 1):
                row[f"{title}_chebi_members_{s}star"] = int((mask & truth & (bench.stars == s)).sum())
            for kind, group in KINDS.items():
                of_kind = mask & truth & np.isin(forms, group)
                row[f"{title}_chebi_members_{kind}"] = int(of_kind.sum())
                for s in (3, 2, 1):
                    stars[title, kind, s] += int((of_kind & (bench.stars == s)).sum())
            row[f"{title}_examples"] = show(mask & truth) or show(mask)
        row["chebi_members_outside_scope"] = int((truth & ~ev.scope_mask(bench, scopes[c])).sum())
        rows.append(row)
    ev.write_rows(output, rows)
    total = lambda k, which=rows: sum(int(r[k]) for r in which)
    refused = [r for r in rows if r["neutral_genus_try"] == "no"]
    print(f"{len(rows)} classes; before: {total('wrongly_accepted_before')} acceptances outside scope in {sum(r['wrongly_accepted_before'] > 0 for r in rows)} classes, "
          f"{total('wrongly_rejected_before')} rejections of covered forms; after: {total('conflicts_after')}")
    print("ChEBI members by star:", {" ".join(map(str, k)): n for k, n in sorted(stars.items()) if n})
    print(f"refused neutral-genus tries: {len(refused)} classes, {sum(r['wrongly_accepted_before'] > 0 for r in refused)} of them leaking {total('wrongly_accepted_before', refused)} of {total('accepted_before', refused)} accepted")
    print({k: total(k) for k in ("left", "left_chebi_members", "left_chebi_members_3star", "left_chebi_members_2star", "left_chebi_members_1star", "joined",
                                 "joined_chebi_members", "joined_chebi_members_3star", "joined_chebi_members_2star", "joined_chebi_members_1star", "chebi_members_outside_scope", *(f"{t}_chebi_members_{k}" for t in ("left", "joined") for k in KINDS))})


if __name__ == "__main__":
    typer.run(main)
