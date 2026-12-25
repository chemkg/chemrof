"""Build and maintain the reviewed label set.

    uv run python autoresearch/labels.py sample       # draw the sample
    uv run python autoresearch/labels.py review       # one fresh, tool-less reviewer process per class
    uv run python autoresearch/labels.py assemble     # write the label file named in the policy
    uv run python autoresearch/labels.py conventions  # answer each open question under every option of its setting
    uv run python autoresearch/labels.py redo CLASS   # review a class again, with the policy's guidance for it

Reviews follow the settled conventions of config.yaml. The first 9,368 labels were made before
those existed and list open questions instead (verdict CONVENTION).
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html import unescape
from pathlib import Path

import numpy as np
import typer
from rdkit import Chem, RDLogger
from rdkit.Chem import rdMolDescriptors

import evaluate as ev
from chemrof.charge_scope import COMPOSITIONS, entity_form, read_scopes
from chemrof.conventions import CONVENTIONS, DERIVED_OPTIONS, KEYS, ConventionSettings, canonical_tautomer
from chemrof.reviewed_labels import (LabelPolicy, derive, read_answers, read_labels, validate_answers, validate_labels, write_answers,
                                     write_labels)
from prepare import HERE, ROOT, cache_dir, load_config

RDLogger.DisableLog("rdApp.*")
app = typer.Typer(add_completion=False, no_args_is_help=True)
REVIEW = cache_dir(load_config()) / "review"
REVIEWER = "claude-opus-5-6-blind"
MODEL, EFFORT = "claude-opus-5-6", "medium"


def load_policy() -> LabelPolicy:
    return LabelPolicy.load(ROOT / "src/data/reviewed_labels/policy.yaml")


def plain(text: str) -> str:
    """
    >>> plain("Any C<small><sub>10</sub></small> terpene.")
    'Any C10 terpene.'
    """
    return unescape(re.sub(r"<[^>]+>", "", text))


def describe(smiles: str) -> dict:
    """Facts that are easy to misread from a SMILES. None of them names a functional group.

    >>> describe("c1ccc2ccccc2c1")
    {'smiles': 'c1ccc2ccccc2c1', 'formula': 'C10H8', 'charge': 0, 'ring_systems': ['6,6']}
    """
    mol = Chem.MolFromSmiles(smiles)
    systems: list[tuple[set[int], list[int]]] = []
    for ring in mol.GetRingInfo().AtomRings():
        atoms, sizes = set(ring), [len(ring)]
        for other in [s for s in systems if s[0] & atoms]:
            systems.remove(other)
            atoms |= other[0]
            sizes += other[1]
        systems.append((atoms, sizes))
    return {"smiles": smiles, "formula": rdMolDescriptors.CalcMolFormula(mol), "charge": Chem.GetFormalCharge(mol),
            "ring_systems": [",".join(map(str, sorted(s))) for _, s in systems]}


@app.command()
def sample() -> None:
    """Draw the stratified sample with the policy's seed, from the definitions in the working tree."""
    policy = load_policy()
    bench = ev.Benchmark()
    definitions, labels = bench.load(), bench.labels
    names, texts = labels["names"], labels["texts"]
    classes = [t["class_id"] for t in bench.targets if t["class_id"] in definitions]
    predicted = bench.predict(definitions, classes)
    REVIEW.mkdir(parents=True, exist_ok=True)
    key = {}
    for c in classes:
        rng = random.Random(f"{policy.sample.seed}|{c}")
        truth, accepted, held = bench.members(c), predicted[c], bench.heldout(c)
        others = np.ones(len(truth), dtype=bool)
        if c in bench.index:
            others[bench.index[c]] = False
        near = np.zeros_like(truth)
        for parent in labels["direct_parents"].get(c, []):
            near |= bench.members(parent)
        masks = {"AGREED_MEMBER": truth & accepted, "APPARENT_FALSE_POSITIVE": ~truth & accepted,
                 "APPARENT_FALSE_NEGATIVE": truth & ~accepted, "NEAR_NEGATIVE": ~truth & ~accepted & near}
        rows = []
        for stratum, mask in masks.items():
            sides = {s: list(np.flatnonzero(mask & others & side)) for s, side in (("train", ~held), ("heldout", held))}
            want = policy.sample.per_stratum[stratum]
            take = {"train": min(want // 2, len(sides["train"])), "heldout": min(want // 2, len(sides["heldout"]))}
            for side, other in (("train", "heldout"), ("heldout", "train")):  # fill up from the other side
                take[side] = min(len(sides[side]), want - take[other])
            for side, pool in sides.items():
                for i in rng.sample(pool, take[side]):
                    rows.append({"molecule": bench.ids[i], "molecule_label": names.get(bench.ids[i], bench.ids[i]),
                                 "smiles": labels["keys"][i], "source_label": "MEMBER" if truth[i] else "NOT_MEMBER",
                                 "stratum": stratum, "stratum_size": len(pool), "split": side})
        rng.shuffle(rows)
        text = texts.get(c)
        key[c] = {"class_label": names[c], "basis": "TEXT_DEFINITION" if text else "NAME_AND_PARENTS", "rows": rows}
    (REVIEW / "key.json").write_text(json.dumps(key))
    print(f"{len(classes)} classes, {sum(len(k['rows']) for k in key.values())} molecules")


def class_header(bench: ev.Benchmark, c: str, policy: LabelPolicy) -> str:
    """What a reviewer is told about a class: ChEBI's name and texts, and any guidance in the policy."""
    names, texts = bench.labels["names"], bench.labels["texts"]
    parents = [f"- {names[p]}: {plain(texts[p]) if p in texts else '(no definition)'}" for p in bench.labels["direct_parents"].get(c, [])]
    guidance = [f"Curator's note on scope: {policy.class_guidance[c]}"] if c in policy.class_guidance else []
    return "\n".join([f"Class: {names[c]}", f"Definition: {plain(texts[c]) if c in texts else '(none given; judge from the name and the parent classes)'}",
                      *guidance, "Parent classes:", *parents])


def prompt(header: str, molecules: list[dict], settings: ConventionSettings) -> str:
    rules = "\n".join(f"- {CONVENTIONS[k][1][o]}" for k, o in settings.options.items() if k not in ("tautomer", "origin_or_use"))
    return f"""You are a chemist checking class membership. Decide for each molecule whether it belongs to the chemical class below.

Judge only from the class's definition and the molecule's structure. The molecules come from a mixed sample: do not assume that any particular share belongs. Work each SMILES out carefully (find the groups, rings and connections that matter) before deciding. formula, charge and ring_systems (sizes of the rings in each fused, spiro or bridged system) were computed from the SMILES and can be trusted.

{header}

Settled conventions, which you must follow:
{rules}

Verdicts:
- IN: the definition and structure make it a member. A molecule may belong to many classes; having other groups does not exclude it unless the definition or a convention says so.
- OUT: they exclude it.
- CONVENTION: only if the answer rests on biosynthetic origin, source or use, which the structure does not show; convention is then ORIGIN_OR_USE.
- UNCLEAR: the definition or structure does not allow a verdict, for example because stereochemistry it depends on is not given.

Molecules:
{chr(10).join(json.dumps(m, ensure_ascii=False) for m in molecules)}

Answer with one entry per molecule. "reason": at most 20 words, naming the structural feature that decides it. "convention": ORIGIN_OR_USE or null. "confidence": HIGH or LOW."""


def entries(**properties: dict) -> dict:
    """JSON schema of a reply: a list of entries with these properties."""
    return {"type": "object", "additionalProperties": False, "required": ["verdicts"], "properties": {"verdicts": {
        "type": "array", "items": {"type": "object", "additionalProperties": False, "required": list(properties), "properties": properties}}}}


VERDICTS = entries(n={"type": "integer"}, verdict={"enum": ["IN", "OUT", "CONVENTION", "UNCLEAR"]}, convention={"enum": ["ORIGIN_OR_USE", None]},
                   reason={"type": "string"}, confidence={"enum": ["HIGH", "LOW"]})


def call(text: str, schema: dict, expected: list) -> dict:
    """Ask a fresh reviewer process that has no tools and starts in an empty directory.

    *expected* lists the keys (every property but the judgement) the reply must cover exactly once.
    """
    with tempfile.TemporaryDirectory() as empty:
        run = subprocess.run(
            ["claude", "--print", "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
             "--model", MODEL, "--effort", EFFORT, "--output-format", "json", "--json-schema", json.dumps(schema),
             "--system-prompt", "You are a careful organic chemist. Answer only in the requested format."],
            input=text, cwd=empty, capture_output=True, text=True, timeout=1500, check=True)
    reply = json.loads(run.stdout)
    got = reply["structured_output"]["verdicts"]
    assert sorted((v["n"], v.get("option", "")) for v in got) == sorted(expected), f"incomplete reply: {len(got)} of {len(expected)}"
    return {"verdicts": got, "cost_usd": reply["total_cost_usd"], "date": date.today().isoformat()}


def judge(bench: ev.Benchmark, c: str, smiles: list[str], policy: LabelPolicy, settings: ConventionSettings) -> dict:
    """Blind verdicts, under the settled conventions, on structures for one class."""
    molecules = [{"n": n, **describe(x)} for n, x in enumerate(smiles, 1)]
    return call(prompt(class_header(bench, c, policy), molecules, settings), VERDICTS, [(m["n"], "") for m in molecules])


def verdict_fields(v: dict, reply: dict) -> dict:
    """Label columns taken from a reviewer's entry."""
    fields = {"verdict": v["verdict"], "reason": " ".join(v["reason"].split()), "confidence": v["confidence"], "reviewer": REVIEWER,
              "reviewed_on": reply["date"], "review_status": "AGENT_REVIEWED"}
    return {**fields, "convention": v["convention"]} if v["verdict"] == "CONVENTION" else fields


def save(rows: list[dict], policy: LabelPolicy) -> None:
    """Derive the resolved verdicts, validate and write the labels."""
    rows = derive(rows, read_answers(ROOT / policy.answers), ConventionSettings.load(ROOT / "config.yaml"), read_scopes(ROOT / policy.charge_scopes, ROOT / policy.salt_scopes))
    problems = validate_labels(rows, policy)
    assert not problems, problems[:5]
    write_labels(ROOT / policy.labels, rows)


def new_label(bench: ev.Benchmark, c: str, i: int, stratum: str, size: int) -> dict:
    """The columns of a label that do not come from the reviewer."""
    m, names = bench.ids[i], bench.labels["names"]
    row = {"class_id": c, "class_label": names[c], "molecule": m, "molecule_label": names.get(m, m), "smiles": bench.labels["keys"][i],
           "source_label": "MEMBER" if bench.members(c)[i] else "NOT_MEMBER", "stratum": stratum, "stratum_size": size,
           "split": "heldout" if bench.heldout(c)[i] else "train", "basis": "TEXT_DEFINITION" if c in bench.labels["texts"] else "NAME_AND_PARENTS"}
    return {**row, "stars": int(bench.stars[i])} if bench.stars[i] else row


def top_up(reviewed: ev.ReviewedLabels, predicted: dict[str, np.ndarray], jobs: int = 8) -> dict[str, int]:
    """For each class, review a sample of the molecules its definition accepts outside the sampled strata. Returns how many were added."""
    bench, policy = reviewed.bench, reviewed.policy
    chosen: dict[str, list[int]] = {}
    sizes = {}
    for c, vector in predicted.items():
        if c not in reviewed.by_class:
            continue
        beyond, held = reviewed.outside(c, vector), bench.heldout(c)
        sizes[c] = int(beyond.sum())
        labelled = {bench.index[r["molecule"]] for r in reviewed.by_class[c]}
        for side in (beyond & ~held, beyond & held):
            pool = list(np.flatnonzero(side))
            fresh = [i for i in pool if i not in labelled]
            want = min(policy.top_up_per_split, len(pool)) - (len(pool) - len(fresh))
            if want > 0:
                chosen.setdefault(c, []).extend(random.Random(f"{policy.sample.seed}|{c}|{len(pool)}").sample(fresh, want))
    if not chosen:
        return {}
    bench.stars  # read once, before the threads
    with ThreadPoolExecutor(jobs) as threads:
        replies = threads.map(lambda c: judge(bench, c, [bench.labels["keys"][i] for i in chosen[c]], policy, reviewed.settings), chosen)
    new = []
    for c, reply in zip(chosen, replies):
        by_n = {v["n"]: v for v in reply["verdicts"]}
        new += [{**new_label(bench, c, i, "NEWLY_ACCEPTED", sizes[c]), **verdict_fields(by_n[n], reply)} for n, i in enumerate(chosen[c], 1)]
    save(reviewed.rows + new, policy)
    reviewed.reload()
    return {c: len(rows) for c, rows in chosen.items()}


#: Groups of charge forms every class should have labels for.
PROBE_GROUPS = {"NEUTRAL": ("NEUTRAL",), "PROTON_ION": ("ANION", "CATION"), "PERMANENT_ION": ("PERMANENT_ION",), "ZWITTERION": ("ZWITTERION",)}
SALT_GROUPS = {"SALT": ("SALT",), "PERMANENT_ION_SALT": ("PERMANENT_ION_SALT",), "SOLVATE": ("SOLVATE",), "MIXTURE": ("MIXTURE", "DETACHED_PROTON")}


@app.command(name="charge-probes")
def charge_probes(salts: bool = typer.Option(False, "--salts", help="Label salts, solvates and mixtures instead of charge forms."), jobs: int = 9) -> None:
    """Label molecules of every charge form a class has no label for, reviewed blind.

    Drawn from the molecules that meet the structural definition whatever their charge and from ChEBI's members; failing
    those, from the differently charged relatives of members. A class where ChEBI has none of either gets none.
    Salts, solvates and mixtures are drawn from those with a component that is a member by the definition, and from ChEBI's members.
    """
    policy, settings, bench = load_policy(), ConventionSettings.load(ROOT / "config.yaml"), ev.Benchmark()
    reviewed, definitions = ev.ReviewedLabels(bench), bench.load()
    bench.charged, bench.stars  # computed once, before the threads
    form = bench.charge_forms
    queries = ev.component_queries(sorted(reviewed.by_class))
    if salts:
        fits = {c.removeprefix("tmp:"): v for c, v in bench.predict({**definitions, **queries}, list(queries)).items()}
    else:
        fits = bench.predict(ev.without_charge(definitions), sorted(reviewed.by_class))
    groups, per_split = (SALT_GROUPS, policy.salt_probes_per_split) if salts else (PROBE_GROUPS, policy.charge_probes_per_split)
    bench.close()
    chosen: dict[str, list[int]] = {}
    for c, labels in reviewed.by_class.items():
        truth, labelled = bench.members(c), {bench.index[r["molecule"]] for r in labels}
        have = {form[i] for i in labelled}
        relatives = np.isin(bench.group, np.unique(bench.group[truth])) & ~truth
        own = np.arange(len(form)) == bench.index.get(c, -1)
        for name, group in groups.items():
            if have & set(group):
                continue
            of_form = np.isin(form, group) & ~own
            pool = (fits[c] | truth) & of_form
            pool = pool if salts or pool.any() else relatives & of_form
            for side in (~bench.heldout(c), bench.heldout(c)):
                rows = [int(i) for i in np.flatnonzero(pool & side)]
                rng = random.Random(f"{policy.sample.seed}|probe|{c}|{name}")
                chosen.setdefault(c, []).extend(rng.sample(rows, min(per_split, len(rows))))
    chosen = {c: v for c, v in chosen.items() if v}
    print(sum(map(len, chosen.values())), "molecules for", len(chosen), "classes", flush=True)
    out = REVIEW / ("salt_probes" if salts else "charge_probes")
    out.mkdir(parents=True, exist_ok=True)

    def one(c: str) -> dict:
        path = out / f"{c.replace(':', '_')}.json"
        if not path.exists():
            path.write_text(json.dumps({**judge(bench, c, [bench.labels["keys"][i] for i in chosen[c]], policy, settings), "rows": chosen[c]}))
        reply = json.loads(path.read_text())
        assert reply["rows"] == chosen[c], f"{c}: the cached review is of other molecules"
        return reply

    new = []
    with ThreadPoolExecutor(jobs) as pool_:
        for c, reply in zip(chosen, pool_.map(one, chosen)):
            strata = reviewed.sampled_strata(c)
            by_n = {v["n"]: v for v in reply["verdicts"]}
            for n, i in enumerate(chosen[c], 1):
                side = bench.heldout(c) == bench.heldout(c)[i]
                stratum = next((s for s, mask in strata.items() if mask[i]), "CHARGE_PROBE")
                size = int((strata[stratum] & side).sum()) if stratum in strata else 0
                new.append({**new_label(bench, c, i, stratum, size), **verdict_fields(by_n[n], reply)})
            print(c, len(chosen[c]), f"${reply['cost_usd']:.2f}", flush=True)
    save(reviewed.rows + new, policy)
    print(len(new), "labels added")


@app.command()
def review(jobs: int = 8, repeat: bool = typer.Option(False, help="Second, independent review of the policy's random subset of classes.")) -> None:
    """Have every sampled class reviewed blind. Classes already reviewed are skipped, so this can be re-run."""
    policy, settings, bench = load_policy(), ConventionSettings.load(ROOT / "config.yaml"), ev.Benchmark()
    key = json.loads((REVIEW / "key.json").read_text())
    classes = random.Random(policy.sample.seed).sample(sorted(key), policy.sample.repeat_classes) if repeat else sorted(key)
    out = REVIEW / ("repeat" if repeat else "verdicts")
    out.mkdir(exist_ok=True)

    def one(c: str) -> str:
        path = out / f"{c.replace(':', '_')}.json"
        if not path.exists():
            path.write_text(json.dumps(judge(bench, c, [r["smiles"] for r in key[c]["rows"]], policy, settings)))
        return c

    with ThreadPoolExecutor(jobs) as pool:
        for c in pool.map(one, classes):
            print(c, flush=True)


@app.command()
def redo(c: str) -> None:
    """Review every label of a class again, with the policy's guidance, and replace the verdicts."""
    policy, settings, bench = load_policy(), ConventionSettings.load(ROOT / "config.yaml"), ev.Benchmark()
    rows = read_labels(ROOT / policy.labels)
    mine = [r for r in rows if r["class_id"] == c]
    random.Random(policy.sample.seed).shuffle(mine)
    reply = judge(bench, c, [r["smiles"] for r in mine], policy, settings)
    by_n = {v["n"]: v for v in reply["verdicts"]}
    for n, r in enumerate(mine, 1):
        r.pop("convention", None)
        r.update(verdict_fields(by_n[n], reply))
    write_answers(ROOT / policy.answers, [a for a in read_answers(ROOT / policy.answers) if a["class_id"] != c])
    save(rows, policy)
    print(c, {v: sum(r["verdict"] == v for r in mine) for v in ("IN", "OUT", "CONVENTION", "UNCLEAR")})


def asked_options(question: str) -> dict[str, str]:
    """The options of a convention that a reviewer is asked about, with their rules."""
    setting = KEYS[question]
    return {o: rule for o, rule in CONVENTIONS[setting][1].items() if rule and (setting, o) not in DERIVED_OPTIONS}


def questions(row: dict, scope: dict) -> list[str]:
    """The conventions that bear on a label: the one its reviewer named, and those its structure raises.

    Salts and mixtures raise SALT_OR_MIXTURE. An ion or zwitterion raises CHARGE_STATE in a class for neutral compounds.
    """
    found = {row["convention"]} if "convention" in row else set()
    form = entity_form(Chem.MolFromSmiles(row["smiles"]))
    if form in COMPOSITIONS:
        found.add("SALT_OR_MIXTURE")
    elif form != "NEUTRAL" and scope["scope"] == "NEUTRAL":
        found.add("CHARGE_STATE")
    return sorted(found)


@app.command()
def conventions(jobs: int = 10) -> None:
    """Have each unanswered open question answered blind under every option of its setting, and derive the verdicts."""
    policy, settings, bench = load_policy(), ConventionSettings.load(ROOT / "config.yaml"), ev.Benchmark()
    charged = np.array([bool(Chem.GetFormalCharge(Chem.MolFromSmiles(k))) for k in bench.labels["keys"]])
    scopes, answers = read_scopes(ROOT / policy.charge_scopes, ROOT / policy.salt_scopes), read_answers(ROOT / policy.answers)
    known = {(a["class_id"], a["molecule"], a["convention"]) for a in answers}
    by_class: dict[str, list[tuple[dict, str]]] = {}
    for row in read_labels(ROOT / policy.labels):
        for q in questions(row, scopes[row["class_id"]]):
            if (row["class_id"], row["molecule"], q) not in known:
                by_class.setdefault(row["class_id"], []).append((row, q))
    print(sum(map(len, by_class.values())), "open questions in", len(by_class), "classes")
    out = REVIEW / "conventions"
    out.mkdir(parents=True, exist_ok=True)

    def cached(c: str) -> Path:
        asked = hashlib.sha256(json.dumps([(r["molecule"], q) for r, q in by_class[c]]).encode()).hexdigest()[:10]
        return out / f"{c.replace(':', '_')}-{asked}.json"

    def one(c: str) -> None:
        path = cached(c)
        if path.exists():
            return
        items, wanted, asked = [], [], sorted({q for _, q in by_class[c]})
        for n, (row, q) in enumerate(by_class[c], 1):
            extra = {"canonical_tautomer": canonical_tautomer(row["smiles"], settings.tautomer_canonicaliser)} if q == "TAUTOMER_OR_DRAWING" else {}
            items.append({"n": n, "question": q, **describe(row["smiles"]), **extra})
            wanted += [(n, option) for option, rule in asked_options(q).items()]
        rules = "\n".join(f"{q}\n" + "\n".join(f"  - option {o}: {r}" for o, r in asked_options(q).items()) for q in asked)
        share = float(charged[bench.members(c)].mean())
        text = f"""You are a chemist checking class membership. For each item, an open question decides whether the molecule belongs to the class. Say what the answer would be under each option for settling that question.

{class_header(bench, c, policy)}
Share of the source's own members of this class that carry a net charge: {share:.0%}

Questions and their options:
{rules}

For every item give one entry per option of its question: IN, OUT, or UNCLEAR if the option does not settle it (for example, stereochemistry the class depends on is not given). Judge the whole molecule against the class: under an option it is IN only if nothing else excludes it. Apply only the option for the item's own question; for anything else use ordinary chemical judgement. Work each SMILES out carefully. formula, charge and ring_systems were computed and can be trusted.

Items:
{chr(10).join(json.dumps(m, ensure_ascii=False) for m in items)}

"reason": at most 20 words, naming the structural feature that decides it."""
        schema = entries(n={"type": "integer"}, option={"enum": sorted({o for _, o in wanted})}, verdict={"enum": ["IN", "OUT", "UNCLEAR"]}, reason={"type": "string"})
        reply = call(text, schema, wanted)
        path.write_text(json.dumps({**reply, "items": [{"molecule": r["molecule"], "convention": q, "smiles": r["smiles"],
                                                        "canonical": m.get("canonical_tautomer")} for (r, q), m in zip(by_class[c], items)]}))
        print(c, len(items), f"${reply['cost_usd']:.2f}", flush=True)

    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(one, sorted(by_class)))
    for c in sorted(by_class):
        reply = json.loads(cached(c).read_text())
        for v in reply["verdicts"]:
            item = reply["items"][v["n"] - 1]
            answers.append({"class_id": c, "molecule": item["molecule"], "convention": item["convention"], "option": v["option"], "answer": v["verdict"],
                            "judged_smiles": item["canonical"] if v["option"] == "canonical" else item["smiles"],
                            "reason": " ".join(v["reason"].split()), "reviewer": REVIEWER, "reviewed_on": reply["date"]})
    problems = validate_answers(answers, policy)
    assert not problems, problems[:5]
    write_answers(ROOT / policy.answers, answers)
    save([{**r, "stars": int(bench.stars[bench.index[r["molecule"]]])} for r in read_labels(ROOT / policy.labels)], policy)
    print(len(answers), "answers")


@app.command()
def assemble() -> None:
    """Join verdicts to the sample, pick the spot-check subset, validate and write the label file."""
    policy = load_policy()
    key = json.loads((REVIEW / "key.json").read_text())
    rows = []
    for c, k in key.items():
        reply = json.loads((REVIEW / "verdicts" / f"{c.replace(':', '_')}.json").read_text())
        by_n = {v["n"]: v for v in reply["verdicts"]}
        for n, r in enumerate(k["rows"], 1):
            v = by_n[n]
            rows.append({"class_id": c, "class_label": k["class_label"], **r, "basis": k["basis"], **verdict_fields(v, reply)})
    for row in random.Random(policy.sample.seed).sample(sorted(rows, key=lambda r: (r["class_id"], r["molecule"])), policy.sample.spot_check):
        row["spot_check"] = True
    save(rows, policy)
    print(f"{len(rows)} labels")


if __name__ == "__main__":
    app()
