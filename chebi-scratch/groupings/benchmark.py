"""Benchmark declarative grouping definitions against ChEBI's own classification.

For every grouping definition with a CHEBI id, the positives are the ChEBI
subclasses (transitive is_a) that have a concrete SMILES (no R groups), and the
negatives are members of a reference genus that ChEBI does not place in the class.
The reference genus is found by following the definition's genus (or the grouping
an acid/base grouping refers to) up to the nearest ChEBI class with members.

Inputs are two TSV exports of a semsql ChEBI database (see README.md):
``chebi_props.tsv`` (subject, predicate, value) and ``chebi_isa_closure.tsv``
(subject, object).

    uv run python chebi-scratch/groupings/benchmark.py src/data/examples/valid CHEBI_EXPORT_DIR \
        -o chebi-scratch/groupings/benchmark.tsv

With ``--write-examples`` the script appends ``classification_examples`` to each
definition file that has none: the two smallest agreeing positives and negatives,
plus (when there is one) the smallest false negative and false positive, flagged
with ``known_definition_disagreement: true``.
"""

from __future__ import annotations

import argparse
import collections
import csv
import random
from pathlib import Path

import yaml
from rdkit import Chem, RDLogger

from chemrof.grouping.evaluate import ROOT_CLASSES, GroupingRegistry, load_definitions, metaclass_of

RDLogger.DisableLog("rdApp.*")
SAMPLE = 500


def load_chebi(directory: Path):
    label, smiles = {}, {}
    for line in open(directory / "chebi_props.tsv"):
        s, p, v = line.rstrip("\n").split("\t", 2)
        if p == "rdfs:label":
            label[s] = v
        elif p == "chemrof:smiles_string" and "*" not in v:
            smiles[s] = v
    desc = collections.defaultdict(set)
    for line in open(directory / "chebi_isa_closure.tsv"):
        s, o = line.rstrip("\n").split("\t")
        if s != o and s in smiles:
            desc[o].add(s)
    return label, smiles, desc


def reference_genus(reg: GroupingRegistry, class_id: str, desc) -> str | None:
    d = reg.definitions[class_id]
    for key in ("genus", "conjugate_base_of", "conjugate_acid_of", "zwitterion_of"):
        if key in d:
            parent = d[key]
            break
    else:
        classes = d.get("intersection_of_classes") or d.get("union_of_classes") or []
        parent = classes[0] if classes else None
    if parent is None or parent in ROOT_CLASSES:
        return None
    if parent.startswith("CHEBI:") and desc.get(parent):
        return parent
    return reference_genus(reg, parent, desc)


def evaluate(reg, class_id, ids, smiles):
    out = {}
    for c in ids:
        if Chem.MolFromSmiles(smiles[c]) is None:
            continue
        out[c] = reg.is_member(class_id, smiles[c])
    return out


def smallest(ids, smiles, n):
    return sorted(ids, key=lambda c: (len(smiles[c]), c))[:n]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("definitions", type=Path)
    ap.add_argument("chebi_dir", type=Path)
    ap.add_argument("-o", "--output", type=Path, required=True, help="TSV, appended to (one row per class as it is scored)")
    ap.add_argument("--write-examples", action="store_true")
    ap.add_argument("--only", nargs="*", help="restrict to these class ids")
    args = ap.parse_args()

    label, smiles, desc = load_chebi(args.chebi_dir)
    reg = GroupingRegistry(load_definitions(args.definitions))
    files = {}
    for path in args.definitions.glob("*.yaml"):
        d = yaml.safe_load(path.read_text())
        if isinstance(d, dict) and "id" in d:
            files[d["id"]] = path
    rng = random.Random(42)
    all_ids = sorted(smiles)
    rows = []
    for class_id in reg.classes():
        if args.only and class_id not in args.only:
            continue
        if not class_id.startswith("CHEBI:"):
            continue
        d = reg.definitions[class_id]
        pos = sorted(desc.get(class_id, ()))
        genus = reference_genus(reg, class_id, desc)
        pool = sorted(desc[genus]) if genus else all_ids
        pos_set = set(pos)
        neg = [c for c in pool if c not in pos_set and c != class_id]
        pos_s = rng.sample(pos, min(SAMPLE, len(pos)))
        neg_s = rng.sample(neg, min(SAMPLE, len(neg)))
        p = evaluate(reg, class_id, pos_s, smiles)
        n = evaluate(reg, class_id, neg_s, smiles)
        tp = [c for c, v in p.items() if v]
        fn = [c for c, v in p.items() if not v]
        fp = [c for c, v in n.items() if v]
        tn = [c for c, v in n.items() if not v]
        recall = len(tp) / len(p) if p else float("nan")
        # precision estimated by scaling the sampled FP rate to the full negative pool
        est_fp = len(fp) / len(n) * len(neg) if n else 0
        est_tp = recall * len(pos) if p else 0
        precision = est_tp / (est_tp + est_fp) if (est_tp + est_fp) else float("nan")
        rows.append({
            "class_id": class_id, "name": d.get("name"), "metaclass": metaclass_of(d),
            "reference_genus": genus or "(all ChEBI)", "chebi_members": len(pos),
            "positives_tested": len(p), "recall": f"{recall:.3f}",
            "negatives_tested": len(n), "false_positives": len(fp),
            "est_precision": f"{precision:.3f}",
            "fn_examples": " ".join(f"{c}:{label.get(c, '')}" for c in smallest(fn, smiles, 3)),
            "fp_examples": " ".join(f"{c}:{label.get(c, '')}" for c in smallest(fp, smiles, 3)),
        })
        new_file = not args.output.exists()
        with open(args.output, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[-1]), delimiter="\t")
            if new_file:
                w.writeheader()
            w.writerow(rows[-1])
        print(class_id, d.get("name"), f"recall={recall:.3f}", f"prec={precision:.3f}", f"FN={len(fn)}", f"FP={len(fp)}")
        print("   FN:", rows[-1]["fn_examples"])
        print("   FP:", rows[-1]["fp_examples"])
        if args.write_examples and "classification_examples" not in d:
            ex = []
            for c in smallest(tp, smiles, 2):
                ex.append(dict(example_entity=c, name=label.get(c), smiles_string=smiles[c], expected_member=True))
            for c in smallest(tn, smiles, 2):
                ex.append(dict(example_entity=c, name=label.get(c), smiles_string=smiles[c], expected_member=False))
            for c in smallest(fn, smiles, 1):
                ex.append(dict(example_entity=c, name=label.get(c), smiles_string=smiles[c], expected_member=True,
                               known_definition_disagreement=True))
            for c in smallest(fp, smiles, 1):
                ex.append(dict(example_entity=c, name=label.get(c), smiles_string=smiles[c], expected_member=False,
                               known_definition_disagreement=True))
            path = files[class_id]
            text = path.read_text().rstrip("\n") + "\n"
            text += yaml.safe_dump({"classification_examples": ex}, sort_keys=False, allow_unicode=True, width=1000)
            path.write_text(text)


if __name__ == "__main__":
    main()
