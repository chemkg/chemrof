"""Run tries of the autoresearch loop: show a class, probe an idea, try it, keep or revert.

The agent writes candidates in a manifest; this script applies one at a time to the
working tree, scores it, and keeps (commits) or reverts it by the fixed rule in
program.md. Every try is appended to results.tsv. Do not edit during a run.
"""

from __future__ import annotations

import csv
import hashlib
import random
import re
import subprocess
import textwrap
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import typer
import yaml

import evaluate as ev
import labels as lab
from chemrof.conventions import KEYS
from chemrof.grouping.evaluate import METACLASSES, GroupingRegistry, metaclass_of
from prepare import HERE, ROOT

app = typer.Typer(add_completion=False, no_args_is_help=True)
RESULTS = HERE / "results.tsv"
CONFIG = ev.load_config()
RUN = HERE / f"run-{CONFIG['run']}.yaml"
FIXED = ["autoresearch/config.yaml", "autoresearch/prepare.py", "autoresearch/evaluate.py", "autoresearch/loop.py",
         "autoresearch/targets.tsv", "src/chemrof/grouping/evaluate.py",
         "src/chemrof/grouping/properties.py", "src/chemrof/schema/chemrof.yaml", "config.yaml", "autoresearch/labels.py",
         "src/chemrof/conventions.py", "src/chemrof/reviewed_labels.py", "src/data/reviewed_labels/policy.yaml",
         "src/data/reviewed_labels/sampling_definitions.yaml", "src/chemrof/charge_scope.py", "src/data/charge_scope/chebi.tsv", "src/data/charge_scope/salts.tsv"]
COLUMNS = ["run", "timestamp", "class_id", "name", "tier_before", "tier_after", "scored_against", "f1_before", "f1_after",
           "kept", "note", "train_f1_before", "train_f1_after", "chebi_f1_before", "chebi_f1_after", "dependents", "dependents_f1_change", "newly_accepted", "reviewed_now"]
TRAILER = "Signed-off-by: @dragon-ai-agent\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
EPS = 1e-9


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def digest(paths: list[str]) -> dict[str, str]:
    return {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}


# -- definition files ----------------------------------------------------------------------

def slug(name: str) -> str:
    """
    >>> slug("4'-hydroxyflavanones"), slug("acyl-CoA(4-)")
    ('4_hydroxyflavanones', 'acyl_coa_4')
    """
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def files_by_id(directory: Path) -> dict[str, Path]:
    out = {}
    for path in sorted(directory.glob("*.yaml")):
        if path.name.split("-", 1)[0] in METACLASSES:
            out[yaml.safe_load(path.read_text())["id"]] = path
    return out


def dump(definition: dict) -> str:
    return yaml.safe_dump(definition, sort_keys=False, allow_unicode=True, width=100000)


class Workspace:
    """The benchmark plus the definition files of the working tree."""

    def __init__(self) -> None:
        self.bench = ev.Benchmark()
        self.definitions = self.bench.load()
        self.reviewed = ev.ReviewedLabels(self.bench)

    def scores(self, class_id: str, definitions: dict[str, dict], predicted: np.ndarray) -> dict[str, dict[str, float]]:
        """F1 on each side of the split, against each set of labels."""
        chebi = self.bench.score(class_id, predicted)
        return {"chebi": {side: chebi[side].f1 for side in ("train", "heldout")},
                "reviewed": {side: self.reviewed.score(class_id, definitions, predicted, (side,)).f1 for side in ("train", "heldout")}}

    def reviewed_errors(self, class_id: str, definitions: dict[str, dict], predicted: np.ndarray, n: int) -> list[str]:
        """Training-side reviewed labels a definition gets wrong, with the reviewer's reason."""
        accepted = self.reviewed.accepted(class_id, definitions, predicted)
        reasons = {(a["molecule"], KEYS[a["convention"]] + "=" + a["option"]): a["reason"] for a in self.reviewed.answers if a["class_id"] == class_id}
        out = []
        for r in self.reviewed.by_class.get(class_id, []):
            if r["split"] == "train" and r["resolved_verdict"] in ("IN", "OUT") and (r["resolved_verdict"] == "IN") != (r["molecule"] in accepted):
                why = "; ".join(reasons.get((r["molecule"], by), "") for by in r["resolved_by"].split("; ")) if "resolved_by" in r else r["reason"]
                out.append(f"{'missed' if r['resolved_verdict'] == 'IN' else 'WRONGLY ACCEPTED'} [{r['stratum']} x{r['stratum_size']}] {r['smiles'][:120]} | {why}")
        return sorted(out)[:n]

    # what the agent may see: training molecules only
    def train_rows(self, class_id: str, mask: np.ndarray, n: int, longest: int = 160) -> list[str]:
        rows = np.flatnonzero(mask & ~self.bench.heldout(class_id))
        picked = random.Random(class_id).sample(list(rows), min(n * 4, len(rows)))
        picked = sorted(picked, key=lambda i: len(self.bench.labels["keys"][i]) > longest)[:n]
        names = self.bench.labels["names"]
        return [f"{self.bench.ids[i]}  {names.get(self.bench.ids[i], '')[:70]}  {self.bench.labels['keys'][i][:longest]}"
                for i in picked]

    def example(self, i: int, expected: bool) -> dict:
        c = self.bench.ids[i]
        return {"example_entity": c, "name": self.bench.labels["names"].get(c, c),
                "smiles_string": self.bench.labels["keys"][i], "expected_member": expected}

    def new_examples(self, class_id: str, predicted: np.ndarray) -> list[dict]:
        """The two smallest agreeing members and non-members from the training side."""
        truth, train = self.bench.members(class_id), ~self.bench.heldout(class_id)
        keys = self.bench.labels["keys"]
        out = []
        relatives = np.zeros_like(truth)
        for parent in self.bench.labels["direct_parents"].get(class_id, []):
            relatives |= self.bench.members(parent)
        for mask, expected in ((truth & predicted, True), (~truth & ~predicted & relatives, False), (~truth & ~predicted, False)):
            if expected or sum(not e["expected_member"] for e in out) < 2:
                rows = sorted(np.flatnonzero(mask & train), key=lambda i: (len(keys[i]), i))
                out += [self.example(i, expected) for i in rows[:2]]
        return out

    def refresh_examples(self, class_id: str, definition: dict, definitions: dict[str, dict], predicted: np.ndarray) -> dict:
        """Re-flag the examples whose verdict changed; add training examples if either side has none."""
        registry = GroupingRegistry(definitions.values())
        examples = []
        for ex in definition.get("classification_examples", []):
            ex = dict(ex)
            agrees = registry.is_member(class_id, ex["smiles_string"]) == bool(ex["expected_member"])
            if agrees:
                ex.pop("known_definition_disagreement", None)
                ex.pop("upstream_finding", None)
            elif not ex.get("known_definition_disagreement"):
                ex["known_definition_disagreement"] = True
            examples.append(ex)
        agreeing = {ex["expected_member"] for ex in examples if not ex.get("known_definition_disagreement")}
        have = {ex["example_entity"] for ex in examples}
        if agreeing != {True, False}:
            examples += [ex for ex in self.new_examples(class_id, predicted)
                         if ex["expected_member"] not in agreeing and ex["example_entity"] not in have]
        return {**definition, "classification_examples": examples}


def helper_examples(ws: Workspace, helper: str, c: str, definitions: dict[str, dict]) -> dict:
    """A helper grouping with example molecules: the smallest it accepts, and the smallest it rejects among relatives of *c*."""
    predicted, train = ws.bench.predict(definitions, [helper])[helper], ~ws.bench.heldout(c)
    near = np.logical_or.reduce([ws.bench.members(p) for p in ws.bench.labels["direct_parents"][c]]) & ~ws.bench.members(c)
    keys = ws.bench.labels["keys"]
    examples = []
    for mask, expected in ((predicted & ws.bench.members(c), True), (near & ~predicted, False)):
        fallback = predicted if expected else ~predicted
        rows = np.flatnonzero(mask & train) if (mask & train).any() else np.flatnonzero(fallback & train)
        examples += [ws.example(i, expected) for i in sorted(rows, key=lambda i: (len(keys[i]), i))[:2]]
    return {**definitions[helper], "classification_examples": examples}


def candidate(ws: Workspace, entry: dict) -> dict[str, dict]:
    """The definitions a manifest entry would add or replace, by id."""
    out = {}
    for helper in entry.get("helpers", []):
        old = ws.definitions.get(helper["id"], {})
        out[helper["id"]] = {**{k: old[k] for k in ("name", "description") if k in old}, **helper,
                             **({"classification_examples": old["classification_examples"]} if "classification_examples" in old else {})}
    if "definition" in entry:
        c = entry["class"]
        old = ws.definitions.get(c, {})
        d = {"id": c, "name": old.get("name") or ws.bench.labels["names"][c]}
        d["description"] = entry["definition"].get("description") or old.get("description")
        d |= {k: v for k, v in entry["definition"].items() if k not in ("id", "name", "description")}
        if "classification_examples" in old:
            d["classification_examples"] = old["classification_examples"]
        out[c] = d
    for c, d in out.items():
        assert metaclass_of(d) in METACLASSES, f"{c}: unknown metaclass {d['type']}"
        assert d.get("description"), f"{c}: a definition needs a description"
    return out


def affected(changed: set[str], definitions: dict[str, dict], targets: list[str], library_changed: bool) -> list[str]:
    """Target classes whose verdict could differ after *changed* definitions, or the library, change."""
    out = []
    for c in targets:
        if c in definitions:
            used = ev.closure(c, definitions)
            if used & changed or (library_changed and any(ev.predicates_used(definitions[u]) for u in used)):
                out.append(c)
    return out


def write(ws: Workspace, new: dict[str, dict]) -> list[Path]:
    """Write definition files; return every path written or removed."""
    existing = files_by_id(ws.bench.definitions_dir)
    touched = []
    for c, d in new.items():
        old = existing.get(c)
        stem = old.name.split("-", 1)[1] if old else slug(d["name"]) + ".yaml"
        path = ws.bench.definitions_dir / f"{metaclass_of(d)}-{stem}"
        assert path == old or not path.exists(), f"{path} belongs to another class"
        if old and old != path:
            old.unlink()
            touched.append(old)
        # the loader takes the metaclass from the file name; the schema has no such slot on these classes
        path.write_text(dump({k: v for k, v in d.items() if k != "type" or ":" in v}))
        touched.append(path)
    return touched


def restore(paths: list[Path]) -> None:
    """Put the given paths back as committed; remove those that are not in git."""
    for path in paths:
        name = str(path.relative_to(ROOT))
        if git("ls-files", name).strip():
            git("restore", "--source=HEAD", "--staged", "--worktree", name)
        elif path.exists():
            path.unlink()


def run_state() -> dict:
    return yaml.safe_load(RUN.read_text())


def log(row: dict) -> None:
    new = not RESULTS.exists()
    with open(RESULTS, "a", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        if new:
            writer.writeheader()
        writer.writerow(row)


# -- commands ------------------------------------------------------------------------------

@app.command()
def start() -> None:
    """Start the clock and record the fixed files. Run once, after the baseline is committed."""
    assert not RUN.exists(), "a run is already recorded"
    config = ev.load_config()
    now = datetime.now().astimezone()
    RUN.write_text(yaml.safe_dump({
        "started": now.isoformat(timespec="seconds"),
        "deadline": (now + timedelta(hours=config["run_hours"])).isoformat(timespec="seconds"),
        "baseline_commit": git("rev-parse", "HEAD").strip(),
        "fixed_files": digest(FIXED),
    }, sort_keys=False))


@app.command()
def show(classes: list[str], n: int = typer.Option(8, "--n", help="Examples per list.")) -> None:
    """A class's ChEBI text, neighbours, definition and training-side errors."""
    ws = Workspace()
    labels = ws.bench.labels
    names = labels["names"]
    predicted = ws.bench.predict(ws.definitions, [c for c in classes if c in ws.definitions])
    for c in classes:
        d = ws.definitions.get(c)
        truth = ws.bench.members(c)
        print(f"\n=== {c} {names.get(c)}  ({int(truth.sum())} members)")
        print("ChEBI:", labels["texts"].get(c, "(no text definition)"))
        print("parents:", "; ".join(f"{p} {names.get(p)}{' [defined]' if p in ws.definitions else ''}"
                                    for p in labels["direct_parents"].get(c, [])))
        if d is None:
            print("no definition. Members:", *ws.train_rows(c, truth, n * 2), sep="\n  ")
            continue
        s, w = ws.bench.score(c, predicted[c])["train"], ws.reviewed.score(c, ws.definitions, predicted[c], ("train",))
        print(f"tier {ev.tier(d)}  train: reviewed P={w.precision:.3f} R={w.recall:.3f} F1={w.f1:.3f}  ChEBI P={s.precision:.3f} R={s.recall:.3f} F1={s.f1:.3f}")
        print(textwrap.indent(dump({k: v for k, v in d.items() if k != "classification_examples"}), "  "))
        print("reviewed errors:", *ws.reviewed_errors(c, ws.definitions, predicted[c], n), sep="\n  ")
    ws.bench.close()


@app.command()
def probe(manifest: Path, n: int = typer.Option(4, "--n", help="Errors to list.")) -> None:
    """Score manifest entries on the training half only. Changes and logs nothing."""
    ws = Workspace()
    for entry in yaml.safe_load(manifest.read_text()):
        c = entry["class"]
        if "predicates" in entry:
            ws.bench.use_library(Path(entry["predicates"]))
        definitions = {**ws.definitions, **candidate(ws, entry)}
        p = ws.bench.predict(definitions, [c])[c]
        now = ws.reviewed.score(c, definitions, p, ("train",))
        old = ws.scores(c, ws.definitions, ws.bench.predict(ws.definitions, [c])[c]) if c in ws.definitions else {"reviewed": {"train": 0}, "chebi": {"train": 0}}
        beyond = int(ws.reviewed.outside(c, p).sum())
        print(f"{'+' if now.f1 > old['reviewed']['train'] else '-'} {c} {ws.bench.labels['names'][c]}: train reviewed F1 {old['reviewed']['train']:.3f} -> {now.f1:.3f} "
              f"P={now.precision:.3f} R={now.recall:.3f}; ChEBI F1 {old['chebi']['train']:.3f} -> {ws.bench.score(c, p)['train'].f1:.3f}; newly accepted {beyond}")
        if n:
            print(*ws.reviewed_errors(c, definitions, p, n), sep="\n    ")
        ws.definitions = definitions  # later entries may refer to earlier ones
    ws.bench.close()


@app.command(name="try")
def try_(manifest: Path) -> None:
    """Try each manifest entry in turn: apply, score, keep (commit) or revert, log."""
    state = run_state()
    assert digest(FIXED) == state["fixed_files"], "a fixed file changed since the run started"
    ws = Workspace()
    watched = [ws.bench.config["definitions_dir"], ws.bench.config["predicate_library"]]
    targets = [t["class_id"] for t in ws.bench.targets]
    entries = yaml.safe_load(manifest.read_text())
    for entry in entries:
        assert set(entry) <= {"class", "note", "definition", "helpers", "predicates"}, f"unknown keys in {sorted(entry)}"
        assert entry["class"] in targets, f"{entry['class']} is not a target class"
    for entry in entries:
        if datetime.now().astimezone() > datetime.fromisoformat(state["deadline"]):
            print("the run's time is up")
            break
        assert not git("status", "--porcelain", *watched).strip(), "uncommitted changes to definitions or library"
        c, before = entry["class"], dict(ws.definitions)
        new = candidate(ws, entry)
        after = {**before, **new}
        library = ws.bench.library_path
        library_before = library.read_text()
        library_after = Path(entry["predicates"]).read_text() if "predicates" in entry else library_before
        changed = library_after != library_before
        # everything about the state before the try is computed before the library is touched
        reach = [x for x in targets if x in before]
        predicted_before = ws.bench.predict(before, reach)
        tier_before = ev.tier(before.get(c))

        touched = write(ws, new)
        if changed:
            library.write_text(library_after)
            touched.append(library)
            ws.bench.use_library(library)
        scope = affected(set(new), after, targets, changed)
        assert c in scope, f"{c}: the entry does not change this class"
        predicted = ws.bench.predict(after, scope)
        tier_after = ev.tier(after[c])
        added = sum(lab.top_up(ws.reviewed, predicted).values())
        # the predicate library in force differs between the two states only for tautomer-judged labels, which predicates rarely touch
        old_scores = {x: ws.scores(x, before, predicted_before[x]) for x in scope if x in before}
        scores = {x: ws.scores(x, after, predicted[x]) for x in scope}

        def f1(table: dict, x: str, side: str, source: str = CONFIG["score_against"]) -> float:
            return table[x][source][side] if x in table else 0.0

        gain = f1(scores, c, "heldout") - f1(old_scores, c, "heldout")
        others = [x for x in scope if x != c]
        knock_on = sum(f1(scores, x, "heldout") - f1(old_scores, x, "heldout") for x in others)
        scopes = {x: s for x, s in ws.reviewed.scopes.items() if x in scope}
        conflicts = sorted(x for x, (leaked, missed) in ev.scope_conflicts(ws.bench, after, scopes, list(scopes)).items() if leaked.any() or missed.any())
        lower = tier_before is not None and tier_after < tier_before
        kept = (gain > EPS or (abs(gain) <= EPS and lower)) and gain + knock_on > -EPS and not conflicts  # the recorded scopes are policy: no score can override it
        row = {
            "run": CONFIG["run"], "scored_against": CONFIG["score_against"], "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"), "class_id": c, "name": after[c]["name"],
            "tier_before": tier_before or "undefined", "tier_after": tier_after,
            "f1_before": f"{f1(old_scores, c, 'heldout'):.4f}", "f1_after": f"{f1(scores, c, 'heldout'):.4f}",
            "kept": "yes" if kept else "no", "note": " ".join([*entry["note"].split(), *([f"[refused: contradicts the recorded scope of {', '.join(conflicts)}]"] if conflicts else [])]),
            "train_f1_before": f"{f1(old_scores, c, 'train'):.4f}", "train_f1_after": f"{f1(scores, c, 'train'):.4f}",
            "chebi_f1_before": f"{f1(old_scores, c, 'heldout', 'chebi'):.4f}", "chebi_f1_after": f"{f1(scores, c, 'heldout', 'chebi'):.4f}",
            "newly_accepted": int(ws.reviewed.outside(c, predicted[c]).sum()), "reviewed_now": added,
            "dependents": len(others), "dependents_f1_change": f"{knock_on:+.4f}",
        }
        if kept:
            refreshed = {x: ws.refresh_examples(x, after[x], after, predicted[x]) for x in scope}
            rewrite = {x: d for x, d in refreshed.items() if d != after[x] or x in new}
            rewrite |= {h: helper_examples(ws, h, c, after) for h, d in new.items()
                        if h not in scope and metaclass_of(d) != "MolecularComponentGroupingClass" and "classification_examples" not in d}
            touched += write(ws, rewrite)
            ws.definitions = {**after, **rewrite}
            log(row)
            git("add", "--all", *sorted({str(p.relative_to(ROOT)) for p in touched}), str(RESULTS.relative_to(ROOT)), str(ws.reviewed.policy.labels))
            verb = "Define" if tier_before is None else "Improve"
            git("commit", "--quiet", "-m",
                f"{verb} grouping {row['name']} ({c}): held-out {CONFIG['score_against']} F1 {row['f1_before']} -> {row['f1_after']}\n\n"
                + textwrap.fill(row["note"], 90) + f"\n\n{TRAILER}")
        else:
            restore(touched)
            log(row)
            if changed:
                ws.bench.use_library(library)
        print(f"{'KEPT    ' if kept else 'reverted'} {c} {row['name']}: held-out F1 {row['f1_before']} -> {row['f1_after']}"
              f"  train {row['train_f1_before']} -> {row['train_f1_after']}  tier {row['tier_before']} -> {tier_after}"
              f"  dependents {len(others)} ({knock_on:+.4f})  ChEBI {row['chebi_f1_before']} -> {row['chebi_f1_after']}  reviewed now {added}", flush=True)
    ws.bench.close()


@app.command()
def status() -> None:
    """Time left, tries so far, and the lowest-scoring classes."""
    state = run_state()
    left = datetime.fromisoformat(state["deadline"]) - datetime.now().astimezone()
    ws = Workspace()
    rows = ev.reviewed_rows(ws.reviewed, ws.definitions)
    ws.bench.close()
    tries = [t for t in csv.DictReader(open(RESULTS), delimiter="\t") if t["run"] == str(CONFIG["run"])]
    print(f"time left {left}; tries {len(tries)}, kept {sum(t['kept'] == 'yes' for t in tries)}")
    print(yaml.safe_dump(ev.reviewed_summary(rows), sort_keys=False))
    count = Counter(t["class_id"] for t in tries)
    for r in sorted(rows, key=lambda r: r["reviewed_f1"]):
        print(f"{r['class_id']:13} {r['name'][:42]:42} {r['track'][:6]} labels={r['decided']:>3} reviewed P={r['reviewed_precision']:.2f} R={r['reviewed_recall']:.2f} "
              f"F1={r['reviewed_f1']:.3f} ChEBI F1={r['chebi_f1']:.3f} tries={count[r['class_id']]}")


if __name__ == "__main__":
    app()
