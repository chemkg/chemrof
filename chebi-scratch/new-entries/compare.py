"""Score `chemrof add` records against the ChEBI curator records (release 258).

    uv run python chebi-scratch/new-entries/compare.py records.yaml chebi-scratch/new-entries/data

Writes comparison.tsv and comparison.md next to the records file and prints the
markdown table. Truth comes only from here; the pipeline never sees it.
"""

import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

import pandas as pd
import yaml

REL = {"3": "has part", "6": "conjugate acid of", "7": "conjugate base of", "8": "enantiomer of",
       "11": "tautomer of", "9": "part of"}
FORM_RELS = {"3", "6", "7", "8", "11"}


def plain(name: str) -> str:
    return re.sub(r"<[^>]+>", "", name or "")


def norm(name: str) -> str:
    """Compare names ignoring case, markup, Unicode minus/hyphen variants and spacing."""
    s = unicodedata.normalize("NFKC", plain(name)).lower()
    s = s.replace("−", "-").replace("‐", "-").replace("–", "-").replace("beta", "β").replace("alpha", "α")
    return re.sub(r"\s+", " ", s).strip()


def read(path: Path, **kw) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t", dtype=str, **kw)


def main(records_path: Path, data: Path) -> None:
    here = Path(__file__).parent
    tests = read(here / "test_entries.tsv").set_index("label")
    records = {r["label"]: r for r in yaml.safe_load(records_path.read_text())}
    comp = read(data / "compounds.tsv.gz", usecols=["id", "name", "definition"]).fillna("").set_index("id")
    st = read(data / "structures.tsv.gz", usecols=["compound_id", "standard_inchi_key", "default_structure"])
    st = st[st.default_structure.str.lower().isin(["t", "true"])].drop_duplicates("compound_id")
    key_of = dict(zip(st.compound_id, st.standard_inchi_key))
    ids_by_key = defaultdict(list)
    for cid, key in key_of.items():
        if isinstance(key, str):
            ids_by_key[key].append(cid)
    rel = read(data / "relation.tsv.gz", usecols=["relation_type_id", "init_id", "final_id"])
    isa = rel[rel.relation_type_id == "5"]
    parents = defaultdict(set)
    for c, p in zip(isa.init_id, isa.final_id):
        parents[c].add(p)
    old = set(read(data / "rel250/compounds.tsv.gz", usecols=["id"]).id)
    ph73 = read(data / "chebi_pH7_3_mapping.tsv")
    ph73 = dict(zip(ph73.CHEBI, ph73.CHEBI_PH7_3))

    def ancestors(cid: str) -> set[str]:
        seen, stack = set(), [cid]
        while stack:
            for p in parents.get(stack.pop(), ()):
                if p not in seen:
                    seen.add(p)
                    stack.append(p)
        return seen

    def nm(cid: str) -> str:
        return plain(comp.name.get(cid, cid))

    rows = []
    for label, t in tests.iterrows():
        r = records[label]
        cid = t["id"]
        cname = plain(t["name"])
        # duplicates
        chebi_dups = [c for c in ids_by_key.get(key_of.get(cid, ""), []) if c != cid]
        dup_hits = r["duplicates"]["input"]
        exact = [h["id"] for h in dup_hits if h["verdict"] == "exact duplicate"]
        near = [f"{h['id']} ({h['verdict']})" for h in dup_hits if h["verdict"] != "exact duplicate"]
        # forms: ChEBI links of the entry, both directions
        links = []
        out = rel[(rel.init_id == cid) & rel.relation_type_id.isin(FORM_RELS)]
        links += [(REL[a], b) for a, b in zip(out.relation_type_id, out.final_id)]
        inn = rel[(rel.final_id == cid) & rel.relation_type_id.isin(["6", "7", "8", "11"])]
        links += [(f"inverse {REL[a]}", b) for a, b in zip(inn.relation_type_id, inn.init_id)]
        links = list(dict.fromkeys(links))
        our_keys = {f["inchikey"] for f in r["forms"] if f["inchikey"]}
        recovered = [(k, b) for k, b in links if key_of.get(b) in our_keys]
        missed = [(k, b) for k, b in links if key_of.get(b) not in our_keys]
        # pH 7.3 major microspecies vs Rhea's mapping
        ms = [f for f in r["forms"] if "pH 7.3 major microspecies" in f["relation"]]
        our_ms_key = ms[0]["inchikey"] if ms else r["computed"]["inchikey"]
        rhea_ms = ph73.get(cid)
        if rhea_ms is None:
            ph_verdict = "not in Rhea mapping"
        else:
            ph_verdict = "agree" if key_of.get(rhea_ms) == our_ms_key else f"differ (Rhea: {rhea_ms} {nm(rhea_ms)})"
        # parents
        truth = parents.get(cid, set())
        truth_anc = set().union(*(ancestors(p) for p in truth)) if truth else set()
        verdicts = []
        for p in r.get("proposed_parents", []):
            q = p["id"].removeprefix("CHEBI:")
            if p.get("inchikey") and not q.isdigit():  # a generated new entry: match by structure
                q = next((t for t in truth if key_of.get(t) == p["inchikey"]), q)
            if q in truth:
                v = "exact"
            elif q in truth_anc:
                v = "ancestor"
            elif truth & ancestors(q):
                v = "descendant"
            elif q in ancestors(cid):
                v = "ancestor"
            else:
                v = "wrong"
            verdicts.append((p["name"] + (" (generated)" if not p["id"].startswith("CHEBI:") else ""), v))
        best = next((v for v in ("exact", "descendant", "ancestor", "wrong") if v in {x[1] for x in verdicts}), "none")
        # how many of ChEBI's parents were hit (exactly, or by a proposal below/above them)
        hit = sum(1 for tp in truth if any(
            p["id"].removeprefix("CHEBI:") == tp
            or tp in ancestors(p["id"].removeprefix("CHEBI:"))
            for p in r.get("proposed_parents", [])))
        # grouping memberships consistent with ChEBI's own classification
        g_all = [g["id"].removeprefix("CHEBI:") for g in r["groupings"]["all"] if g["id"].startswith("CHEBI:")]
        g_ok = [g for g in g_all if g in ancestors(cid)]
        g_bad = [nm(g) for g in g_all if g not in ancestors(cid)]
        rows.append({
            "label": label, "chebi_id": f"CHEBI:{cid}", "chebi_name": cname,
            "status": r["status"], "exact_dup": ";".join(exact), "near_dups": "; ".join(near),
            "chebi_internal_dups": ";".join(f"CHEBI:{c} {nm(c)}" for c in chebi_dups),
            "n_forms": len(r["forms"]),
            "chebi_links": len(links), "links_recovered": len(recovered),
            "links_missed": "; ".join(f"{k} {nm(b)}{'' if b in old else ' [new]'}" for k, b in missed),
            "pH73": ph_verdict,
            "chebi_parents": "; ".join(f"{nm(p)}{'' if p in old else ' [new]'}" for p in sorted(truth)),
            "proposed_parents": "; ".join(f"{n} [{v}]" for n, v in verdicts),
            "parent_best": best, "chebi_parents_hit": f"{hit}/{len(truth)}",
            "groupings_consistent": f"{len(g_ok)}/{len(g_all)}", "groupings_not_in_chebi": "; ".join(g_bad),
            "our_name": r["name"], "name_match": norm(r["name"] or "") == norm(cname),
            "name_candidates": " | ".join(f"{k}: {v}" for k, v in r["name_candidates"].items() if v),
            **{f"name_match_{k}": norm(v or "") == norm(cname) for k, v in r["name_candidates"].items()},
            "chebi_definition": plain(comp.definition.get(cid, "")),
            "our_definition": r["definition"].get("llm") or r["definition"].get("template") or "",
            "template_definition": r["definition"].get("template") or "",
        })
    df = pd.DataFrame(rows)
    df.to_csv(records_path.with_suffix(".comparison.tsv"), sep="\t", index=False)
    print(df[["label", "chebi_name", "status", "links_recovered", "chebi_links", "pH73",
              "parent_best", "chebi_parents_hit", "name_match"]].to_string())
    print("\nparent_best:", df.parent_best.value_counts().to_dict())
    allv = [v.rsplit("[", 1)[1].rstrip("]") for cell in df.proposed_parents if cell for v in cell.split("; ")]
    print("all proposals:", pd.Series(allv).value_counts().to_dict())
    print("names matching:", int(df.name_match.sum()), "/", len(df),
          {c: int(df[c].sum()) for c in df.columns if c.startswith("name_match_")})
    print("links recovered:", int(df.links_recovered.sum()), "/", int(df.chebi_links.sum()))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
