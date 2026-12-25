"""Collect the evidence for each class's intended charge scope, from ChEBI alone.

For every ChEBI-mirroring class: its members by charge form, how often a member's differently
charged partner is a member too, its anion/cation/zwitterion sibling classes and conjugate links,
and what its text says about charge. These use no ChEMROF definition, so they cannot be circular.

The ``fit_`` columns do depend on one: of the molecules that meet the class's structural definition with
its charge conditions removed, how many ChEBI lists, by charge form. They are the only view of permanent
ions, which have no differently charged partner to compare with.

    uv run python autoresearch/charge_evidence.py autoresearch/charge_evidence.tsv
"""

from __future__ import annotations

import re
import sqlite3
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import typer
from rdkit import Chem, RDLogger

import evaluate as ev
from chemrof.charge_scope import CHARGE_FORMS, charge_form, neutral_parent

LINKS = {"RO:0018033": "conjugate base of", "RO:0018034": "conjugate acid of", "RO:0018036": "tautomer of"}
ION_NAME = re.compile(r"(anion|cation|zwitterion|\bion\b|\(\d[-−+]\)|ium\b|onate\b|oate\b)", re.I)
CHARGE_WORDS = re.compile(r"\b(anions?|cations?|ions?|ionic|zwitterions?|zwitterionic|deprotonat\w+|protonat\w+|conjugate (?:acid|base)|charged?|uncharged|neutral|salts?)\b", re.I)


def _form(smiles: list[str]) -> list[tuple[str, str]]:
    RDLogger.DisableLog("rdApp.*")
    mols = [Chem.MolFromSmiles(s) for s in smiles]
    return [(charge_form(m), Chem.MolToSmiles(neutral_parent(m))) for m in mols]


def forms(keys: list[str], jobs: int = 6) -> list[tuple[str, str]]:
    """Charge form and neutral form of every structure."""
    size = 2000
    with ProcessPoolExecutor(jobs) as pool:
        return [x for part in pool.map(_form, [keys[i:i + size] for i in range(0, len(keys), size)]) for x in part]


def siblings(name: str, by_name: dict[str, str]) -> dict[str, str]:
    """Classes named for the ion or zwitterion of the class called *name*."""
    stems = {name, name.rstrip("s"), name.replace(" acid", "-acid")}
    if name.endswith("ic acid"):
        stems.add(name[:-7] + "ate")
    out = {}
    for stem in stems:
        for suffix in (" anion", " cation", " zwitterion", "-zwitterion", " ion", " salt", " oxoanion", "(1-)", "(1−)", "(1+)", "(2-)", "(2−)", "(4-)", "(4−)", "ate"):
            c = by_name.get((stem + suffix).lower())
            if c:
                out[c] = stem + suffix
    return out


def main(output: Path) -> None:
    """Write one evidence row per ChEBI-mirroring class."""
    bench = ev.Benchmark()
    definitions, names, texts = bench.load(), bench.labels["names"], bench.labels["texts"]
    classes = [c for c in definitions if c.startswith("CHEBI:") and ev.metaclass_of(definitions[c]) != "MolecularComponentGroupingClass"]
    info = forms(bench.labels["keys"])
    form = [f for f, _ in info]
    base = Counter(form)
    family = defaultdict(list)
    for i, (f, key) in enumerate(info):
        if f != "MULTI_COMPONENT":
            family[key].append(i)
    db = sqlite3.connect(f"file:{Path(bench.config['chebi_db']).expanduser()}?mode=ro", uri=True)
    links = defaultdict(list)
    for s, p, o in db.execute(f"select subject, predicate, object from edge where predicate in ({','.join('?' * len(LINKS))})", list(LINKS)):
        links[s].append((LINKS[p], o))
    by_name = {n.lower(): c for c, n in names.items()}
    protonation = ("AcidAnionGroupingClass", "BaseCationGroupingClass", "ZwitterionGroupingClass")  # the charge is all they add
    structural = [c for c in classes if not any(ev.metaclass_of(definitions[x]) in protonation for x in ev.closure(c, definitions))]
    fits = bench.predict(ev.without_charge(definitions), structural)
    bench.close()
    is_form = {f: np.array([x == f for x in form]) for f in CHARGE_FORMS}
    rows = []
    for c in classes:
        truth = bench.members(c)
        members = [int(i) for i in truth.nonzero()[0]]
        count = Counter(form[i] for i in members)
        row = {"class_id": c, "name": names[c], "members": len(members), **{f"members_{f.lower()}": count[f] for f in CHARGE_FORMS}}
        charged = count["ANION"] + count["CATION"] + count["PERMANENT_ION"]
        row["ion_share"] = round(charged / len(members), 4) if members else ""
        row["ion_share_vs_all_chebi"] = round(row["ion_share"] / ((base["ANION"] + base["CATION"] + base["PERMANENT_ION"]) / len(form)), 2) if members else ""
        # partners: another entry with the same skeleton and a different charge form
        for start, partner in (("NEUTRAL", "ION"), ("NEUTRAL", "ZWITTERION"), ("ION", "NEUTRAL")):
            pairs = both = 0
            for i in members:
                f = "ION" if form[i] in ("ANION", "CATION") else form[i]
                if f != start:
                    continue
                for j in family[info[i][1]]:
                    g = "ION" if form[j] in ("ANION", "CATION") else form[j]
                    if g == partner:
                        pairs, both = pairs + 1, both + bool(truth[j])
            row[f"{start.lower()}_member_{partner.lower()}_partners"], row[f"of_which_members_{start.lower()}_{partner.lower()}"] = pairs, both
        for f in CHARGE_FORMS:
            fit = fits[c] & is_form[f] if c in fits else None
            row[f"fit_{f.lower()}"] = int(fit.sum()) if fit is not None else ""
            row[f"fit_{f.lower()}_members"] = int((fit & truth).sum()) if fit is not None else ""
        found = siblings(names[c], by_name)
        row["sibling_classes"] = "; ".join(f"{k} {names[k]}" for k in sorted(found) if k != c)
        row["conjugate_links"] = "; ".join(sorted({f"{p} {o} {names.get(o, '')}" for p, o in links[c]}))
        row["name_marks_ion"] = bool(ION_NAME.search(names[c]))
        row["text_charge_words"] = "; ".join(sorted({w.lower() for w in CHARGE_WORDS.findall(texts.get(c, ""))}))
        row["text"] = " ".join(texts.get(c, "").split())
        rows.append(row)
    ev.write_rows(output, sorted(rows, key=lambda r: r["class_id"]))
    print(f"{len(rows)} classes; all of ChEBI: {dict(base)}")


if __name__ == "__main__":
    typer.run(main)
