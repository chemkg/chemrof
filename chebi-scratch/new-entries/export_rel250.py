"""Export ChEBI rel250 flat files in the form chebi-scratch/groupings/benchmark.py reads.

    uv run python chebi-scratch/new-entries/export_rel250.py chebi-scratch/new-entries/data/rel250 OUT_DIR

Writes OUT_DIR/chebi_props.tsv (subject, predicate, value: rdfs:label and
chemrof:smiles_string) and OUT_DIR/chebi_isa_closure.tsv (subject, object; reflexive,
transitive is_a). The new grouping definitions are benchmarked, and their
classification examples drawn, from release 250 so that no blind-test entry (all
added after release 250) can become an example.
"""

import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd


def main(rel250: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    comp = pd.read_csv(rel250 / "compounds.tsv.gz", sep="\t", dtype=str, usecols=["id", "name"])
    st = pd.read_csv(rel250 / "structures.tsv.gz", sep="\t", dtype=str,
                     usecols=["compound_id", "smiles", "default_structure"])
    st = st[st.default_structure.str.lower().isin(["t", "true"])].dropna(subset=["smiles"])
    st = st.drop_duplicates("compound_id")
    with open(out / "chebi_props.tsv", "w") as fh:
        for cid, name in zip(comp.id, comp.name.fillna("")):
            fh.write(f"CHEBI:{cid}\trdfs:label\t{' '.join(name.split())}\n")
        for cid, smi in zip(st.compound_id, st.smiles):
            fh.write(f"CHEBI:{cid}\tchemrof:smiles_string\t{smi}\n")
    rel = pd.read_csv(rel250 / "relation.tsv.gz", sep="\t", dtype=str,
                      usecols=["relation_type_id", "init_id", "final_id"])
    isa = rel[rel.relation_type_id == "5"]
    parents = defaultdict(set)
    for c, p in zip(isa.init_id, isa.final_id):
        parents[c].add(p)

    def anc(c: str) -> frozenset:
        stack, seen = [c], set()
        while stack:
            for p in parents.get(stack.pop(), ()):
                if p not in seen:
                    seen.add(p)
                    stack.append(p)
        return frozenset(seen)

    with open(out / "chebi_isa_closure.tsv", "w") as fh:
        for c in comp.id:
            fh.write(f"CHEBI:{c}\tCHEBI:{c}\n")
            for a in anc(c):
                fh.write(f"CHEBI:{c}\tCHEBI:{a}\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
