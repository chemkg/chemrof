"""Collisions, extensional duplicates and edit churn for grouping definition hashes.

    uv run python chebi-scratch/identifiers/analyse.py src/data/examples/valid CHEBI_EXPORT_DIR \
        --round0 ROUND0_DIR -o chebi-scratch/identifiers

ROUND0_DIR holds the definitions as first written in the previous round, made with
``round0_defs.py ROUND0_DIR`` (the generator used then, before the sterol and
monosaccharide fixes). Definitions absent from ROUND0_DIR are taken to be unchanged.
CHEBI_EXPORT_DIR holds ``chebi_props.tsv`` and ``chebi_isa_closure.tsv`` (see
chebi-scratch/groupings/README.md).

The reference ("benchmark") set is the one ``chebi-scratch/groupings/benchmark.py``
samples: for each ChEBI-identified definition, up to 500 ChEBI members and up to 500
members of the reference genus that ChEBI does not place in the class (seed 42), plus
every classification example. Every molecule grouping is evaluated on the whole set.

Writes ``hashes.tsv`` (id, name, hash with Merkle and with id references, round-0
hashes) and ``extensional_duplicates.tsv``, and prints a summary.
"""

from __future__ import annotations

import argparse
import collections
import csv
import random
import sys
from pathlib import Path

from rdkit import Chem, RDLogger

from chemrof.grouping.evaluate import GroupingRegistry, load_definitions
from chemrof.grouping.identifier import canonical_forms, grouping_ids
from chemrof.identifier_policy import IdentifierPolicy

sys.path.insert(0, str(Path(__file__).parent.parent / "groupings"))
from benchmark import SAMPLE, load_chebi, reference_genus  # noqa: E402

RDLogger.DisableLog("rdApp.*")


def round0_definitions(current: list[dict], round0_dir: Path) -> list[dict]:
    old = {d["id"]: d for d in load_definitions(round0_dir)}
    return [old.get(d["id"], d) for d in current]


def reference_set(reg: GroupingRegistry, chebi_dir: Path) -> dict[str, str]:
    """Molecule id -> SMILES for the benchmark sample plus the classification examples."""
    label, smiles, desc = load_chebi(chebi_dir)
    rng = random.Random(42)
    all_ids = sorted(smiles)
    chosen: set[str] = set()
    for class_id in reg.classes():
        if not class_id.startswith("CHEBI:"):
            continue
        pos = sorted(desc.get(class_id, ()))
        genus = reference_genus(reg, class_id, desc)
        pool = sorted(desc[genus]) if genus else all_ids
        pos_set = set(pos)
        neg = [c for c in pool if c not in pos_set and c != class_id]
        chosen.update(rng.sample(pos, min(SAMPLE, len(pos))))
        chosen.update(rng.sample(neg, min(SAMPLE, len(neg))))
    out = {c: smiles[c] for c in chosen}
    for d in reg.definitions.values():
        for ex in d.get("classification_examples", []):
            out.setdefault(ex.get("example_entity") or ex["smiles_string"], ex["smiles_string"])
    return out


def extensions(reg: GroupingRegistry, molecules: dict[str, str]) -> dict[str, frozenset[str]]:
    parsed = []
    for mid, smi in sorted(molecules.items()):
        mol = Chem.MolFromSmiles(smi)
        if mol is not None:
            parsed.append((mid, mol, Chem.MolToSmiles(mol)))
    print(f"reference set: {len(parsed)} molecules parsed of {len(molecules)}", file=sys.stderr)
    ext = {}
    for i, class_id in enumerate(reg.classes()):
        ext[class_id] = frozenset(mid for mid, mol, key in parsed if reg._member(class_id, mol, key))
        print(f"  [{i + 1}/{len(reg.classes())}] {class_id} {len(ext[class_id])}", file=sys.stderr)
    return ext


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("definitions", type=Path)
    ap.add_argument("chebi_dir", type=Path)
    ap.add_argument("--round0", type=Path, required=True)
    ap.add_argument("-o", "--outdir", type=Path, required=True)
    args = ap.parse_args()

    current = load_definitions(args.definitions)
    old = round0_definitions(current, args.round0)
    names = {d["id"]: d.get("name", "") for d in current}
    merkle = IdentifierPolicy.load(**{"grouping.references": "hash"})
    by_id = IdentifierPolicy.load(**{"grouping.references": "id"})
    h_now, h_old = grouping_ids(current, merkle), grouping_ids(old, merkle)
    i_now, i_old = grouping_ids(current, by_id), grouping_ids(old, by_id)
    f_now, f_old = canonical_forms(current, by_id), canonical_forms(old, by_id)

    with open(args.outdir / "hashes.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["id", "name", "hash_merkle", "hash_id_refs", "round0_hash_merkle", "round0_hash_id_refs"])
        for d in current:
            c = d["id"]
            w.writerow([c, names[c], h_now[c], i_now[c], h_old[c], i_old[c]])

    print("## Collisions")
    for label_, ids in (("merkle", h_now), ("id refs", i_now)):
        dup = {h: [c for c in ids if ids[c] == h] for h, n in collections.Counter(ids.values()).items() if n > 1}
        print(f"{label_}: {len(ids)} definitions, {len(set(ids.values()))} distinct hashes, collisions: {dup or 'none'}")

    print("\n## Churn from round 0 to now")
    edited = [c for c in f_now if f_now[c] != f_old[c]]
    merkle_changed = [c for c in h_now if h_now[c] != h_old[c]]
    id_changed = [c for c in i_now if i_now[c] != i_old[c]]
    print(f"definitions whose own logical slots were edited: {len(edited)}: "
          + ", ".join(f"{c} {names[c]}" for c in edited))
    print(f"hashes changed with Merkle references: {len(merkle_changed)} of {len(h_now)}")
    print(f"hashes changed with id references: {len(id_changed)} of {len(i_now)}")
    print("changed only through the genus chain: "
          + ", ".join(f"{c} {names[c]}" for c in merkle_changed if c not in edited))

    reg = GroupingRegistry(current)
    molecules = reference_set(reg, args.chebi_dir)
    ext = extensions(reg, molecules)
    by_ext = collections.defaultdict(list)
    for c, members in ext.items():
        by_ext[members].append(c)
    groups = [sorted(cs) for members, cs in by_ext.items() if len(cs) > 1]
    print(f"\n## Extensional duplicates on {len(molecules)} reference molecules")
    with open(args.outdir / "extensional_duplicates.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["group", "id", "name", "hash_merkle", "members_in_reference_set"])
        for n, cs in enumerate(sorted(groups), 1):
            print(f"group {n} ({len(ext[cs[0]])} members): " + "; ".join(f"{c} {names[c]} {h_now[c]}" for c in cs))
            for c in cs:
                w.writerow([n, c, names[c], h_now[c], len(ext[c])])
    pairs = sum(len(cs) * (len(cs) - 1) // 2 for cs in groups)
    print(f"{len(groups)} groups, {pairs} pairs with identical members and different hashes")


if __name__ == "__main__":
    main()
