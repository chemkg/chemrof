"""List the ChEBI (release 258) is_a parents of the 22 blind-test entries and say which
have a ChEMROF grouping definition.

    uv run python chebi-scratch/new-entries/parents_todo.py chebi-scratch/new-entries/data

Writes parents_todo.tsv next to this script. A parent is a *molecule* when it has a
structure in ChEBI and no grouping definition would make sense (a stereo-agnostic or
functional parent); otherwise it is a *class* that needs a definition.
"""

import sys
from pathlib import Path

import pandas as pd

from chemrof.grouping.evaluate import load_definitions


def read(path: Path, **kw) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t", dtype=str, **kw)


def main(data: Path) -> None:
    here = Path(__file__).parent
    tests = read(here / "test_entries.tsv")
    defined = {d["id"] for d in load_definitions(Path("src/data/examples/valid"))}
    comp = read(data / "compounds.tsv.gz", usecols=["id", "name", "stars"]).set_index("id")
    old = set(read(data / "rel250/compounds.tsv.gz", usecols=["id"]).id)
    st = read(data / "structures.tsv.gz", usecols=["compound_id", "smiles", "default_structure"])
    st = st[st.default_structure.str.lower().isin(["t", "true"])].drop_duplicates("compound_id")
    smiles = dict(zip(st.compound_id, st.smiles))
    rel = read(data / "relation.tsv.gz", usecols=["relation_type_id", "init_id", "final_id"])
    isa = rel[rel.relation_type_id == "5"]
    rows = []
    for t in tests.itertuples():
        for p in sorted(isa[isa.init_id == t.id].final_id):
            s = smiles.get(p, "")
            kind = "molecule" if s and "*" not in s else "class"
            rows.append({"label": t.label, "entry": f"CHEBI:{t.id}", "parent": f"CHEBI:{p}",
                         "parent_name": comp.name.get(p, ""), "kind": kind,
                         "in_rel250": p in old, "defined": f"CHEBI:{p}" in defined})
    df = pd.DataFrame(rows)
    df.to_csv(here / "parents_todo.tsv", sep="\t", index=False)
    print(df.to_string())
    todo = df[(df.kind == "class") & ~df.defined]
    print(f"\n{len(df)} parent links, {df.parent.nunique()} distinct parents; "
          f"{todo.parent.nunique()} distinct classes without a definition")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
