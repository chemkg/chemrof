"""Build the pool of ChEBI entries added after release 250 and tag them by kind.

Selection only; the pipeline never reads this script's outputs except the
structure column of test_entries.tsv.

    uv run python chebi-scratch/new-entries/select_entries.py chebi-scratch/new-entries/data

Writes pool.tsv (every 3-star entry with a structure that is new since rel250,
with kind tags), test_entries.tsv (the chosen entries, with their ChEBI ids, for
scoring), blind/<label>.mol (ChEBI's molfile) and blind_input.tsv (label and
molfile path only: the pipeline's sole input)
next to this script.
"""

import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

KINDS = {
    "lipid": "18059",
    "amino_acid": "33709",
    "peptide": "16670",
    "carbohydrate": "16646",
    "carbohydrate_derivative": "63299",
    "alkaloid": "22315",
    "terpenoid": "26873",
    "flavonoid": "47916",
    "polyketide": "26188",
    "nucleotide": "36976",
    "organic_anion": "25696",
    "organic_cation": "25697",
    "zwitterion": "27369",
}
#: Chosen by hand from pool.tsv to spread across kinds (see README.md).
CHOSEN = [
    "747565", "747450", "747570", "760776", "761026", "747352", "747564", "45728",
    "760679", "747583", "747482", "747561", "747617", "747741", "761044", "47264",
    "47263", "747719", "747716", "761261", "747591", "39790",
]
ROLES = {"drug": "23888", "secondary_metabolite": "25212", "natural_product": "25212"}


def read(path: Path, **kw) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t", dtype=str, **kw)


def main(data: Path) -> None:
    old = set(read(data / "rel250/compounds.tsv.gz", usecols=["id"]).id)
    comp = read(data / "compounds.tsv.gz")
    new = comp[~comp.id.isin(old) & (comp.stars == "3")]
    st = read(data / "structures.tsv.gz",
              usecols=["compound_id", "molfile", "smiles", "standard_inchi_key", "default_structure"])
    st = st[st.default_structure.str.lower().isin(["t", "true"])]
    pool = new.merge(st, left_on="id", right_on="compound_id")
    pool = pool[pool.smiles.notna() & ~pool.smiles.str.contains(r"\*", regex=True)]

    rel = read(data / "relation.tsv.gz")
    isa = rel[rel.relation_type_id == "5"]
    parents = defaultdict(set)
    for c, p in zip(isa.init_id, isa.final_id):
        parents[c].add(p)

    def ancestors(cid: str) -> set[str]:
        seen, stack = set(), [cid]
        while stack:
            for p in parents.get(stack.pop(), ()):
                if p not in seen:
                    seen.add(p)
                    stack.append(p)
        return seen

    roles = rel[rel.relation_type_id == "4"].groupby("init_id").final_id.apply(set).to_dict()
    links = rel[rel.relation_type_id.isin(["6", "7", "8", "11"])]
    linked = set(links.init_id) | set(links.final_id)
    rhea = set(read(data / "chebiId_name.tsv", header=None, names=["chebi", "name"]).chebi.str.removeprefix("CHEBI:"))

    tags = []
    for cid in pool.id:
        anc = ancestors(cid)
        t = [k for k, v in KINDS.items() if v in anc]
        role_anc = set()
        for r in roles.get(cid, ()):
            role_anc |= {r} | ancestors(r)
        t += [k for k, v in ROLES.items() if v in role_anc and k != "natural_product"]
        if cid in linked:
            t.append("has_form_links")
        if cid in rhea:
            t.append("rhea")
        tags.append(",".join(t))
    pool = pool.assign(kinds=tags)
    out = Path(__file__).parent / "pool.tsv"
    pool[["id", "name", "status_id", "kinds", "smiles", "standard_inchi_key", "modified_on"]].to_csv(out, sep="\t", index=False)
    print(f"{len(pool)} entries in pool -> {out}")
    chosen = pool.set_index("id").loc[CHOSEN].reset_index()
    chosen = chosen.assign(label=[f"T{i + 1:02d}" for i in range(len(chosen))])
    chosen[["label", "id", "name", "status_id", "kinds", "smiles", "standard_inchi_key"]].to_csv(
        out.with_name("test_entries.tsv"), sep="\t", index=False)
    blind = out.with_name("blind")
    blind.mkdir(exist_ok=True)
    for label, molfile in zip(chosen.label, chosen.molfile):
        (blind / f"{label}.mol").write_text(molfile)
    chosen.assign(structure=[f"{blind.name}/{label}.mol" for label in chosen.label])[
        ["label", "structure"]].to_csv(out.with_name("blind_input.tsv"), sep="\t", index=False)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
