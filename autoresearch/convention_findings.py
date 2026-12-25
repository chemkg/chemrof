"""Record the findings the conventions ask for, from the reviewed labels.

- ``derivative: keep_group_or_skeleton``: a ChEBI member that has lost the group or skeleton its class
  is named for is one WRONG_IS_A finding.
- ``text_vs_name: text``: a class whose name and text definition disagree about some molecules is one
  finding on the text definition, listing those molecules.

All are SUSPECTED: an agent judged them and no person has checked. Findings already in the file are kept.

    uv run python autoresearch/convention_findings.py && make findings
"""

from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date

import typer

import evaluate as ev
from prepare import ROOT

FINDINGS = ROOT / "src/data/findings/chebi.tsv"


def route(bench: ev.Benchmark, record: str, target: str) -> list[str]:
    """The shortest is_a path from *record* to *target* in ChEBI."""
    parents, paths, seen = bench.labels["direct_parents"], [[record]], {record}
    while paths:
        path = paths.pop(0)
        if path[-1] == target:
            return path
        for p in parents.get(path[-1], []):
            if p not in seen:
                seen.add(p)
                paths.append(path + [p])
    raise ValueError(f"{record} is not below {target}")


def main(verified: str = typer.Option(date.today().isoformat(), help="Date recorded on new findings.")) -> None:
    """Append derivative and text-versus-name findings to the ChEBI findings file."""
    bench = ev.Benchmark()
    reviewed, names, texts = ev.ReviewedLabels(bench), bench.labels["names"], bench.labels["texts"]
    reasons = {(a["class_id"], a["molecule"], a["convention"], a["option"]): a["reason"] for a in reviewed.answers}
    common = {"resource": "chebi", "requested_change": "CHECK", "confidence": "SUSPECTED", "verified": verified, "report_status": "NOT_REPORTED",
              "detected_by": "blind review of the autoresearch labels, by an agent from class text and structure", "topic": "review-conventions"}
    new, mismatches = [], defaultdict(list)
    for r in reviewed.rows:
        c, m = r["class_id"], r["molecule"]
        if r.get("convention") == "TEXT_VS_NAME" and c in texts:
            mismatches[c].append(r)
        if r["source_label"] == "MEMBER" and r["resolved_verdict"] == "OUT" and "derivative=" in r.get("resolved_by", ""):
            path = route(bench, m, c)
            via = "directly is_a" if len(path) == 2 else f"directly is_a {names[path[1]]} ({path[1]}) and so is_a"
            option = reviewed.settings.selected("DERIVATIVE_SCOPE")
            why = reasons[c, m, "DERIVATIVE_SCOPE", option].rstrip(".")
            new.append({**common, "record": m, "record_label": names[m], "slot": "rdfs:subClassOf", "defect_type": "WRONG_IS_A", "asserted_value": path[1], "cause": "UNKNOWN",
                        "explanation": f"{names[m]} ({m}, {r['smiles']}) is {via} {names[c]} ({c}), but does not keep the group or skeleton the class is named for: {why}. "
                                       "Convention: a derivative stays in a class only if it keeps the named group or skeleton. ChEBI release 255."})
    for c, rows in mismatches.items():
        given = defaultdict(list)
        for r in rows:
            given[r["resolved_verdict"]].append(r["molecule"])
        verdicts = "; ".join(f"by the text {'members' if v == 'IN' else 'not members'}: {', '.join(ms)}" for v, ms in sorted(given.items()) if v in ("IN", "OUT"))
        new.append({**common, "record": c, "record_label": names[c], "slot": "IAO:0000115", "defect_type": "OTHER", "asserted_value": texts[c], "cause": "DEFINITION_CONFLICT",
                    "affected_records": "|".join(r["molecule"] for r in rows),
                    "explanation": f"The name and the text definition of {names[c]} ({c}) disagree about {len(rows)} reviewed molecules ({verdicts}). "
                                   f"Example: {rows[0]['reason'].rstrip('.')}. The definitions here follow the text. ChEBI release 255."})
    with open(FINDINGS) as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        columns, old = list(reader.fieldnames), list(reader)
    known = {(f["record"], f["defect_type"], f["asserted_value"]) for f in old}
    added = []
    for f in new:
        key = (f["record"], f["defect_type"], f["asserted_value"])
        if key not in known:
            known.add(key)
            added.append(f)
    with open(FINDINGS, "w", newline="") as fh:
        writer = csv.DictWriter(fh, columns, delimiter="\t", lineterminator="\n", restval="")
        writer.writeheader()
        writer.writerows(old + added)
    print(f"{len(added)} findings added, {len(new) - len(added)} already recorded")


if __name__ == "__main__":
    typer.run(main)
