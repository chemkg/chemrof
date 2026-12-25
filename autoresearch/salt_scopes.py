"""Decide for each mirrored class whether salts, solvates and mixtures of its members count, and have it read blind.

    uv run python autoresearch/salt_evidence.py autoresearch/salt_evidence.tsv
    uv run python autoresearch/salt_scopes.py second-reading     # cached; can be re-run
    uv run python autoresearch/salt_scopes.py decide             # writes src/data/charge_scope/salts.tsv

Follows the `salts:` section of src/data/charge_scope/policy.yaml. The second reader is a fresh agent that sees the class
text and the same evidence, but not the thresholds or the decision.
"""

from __future__ import annotations

import csv
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import typer
import yaml

import labels as lab
from charge_scopes import POLICY, ancestors
from chemrof.charge_scope import SALTS, read_records, recorded_reading, validate_records, write_records
from evaluate import Benchmark
from prepare import HERE, ROOT
from salt_evidence import KINDS, STARS

app = typer.Typer(add_completion=False, no_args_is_help=True)
READINGS = lab.REVIEW / "salt_scope"
SLOTS = {k: f"{k}s" for k in KINDS}


def evidence() -> dict[str, dict]:
    with open(HERE / "salt_evidence.tsv") as fh:
        return {r["class_id"]: r for r in csv.DictReader(fh, delimiter="\t")}


def rate(row: dict, kind: str, stars: tuple[int, ...]) -> tuple[int, int]:
    """(listed, partners) for a kind of entity over the given star ratings."""
    return tuple(sum(int(row[f"{kind}_{what}_{s}star"]) for s in stars) for what in ("listed", "partners"))


def reading(row: dict, kind: str, stars: tuple[int, ...], policy: dict) -> tuple[str, str]:
    """(value, certainty) from two measures: the partners' rate, and the rate among fitting components over that of single molecules.

    An empty value is open. CLEAR needs the measures that have enough cases to agree.
    """
    listed, partners = rate(row, kind, stars)
    views = []
    if partners >= policy["enough_partners"]:
        views.append("INCLUDED" if listed >= policy["included_rate"] * partners else "EXCLUDED" if listed <= policy["excluded_rate"] * partners else "")
    total = lambda what: sum(int(row[f"{what}_{s}star"]) for s in stars)  # noqa: E731
    expected = total(f"{kind}_fit") * total("single_fit_listed") / max(1, total("single_fit"))
    if expected >= policy["enough_expected"]:
        found = total(f"{kind}_fit_listed")
        enough = found >= policy["enough_listed"]
        views.append("INCLUDED" if found >= policy["included_rate"] * expected and enough else "EXCLUDED" if found <= policy["excluded_rate"] * expected else "")
    if not views:
        return "", "PRESUMED"
    return (views[0], "CLEAR") if len(set(views)) == 1 and views[0] else ("", "UNCLEAR")


def decide_all(rows: dict[str, dict], parents: dict[str, list[str]], policy: dict, second: dict[str, dict]) -> dict[str, dict]:
    """The four decisions for every class, with their certainty."""
    chosen = tuple(policy["decide_by_stars"])
    others = tuple(s for s in STARS if s not in chosen)
    out: dict[str, dict] = {c: {"_why": {}} for c in rows}
    above = {c: ancestors(c, parents, set(rows)) for c in rows}
    order = sorted(rows, key=lambda c: len(above[c]))
    for kind, slot in SLOTS.items():
        sure = f"{slot}_certainty"
        fixed = {c: o[slot] for c, o in policy["overrides"].items() if slot in o}
        for c in order:
            out[c][slot], out[c][sure] = (fixed[c], "CLEAR") if c in fixed else reading(rows[c], kind, chosen, policy)
        for c in order:  # what a class clearly takes in, a parent whose evidence is mixed or thin takes in too
            if out[c][slot] == "INCLUDED" and c not in fixed:
                for p in above[c]:
                    if not out[p][slot]:
                        out[p] |= {slot: "INCLUDED"}
                        out[p]["_why"][slot] = f"follows {rows[c]['name']}, a subclass that clearly has them"
        for c in order:
            if out[c][slot]:
                continue
            if out[c][sure] == "UNCLEAR":
                tie = {"YES": "INCLUDED", "NO": "EXCLUDED"}.get(second[c][slot])
                out[c] |= {slot: tie or policy["default"]}
                out[c]["_why"][slot] = "mixed evidence, " + ("decided by the second reader" if tie else "left out by default")
            else:  # a parent that takes them in says nothing about its subclasses
                out[c] |= {slot: policy["default"]}
                out[c]["_why"][slot] = "too few cases, left out by default"
        for c in order:  # a class cannot take in what its parent leaves out
            blocked = next((p for p in above[c] if out[p][slot] == "EXCLUDED"), None)
            if out[c][slot] == "INCLUDED" and blocked and c not in fixed:
                out[c] |= {slot: "EXCLUDED", sure: "UNCLEAR"}
                out[c]["_why"][slot] = f"out because {rows[blocked]['name']}, a parent, leaves them out"
        for c in order:
            listed, partners = rate(rows[c], kind, others)
            split = partners >= policy["enough_partners"] and listed >= policy["conflict_rate"] * partners
            if split and out[c][slot] == "EXCLUDED" and c not in fixed:
                out[c][sure] = "UNCLEAR"
                out[c].setdefault("_conflict", []).append(slot)
            says = {"YES": "INCLUDED", "NO": "EXCLUDED"}.get(second[c][slot])
            if says and says != out[c][slot]:
                out[c][sure] = "UNCLEAR"
                out[c]["_why"][slot] = "; ".join(filter(None, [out[c]["_why"].get(slot), "the second reader disagrees"]))
    return out


def facts(row: dict) -> dict[str, str]:
    """The evidence columns of the record."""
    def by_star(kind: str) -> str:
        return "; ".join(f"{s}-star {row[f'{kind}_listed_{s}star']} of {row[f'{kind}_partners_{s}star']}" for s in STARS if int(row[f"{kind}_partners_{s}star"]))

    fits = [f"{k.replace('_', ' ')} {row[f'{k}_fit_listed_3star']} of {row[f'{k}_fit_3star']}" for k in KINDS if int(row[f"{k}_fit_3star"])]
    alone = f"single molecule {row['single_fit_listed_3star']} of {row['single_fit_3star']}"
    members = [f"{k.replace('_', ' ')} {'/'.join(row[f'{k}_members_{s}star'] for s in STARS)}" for k in KINDS if any(int(row[f"{k}_members_{s}star"]) for s in STARS)]
    return {"members_by_composition": "; ".join(members), **{f"{k}_partners": by_star(k) for k in KINDS},
            "component_fits": "; ".join([alone, *fits]) if fits else "", "sibling_salt_classes": row["sibling_salt_classes"], "text_salt_words": row["text_salt_words"]}


QUESTION = """You are a ChEBI curator working out what ChEBI means by some of its grouping classes. Many ChEBI entries consist of several components: salts, hydrates and other mixtures. For each class decide whether such an entity is INTENDED to be a member because one of its components is. Judge from the name, the text and the evidence. ChEBI's lists are incomplete and not uniform; compare rates, and say UNCLEAR where the evidence is thin or conflicts.

Kinds:
- salts: an ion with its counter-ion, or an acid with a base (sodium salts, hydrochlorides), hydrated or not.
- permanent_ion_salts: salts of organic ions that no proton transfer makes neutral (quaternary ammonium halides, pyridinium and xanthylium dyes).
- solvates: a compound with water or another solvent.
- mixtures: anything else of several components.

Background: ChEBI entries have 3 stars when its own curators have checked them, 2 stars when deposited by others and not fully checked, 1 star when preliminary. ChEBI also has a "has part" relation from an entity to its components.

Evidence for each class:
- scope: the charge forms the class covers (NEUTRAL, ANION, CATION, EITHER for any charge, ZWITTERION, SALT).
- <kind>_partners: "a of b" by star rating: b entities of this kind have a main component that is itself an entry and a member of the class, and a of them are members too.
- component_fits: 3-star entities with a component that meets the class's structure, and how many ChEBI lists; "single molecule" is the same for single molecules, for comparison.
- members_by_composition: members of each kind, as 3-star/2-star/1-star.
- sibling_salt_classes: ChEBI classes named for salts of this class.

For each class and kind answer YES (members), NO (not members) or UNCLEAR. "reason": at most 25 words.

Classes:
"""


@app.command(name="second-reading")
def second_reading(batch: int = 15, jobs: int = 9) -> None:
    """Have every class read by a fresh agent that does not see the decision."""
    rows, bench, scopes = evidence(), Benchmark(), read_records(ROOT / "src/data/charge_scope/chebi.tsv")
    READINGS.mkdir(parents=True, exist_ok=True)
    ids = sorted(rows)
    answer = {"enum": ["YES", "NO", "UNCLEAR"]}
    schema = lab.entries(n={"type": "integer"}, **{slot: answer for slot in SLOTS.values()}, reason={"type": "string"})

    def one(start: int) -> None:
        path, chunk = READINGS / f"{start}.json", ids[start:start + batch]
        if not path.exists():
            shown = [{"n": n, "class": rows[c]["name"], "scope": scopes[c]["scope"], "text": lab.plain(rows[c]["text"]) or "(none)",
                      "parents": [bench.labels["names"][p] for p in bench.labels["direct_parents"].get(c, [])],
                      **{k: v for k, v in facts(rows[c]).items() if v and k != "text_salt_words"}} for n, c in enumerate(chunk, 1)]
            reply = lab.call(QUESTION + "\n".join(json.dumps(x, ensure_ascii=False) for x in shown), schema, [(x["n"], "") for x in shown])
            path.write_text(json.dumps({**reply, "classes": chunk}))
        print(start, f"${json.loads(path.read_text())['cost_usd']:.2f}", flush=True)

    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(one, range(0, len(ids), batch)))


@app.command()
def decide(stars: str = typer.Option("", help="Star ratings to decide by instead of the policy's, such as '3,2,1'. Prints the difference and writes nothing.")) -> None:
    """Combine evidence, policy and the second reading into the salt record."""
    whole = yaml.safe_load(POLICY.read_text())
    policy, rows, bench = whole["salts"], evidence(), Benchmark()
    parents = bench.labels["direct_parents"]
    second = {c: recorded_reading(r) for c, r in read_records(ROOT / policy["scopes"]).items()}
    for path in READINGS.glob("*.json"):
        reply = json.loads(path.read_text())
        second |= dict(zip(reply["classes"], sorted(reply["verdicts"], key=lambda v: v["n"])))
    scopes = decide_all(rows, parents, policy, second)
    if stars:
        other = decide_all(rows, parents, {**policy, "decide_by_stars": [int(s) for s in stars.split(",")]}, second)
        for slot in SLOTS.values():
            print(slot, "changes to in:", [rows[c]["name"] for c in rows if other[c][slot] == "INCLUDED" != scopes[c][slot]],
                  "to out:", [rows[c]["name"] for c in rows if scopes[c][slot] == "INCLUDED" != other[c][slot]])
        return
    out = []
    for c, scope in scopes.items():
        row, over = rows[c], policy["overrides"].get(c, {})
        why = [over["reason"]] if over else []
        for kind, slot in SLOTS.items():
            listed, partners = rate(row, kind, tuple(policy["decide_by_stars"]))
            if partners or slot in scope["_why"]:
                note = f" ({scope['_why'][slot]})" if slot in scope["_why"] and partners else ""
                if partners:
                    why.append(f"{slot.replace('_', ' ')}: {listed} of {partners} curated ones listed{note}")
                elif int(row[f"{kind}_fit_3star"]) >= policy["enough_partners"]:
                    why.append(f"{slot.replace('_', ' ')}: {row[f'{kind}_fit_listed_3star']} of {row[f'{kind}_fit_3star']} curated ones with a fitting component listed")
        out.append({"class_id": c, "class_label": row["name"], **{k: v for k, v in scope.items() if not k.startswith("_")},
                    "curation_conflict": ", ".join(s.replace("_", " ") for s in scope.get("_conflict", [])),
                    "rationale": ("; ".join(why) or "No curated case, so left out by default") + ".",
                    **{k: v for k, v in facts(row).items() if v},
                    "second_reading": "; ".join(f"{s.replace('_', ' ')} {second[c][s]}" for s in SLOTS.values()),
                    "second_reading_reason": " ".join(second[c]["reason"].split()), "decided_by": "claude-opus-5-6", "decided_on": date.today().isoformat(),
                    "review_status": "AGENT_REVIEWED"})
    out = [{k: v for k, v in r.items() if v} for r in out]
    problems = validate_records(out, SALTS)
    assert not problems, problems[:5]
    write_records(ROOT / policy["scopes"], out, SALTS)
    print(len(out), "classes written")


if __name__ == "__main__":
    app()
