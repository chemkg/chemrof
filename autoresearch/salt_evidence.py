"""Collect the evidence for whether each mirrored class takes in salts, solvates and mixtures of its members.

The partner columns use no ChEMROF definition. For every entity of several components, its main component (the heaviest
one with carbon) is looked up among ChEBI's own entries. Where that entry is a member of the class, is the
entity a member too? The fit columns ask the same of components that meet the class's definition,
beside the rate at which ChEBI lists single molecules that meet it. All counts are split by star rating.

    uv run python autoresearch/salt_evidence.py autoresearch/salt_evidence.tsv
"""

from __future__ import annotations

import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import typer
from rdkit import Chem

import evaluate as ev
from chemrof.charge_scope import SOLVENTS, neutral_parent
from prepare import ROOT

KINDS = {"salt": ("SALT",), "permanent_ion_salt": ("PERMANENT_ION_SALT",), "solvate": ("SOLVATE",), "mixture": ("MIXTURE", "DETACHED_PROTON")}
STARS = (3, 2, 1)
SALT_WORDS = re.compile(r"\b(salts?|hydrates?|hydrochlorides?|solvates?|mixtures?|complex(?:es)?|adducts?|counter-?ions?|components?)\b", re.I)


def main_component(mol: Chem.Mol) -> list[str]:
    """The heaviest component with carbon that is not a solvent, as drawn and with its protonation sites neutralised.

    >>> main_component(Chem.MolFromSmiles("CC(=O)[O-].[Na+].O"))
    ['CC(=O)[O-]', 'CC(=O)O']
    """
    parts = [p for p in Chem.GetMolFrags(mol, asMols=True) if Chem.MolToSmiles(p) not in SOLVENTS] or list(Chem.GetMolFrags(mol, asMols=True))
    best = max(parts, key=lambda p: (any(a.GetAtomicNum() == 6 for a in p.GetAtoms()), p.GetNumHeavyAtoms()))
    return list(dict.fromkeys((Chem.MolToSmiles(best), Chem.MolToSmiles(neutral_parent(best)))))


def sibling_salts(name: str, by_name: dict[str, str]) -> list[str]:
    """Classes named for salts of the class called *name*."""
    stems = {name, name.rstrip("s"), name.removesuffix(" acid"), name.removesuffix(" compound"), name.removesuffix("ic acid") + "ate"}
    return sorted({by_name[k] for s in stems for x in (" salt", " salts", "-salt", " hydrate", " sodium salt", " hydrochloride") if (k := (s + x).lower()) in by_name})


def main(output: Path) -> None:
    """Write one evidence row per mirrored class, and print the ChEBI-wide pattern."""
    bench = ev.Benchmark()
    definitions, names, texts = bench.load(), bench.labels["names"], bench.labels["texts"]
    scopes = ev.read_scopes(ROOT / "src/data/charge_scope/chebi.tsv", ROOT / "src/data/charge_scope/salts.tsv")
    bench.charged  # fills charge_forms
    form, stars, keys = bench.charge_forms, bench.stars, bench.labels["keys"]
    kind_of = {f: k for k, fs in KINDS.items() for f in fs}
    several = [i for i, f in enumerate(form) if f in kind_of]
    entry = defaultdict(list)
    for i, k in enumerate(keys):
        entry[k].append(i)
    partner = {i: [j for s in main_component(Chem.MolFromSmiles(keys[i])) for j in entry.get(s, [])] for i in several}
    single = {c: definitions[c] for c in definitions}
    queries = ev.parent_queries(list(scopes))
    fits = bench.predict({**single, **queries}, [f"tmp:{c}" for c in scopes])
    own = bench.predict(single, list(scopes))
    bench.close()
    db = sqlite3.connect(f"file:{Path(bench.config['chebi_db']).expanduser()}?mode=ro", uri=True)
    parts = defaultdict(set)
    for s, o in db.execute("select subject, object from edge where predicate='BFO:0000051'"):
        parts[s].add(o)
    by_name = {n.lower(): c for c, n in names.items()}
    rows, pooled = [], Counter()
    for c in sorted(scopes):
        truth = bench.members(c)
        row = {"class_id": c, "name": names[c], "members": int(truth.sum())}
        count: Counter = Counter()
        for i in several:
            kind, star = kind_of[form[i]], int(stars[i])
            if truth[i]:
                count["members", kind, star] += 1
            if any(truth[j] for j in partner[i]):
                count["partners", kind, star] += 1
                count["listed", kind, star] += int(truth[i])
            if fits[f"tmp:{c}"][i]:
                count["fit", kind, star] += 1
                count["fit_listed", kind, star] += int(truth[i])
        for what in ("members", "partners", "listed", "fit", "fit_listed"):
            for k in KINDS:
                for s in STARS:
                    row[f"{k}_{what}_{s}star"] = count[what, k, s]
        for s in STARS:
            alone = own[c] & (stars == s) & ~np.isin(form, list(kind_of))
            row[f"single_fit_{s}star"], row[f"single_fit_listed_{s}star"] = int(alone.sum()), int((alone & truth).sum())
        row["sibling_salt_classes"] = "; ".join(f"{x} {names[x]}" for x in sibling_salts(names[c], by_name) if x != c)
        row["text_salt_words"] = "; ".join(sorted({w.lower() for w in SALT_WORDS.findall(texts.get(c, ""))}))
        row["text"] = " ".join(texts.get(c, "").split())
        if scopes[c]["scope"] == "NEUTRAL":
            pooled.update(count)
        rows.append(row)
    ev.write_rows(output, rows)
    print("neutral classes together, listed of partners:")
    for k in KINDS:
        print(f"  {k}: " + "; ".join(f"{s}-star {pooled['listed', k, s]} of {pooled['partners', k, s]}" for s in STARS))
    for s in STARS:
        them = [i for i in several if stars[i] == s]
        print(f"  {s}-star entities of several components: {len(them)}, with a has-part link {sum(bool(parts[bench.ids[i]]) for i in them)}")


if __name__ == "__main__":
    typer.run(main)
