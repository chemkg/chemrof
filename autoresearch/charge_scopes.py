"""Decide each mirrored class's charge scope from the evidence, and have a second reader decide blind.

    uv run python autoresearch/charge_evidence.py autoresearch/charge_evidence.tsv
    uv run python autoresearch/charge_scopes.py second-reading     # cached; can be re-run
    uv run python autoresearch/charge_scopes.py decide             # writes src/data/charge_scope/chebi.tsv

The decision follows the thresholds and overrides in src/data/charge_scope/policy.yaml. The second reader
is a fresh agent that sees the class text and the same evidence, but not the thresholds or the decision.
"""

from __future__ import annotations

import csv
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import typer
import yaml

import labels as lab
from chemrof.charge_scope import CHARGE_FORMS, COMPOSITIONS, read_records, recorded_reading, validate_records, write_records
from evaluate import Benchmark
from prepare import HERE, ROOT

app = typer.Typer(add_completion=False, no_args_is_help=True)
POLICY = ROOT / "src/data/charge_scope/policy.yaml"
READINGS = lab.REVIEW / "charge_scope"
READER = "claude-opus-5-6-blind"


def evidence() -> dict[str, dict]:
    with open(HERE / "charge_evidence.tsv") as fh:
        return {r["class_id"]: r for r in csv.DictReader(fh, delimiter="\t")}


def number(row: dict, key: str) -> int:
    return int(row[key] or 0)


def ratio(row: dict, form: str) -> tuple[int, float]:
    """How many molecules of a charge form ChEBI lists, and how many it would list at the rate of neutral ones."""
    fits = number(row, "fit_neutral")
    rate = number(row, "fit_neutral_members") / fits if fits else 0.0
    return number(row, f"fit_{form}_members"), rate * number(row, f"fit_{form}")


def ancestors(c: str, parents: dict[str, list[str]], among: set[str]) -> list[str]:
    """Mirrored classes above *c*, nearest first."""
    out, level, seen = [], [c], {c}
    while level:
        level = [p for x in level for p in parents.get(x, []) if p not in seen and not seen.add(p)]
        out += [p for p in level if p in among]
    return out


def partner_reading(row: dict, form: str, t: dict) -> tuple[str, str]:
    """(value, certainty) for ions or zwitterions reached by proton transfer from neutral members."""
    listed, partners = number(row, f"of_which_members_neutral_{form}"), number(row, f"neutral_member_{form}_partners")
    rate = listed / partners if partners else 0.0
    if partners >= t["enough_partners"] and rate >= t["either_partner_rate"]:
        return "INCLUDED", "CLEAR"
    observed = expected = 0.0
    for f in (("anion", "cation") if form == "ion" else ("zwitterion",)):
        o, e = ratio(row, f)
        observed, expected = observed + o, expected + e
    conflicting = observed >= t["enough_listed"] and observed >= t["included_ratio"] * expected
    if (partners >= t["enough_partners"] and rate >= t["mixed_partner_rate"]) or (conflicting and rate <= t["clear_partner_rate"]):
        return "", "UNCLEAR"
    return "EXCLUDED", "CLEAR" if partners >= t["enough_partners"] else "PRESUMED"


def permanent_reading(row: dict, t: dict) -> tuple[str, str]:
    observed, expected = ratio(row, "permanent_ion")
    if observed >= t["enough_listed"] and observed >= t["included_ratio"] * expected:
        return "INCLUDED", "CLEAR"
    if expected >= t["enough_expected"]:
        return ("EXCLUDED", "CLEAR") if observed <= t["excluded_ratio"] * expected else ("", "UNCLEAR")
    return "", "PRESUMED"


def decide_all(rows: dict[str, dict], parents: dict[str, list[str]], policy: dict, second: dict[str, dict]) -> dict[str, dict]:
    """The scope of every class. The second reading only breaks ties here."""
    t, out = policy["thresholds"], {}
    for c, row in rows.items():
        name, over = row["name"].lower(), policy["overrides"].get(c, {})
        kind = next((k for k, words in (("ZWITTERION", ("zwitterion",)), ("ANION", ("anion", "(1-)", "(1−)", "(2-)", "(4-)", "enoate", "uronate", "trianion", "dianion")),
                                        ("CATION", ("cation", "ammonium ion", "(1+)"))) if any(w in name for w in words)), "NEUTRAL")
        ions, sure = partner_reading(row, "ion", t)
        scope = {"scope": kind, "scope_certainty": "CLEAR"}
        if kind == "NEUTRAL":
            scope["scope_certainty"] = sure
            if ions == "INCLUDED":
                scope["scope"] = "EITHER"
        scope |= {"scope": over["scope"], "scope_certainty": "CLEAR"} if "scope" in over else {}
        if "certainty" in over:
            scope["scope_certainty"] = over["certainty"]
        if scope["scope"] == "NEUTRAL":
            scope["zwitterions"], scope["zwitterions_certainty"] = partner_reading(row, "zwitterion", t)
            scope["permanent_ions"], scope["permanent_ions_certainty"] = permanent_reading(row, t)
            if "permanent_ions" in over:
                scope |= {"permanent_ions": over["permanent_ions"], "permanent_ions_certainty": "CLEAR"}
        else:
            whole = "INCLUDED" if scope["scope"] == "EITHER" else "EXCLUDED"
            scope |= {"permanent_ions": {"ANION": "INCLUDED", "CATION": "INCLUDED"}.get(scope["scope"], whole),
                      "zwitterions": "INCLUDED" if scope["scope"] == "ZWITTERION" else whole}
        out[c] = scope
    settle(out, parents, policy, second)
    return out


def settle(scopes: dict[str, dict], parents: dict[str, list[str]], policy: dict, second: dict[str, dict]) -> None:
    """Fill in open values, and make subclasses agree with their parents: a class cannot cover what its parent does not."""
    above = {c: [p for p in ancestors(c, parents, set(scopes)) if scopes[p]["scope"] in ("NEUTRAL", "EITHER")] for c in scopes}
    neutral = [c for c in scopes if scopes[c]["scope"] == "NEUTRAL"]
    neutral.sort(key=lambda c: len(above[c]))
    for slot in ("permanent_ions", "zwitterions"):
        sure = f"{slot}_certainty"
        for c in neutral:  # an unclear parent follows a subclass that clearly has them
            if scopes[c][sure] == "CLEAR" and scopes[c][slot] == "INCLUDED":
                blocked = [p for p in above[c] if scopes[p]["scope"] == "NEUTRAL" and scopes[p][sure] == "CLEAR" and scopes[p][slot] == "EXCLUDED"]
                if blocked:
                    scopes[c] |= {slot: "", sure: "UNCLEAR", "_blocked": f"{blocked[0]}, a parent class, clearly leaves them out"}
                    continue
                for p in above[c]:
                    if scopes[p]["scope"] == "NEUTRAL" and scopes[p][sure] == "UNCLEAR":
                        scopes[p][slot] = "INCLUDED"
        for c in neutral:
            if scopes[c][slot]:
                continue
            nearest = next((p for p in above[c] if scopes[p]["scope"] == "NEUTRAL" and scopes[p][slot]), None)
            if scopes[c][sure] == "UNCLEAR":
                tie = {"YES": "INCLUDED", "NO": "EXCLUDED"}.get(second[c][slot]) if slot == "permanent_ions" else None
                scopes[c][slot] = tie or policy["when_unclear"]
                if tie:
                    scopes[c]["_tie"] = "the evidence on permanent ions is mixed, so the second reader decided"
            elif slot == "permanent_ions" and second[c][slot] in ("YES", "NO"):
                scopes[c] |= {slot: {"YES": "INCLUDED", "NO": "EXCLUDED"}[second[c][slot]], "_tie": "few cases of its own, so it follows the second reader's reading of the text"}
            else:
                scopes[c][slot] = scopes[nearest][slot] if nearest else policy["defaults"][slot]
                if slot == "permanent_ions":
                    scopes[c]["_from"] = nearest or ""
        for c in neutral:  # nothing below a class that leaves them out may have them
            if scopes[c][slot] == "INCLUDED" and any(scopes[p]["scope"] == "NEUTRAL" and scopes[p][slot] == "EXCLUDED" for p in above[c]):
                parent = next(p for p in above[c] if scopes[p]["scope"] == "NEUTRAL" and scopes[p][slot] == "EXCLUDED")
                scopes[c] |= {slot: "EXCLUDED", "_blocked": f"{parent}, a parent class, leaves them out"}
                if scopes[c][sure] == "CLEAR":
                    scopes[c][sure] = "UNCLEAR"


def facts(row: dict) -> dict[str, str]:
    """The evidence columns of the record."""
    listed = [(f, number(row, f"members_{f.lower()}")) for f in CHARGE_FORMS]
    fits = [(f, number(row, f"fit_{f.lower()}_members"), number(row, f"fit_{f.lower()}")) for f in CHARGE_FORMS] if row["fit_neutral"] else []
    return {"members_by_form": "; ".join(f"{f} {n}" for f, n in listed if n),
            "ion_partners": f"{row['of_which_members_neutral_ion']} of {row['neutral_member_ion_partners']}",
            "zwitterion_partners": f"{row['of_which_members_neutral_zwitterion']} of {row['neutral_member_zwitterion_partners']}",
            "fits_by_form": "; ".join(f"{f} {o} of {n}" for f, o, n in fits if n),
            "sibling_classes": row["sibling_classes"], "conjugate_links": row["conjugate_links"], "text_charge_words": row["text_charge_words"]}


def rationale(row: dict, scope: dict, over: dict, names: dict[str, str]) -> str:
    """One readable line on why."""
    parts = [over["reason"]] if over else []
    if scope["scope"] == "NEUTRAL":
        partners = number(row, "neutral_member_ion_partners")
        parts.append(f"Members' ions are left out ({row['of_which_members_neutral_ion']} of {partners} listed)" if partners else "ChEBI has no ion of any member to compare with")
        if row["sibling_classes"]:
            parts.append("ChEBI has a sibling ion or zwitterion class")
        observed, expected = ratio(row, "permanent_ion")
        if number(row, "fit_permanent_ion"):
            parts.append(f"permanent ions: {observed} listed, {expected:.1f} expected at the rate of neutral molecules")
        if "_from" in scope:
            parts.append(f"few cases of its own, so it follows {names[scope['_from']]}" if scope["_from"] else "few cases of its own or its parents, so it follows the ChEBI-wide pattern")
        if "_tie" in scope:
            parts.append(scope["_tie"])
        if "_blocked" in scope:
            parts.append(scope["_blocked"].replace(scope["_blocked"].split(",")[0], names[scope["_blocked"].split(",")[0]], 1))
    elif not over:
        parts.append(f"The name is that of {'an' if scope['scope'] == 'ANION' else 'a'} {scope['scope'].lower()} class")
    return "; ".join(parts) + "."


QUESTION = """You are a ChEBI curator working out what ChEBI means by some of its grouping classes. For each class decide which charge forms it is INTENDED to cover. Judge from the name, the text and the evidence. ChEBI's member lists are incomplete and not uniform, so a few exceptional members do not show intent; compare rates.

Charge forms of a molecule:
- NEUTRAL: uncharged. Betaines, nitro groups and N-oxides count here, because no uncharged tautomer exists.
- ION: made by losing or gaining protons (carboxylate, ammonium).
- PERMANENT_ION: net charge that no proton transfer removes (quaternary ammonium, flavylium), protonation sites uncharged.
- ZWITTERION: net charge zero, but a proton sits on the cationic atom ([NH3+]...[O-]).

Evidence for each class:
- members_by_form: ChEBI's members by charge form. Of all ChEBI structures 90% are NEUTRAL, 5.5% ION, 1.0% PERMANENT_ION, 0.5% ZWITTERION and 2.6% have several components.
- ion_partners / zwitterion_partners: "a of b": b ions (zwitterions) of the class's own neutral members exist in ChEBI, and a of them are in the class too.
- fits_by_form: "a of b": b molecules have the structure the class describes, whatever their charge, and ChEBI lists a of them. Compare the rate of a form with the rate for NEUTRAL.
- sibling_classes, conjugate_links: ion or zwitterion classes that correspond to this class.

Answer for each class:
- scope: NEUTRAL (the uncharged compound), ANION, CATION, ZWITTERION, SALT (several components), or EITHER (any charge).
- permanent_ions: for a NEUTRAL class, does it also cover permanent ions? YES, NO or UNCLEAR. NA for other scopes.
- zwitterions: for a NEUTRAL class, does it also cover zwitterions? YES, NO or UNCLEAR. NA for other scopes.
- reason: at most 25 words.

Classes:
"""


@app.command(name="second-reading")
def second_reading(batch: int = 15, jobs: int = 9) -> None:
    """Have every class read by a fresh agent that does not see the decision."""
    rows, bench = evidence(), Benchmark()
    READINGS.mkdir(parents=True, exist_ok=True)
    ids = sorted(rows)
    yes = {"enum": ["YES", "NO", "UNCLEAR", "NA"]}
    schema = lab.entries(n={"type": "integer"}, scope={"enum": ["NEUTRAL", "ANION", "CATION", "ZWITTERION", "SALT", "EITHER"]},
                         permanent_ions=yes, zwitterions=yes, reason={"type": "string"})

    def one(start: int) -> int:
        path = READINGS / f"{start}.json"
        chunk = ids[start:start + batch]
        if not path.exists():
            shown = [{"n": n, "class": rows[c]["name"], "text": lab.plain(rows[c]["text"]) or "(none)",
                      "parents": [bench.labels["names"][p] for p in bench.labels["direct_parents"].get(c, [])],
                      **{k: v for k, v in facts(rows[c]).items() if v and k != "text_charge_words"}} for n, c in enumerate(chunk, 1)]
            text = QUESTION + "\n".join(json.dumps(x, ensure_ascii=False) for x in shown)
            reply = lab.call(text, schema, [(x["n"], "") for x in shown])
            path.write_text(json.dumps({**reply, "classes": chunk}))
        return start

    with ThreadPoolExecutor(jobs) as pool:
        for start in pool.map(one, range(0, len(ids), batch)):
            print(start, flush=True)


@app.command()
def decide() -> None:
    """Combine evidence, policy and the second reading into the recorded scopes."""
    policy, rows, bench = yaml.safe_load(POLICY.read_text()), evidence(), Benchmark()
    parents, names = bench.labels["direct_parents"], bench.labels["names"]
    second = {c: {"permanent_ions": "NA", "zwitterions": "NA", **recorded_reading(r)} for c, r in read_records(ROOT / policy["scopes"]).items()}
    for path in READINGS.glob("*.json"):
        reply = json.loads(path.read_text())
        second |= {c: v for c, v in zip(reply["classes"], sorted(reply["verdicts"], key=lambda v: v["n"]))}
    scopes = decide_all(rows, parents, policy, second)
    out = []
    for c, scope in scopes.items():
        other = second[c]
        if other["scope"] != scope["scope"]:
            scope["scope_certainty"] = "UNCLEAR"
        elif scope["scope"] == "NEUTRAL":
            for slot in ("permanent_ions", "zwitterions"):
                sure, says = f"{slot}_certainty", {"YES": "INCLUDED", "NO": "EXCLUDED"}.get(other[slot])
                if says and says != scope[slot]:
                    scope[sure] = "UNCLEAR"
        out.append({"class_id": c, "class_label": names[c], **{k: v for k, v in scope.items() if not k.startswith("_")},
                    "rationale": rationale(rows[c], scope, policy["overrides"].get(c, {}), names), **{k: v for k, v in facts(rows[c]).items() if v},
                    "second_reading": "; ".join([other["scope"]] + [f"{s.replace('_', ' ')} {other[s]}" for s in ("permanent_ions", "zwitterions") if other[s] != "NA"]),
                    "second_reading_reason": " ".join(other["reason"].split()), "decided_by": "claude-opus-5-6", "decided_on": date.today().isoformat(),
                    "review_status": "AGENT_REVIEWED"})
    problems = validate_records(out)
    assert not problems, problems[:5]
    write_records(ROOT / policy["scopes"], out)
    print(f"{len(out)} classes written")


@app.command()
def probes(per_form: int = 2) -> None:
    """Write the molecules the scope test checks: for each class and charge form, the smallest that meet its structure."""
    import numpy as np

    import evaluate as ev
    from chemrof.charge_scope import read_scopes

    bench, scopes = Benchmark(), read_scopes(ROOT / "src/data/charge_scope/chebi.tsv", ROOT / "src/data/charge_scope/salts.tsv")
    definitions = bench.load()
    apart = [c for c in scopes if not any(ev.metaclass_of(definitions[x]) in ev.PROTONATION for x in ev.closure(c, definitions))]
    fits, accepted = bench.predict(ev.without_charge(definitions), apart), bench.predict(definitions, list(scopes))
    wide, exact = ({c: v for c, v in zip(scopes, bench.predict({**definitions, **q}, [f"tmp:{c}" for c in scopes]).values())}
                   for q in (ev.parent_queries(list(scopes)), ev.component_queries(list(scopes))))
    bench.close()
    bench.charged  # fills charge_forms
    size = np.array([len(k) for k in bench.labels["keys"]])
    rows = []
    for c in sorted(scopes):
        # an ion class has no structure apart from its charge: probe it with relatives of what it accepts
        pool = fits[c] if c in fits else np.isin(bench.group, np.unique(bench.group[accepted[c]]))
        for form in (*CHARGE_FORMS, *COMPOSITIONS):
            if form in COMPOSITIONS:  # a member component is what counts, except in a class about salts itself
                pool = accepted[c] if scopes[c]["scope"] == "SALT" else wide[c]  # with salts of members' ions, which must stay out
            found = np.flatnonzero(pool & (bench.charge_forms == form))
            for i in found[np.argsort(size[found], kind="stable")][:per_form]:
                rows.append({"class_id": c, "molecule": bench.ids[i], "smiles": bench.labels["keys"][i], "form": form, "fits_structure": str(bool(accepted[c][i] or exact[c][i]) if form in COMPOSITIONS else c in fits or bool(accepted[c][i])).lower()})
    with open(ROOT / "src/data/charge_scope/probes.tsv", "w", newline="") as fh:
        writer = csv.DictWriter(fh, list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "probes for", len({r["class_id"] for r in rows}), "classes")


if __name__ == "__main__":
    app()
