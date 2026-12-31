"""Measure the SMILES backslashes that ChEBI's ontology release drops.

ChEBI's database (REST API, flat files) writes double-bond configuration in SMILES with
'/' and '\\'. The ontology release (chebi.obo, chebi.owl, and what OLS and the semsql
build serve) drops every '\\', so E/Z configuration is lost. This script compares the
two for one release, and checks which ChEMROF example SMILES carry the stripped form.

    uv run python chebi-scratch/smiles-backslash/measure.py RELEASE_DIR

RELEASE_DIR holds, from one ChEBI release:
    https://ftp.ebi.ac.uk/pub/databases/chebi/ontology/chebi.obo.gz
    https://ftp.ebi.ac.uk/pub/databases/chebi/flat_files/structures.tsv.gz
    https://ftp.ebi.ac.uk/pub/databases/chebi/flat_files/compounds.tsv.gz

Writes, next to this script:
    chebi_backslash_loss.tsv.gz   every ChEBI record whose SMILES lose backslashes
    chemrof_examples.tsv          ChEMROF example SMILES that lose E/Z, with verdicts
"""

import collections
import gzip
import json
import re
import sys
from pathlib import Path

import pandas as pd
import yaml
from rdkit import Chem, RDLogger

from chemrof.grouping.evaluate import GroupingRegistry
from chemrof.grouping.invariance import classification_examples

RDLogger.DisableLog("rdApp.*")
HERE = Path(__file__).parent
REPO = HERE.parent.parent
EXAMPLES = REPO / "src" / "data" / "examples" / "valid"
SMILES_PROPERTY = re.compile(r'^property_value: chemrof:smiles_string "(.*)" xsd:string$')


def release_smiles(obo_gz: Path) -> dict[str, str]:
    """ChEBI id -> SMILES as written in the OBO release (raw text, not unescaped)."""
    out, current = {}, None
    with gzip.open(obo_gz, "rt") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith("["):
                current = None
            elif line.startswith("id: CHEBI:"):
                current = line[4:]
            elif current and (m := SMILES_PROPERTY.match(line)):
                out[current] = m.group(1)
    return out


def database_smiles(release_dir: Path) -> pd.DataFrame:
    """Default structures of non-deleted compounds, indexed by ChEBI id."""
    st = pd.read_csv(release_dir / "structures.tsv.gz", sep="\t", dtype=str,
                     usecols=["compound_id", "smiles", "standard_inchi_key", "default_structure"])
    st = st[st.default_structure.str.lower().isin(["t", "true"])].drop_duplicates("compound_id")
    comp = pd.read_csv(release_dir / "compounds.tsv.gz", sep="\t", dtype=str,
                       usecols=["id", "status_id", "stars", "name"])
    db = comp[comp.status_id != "7"].merge(st, left_on="id", right_on="compound_id")
    db = db[db.smiles.notna()]
    return db.set_index("CHEBI:" + db.id)


def defined_ez(mol) -> int | None:
    """Number of double bonds with a defined E/Z (cis/trans) configuration."""
    if mol is None:
        return None
    return sum(b.GetStereo() != Chem.BondStereo.STEREONONE
               for b in mol.GetBonds() if b.GetBondType() == Chem.BondType.DOUBLE)


def effect(db_smiles: str, other: str) -> str:
    n_db, n_other = defined_ez(Chem.MolFromSmiles(db_smiles)), defined_ez(Chem.MolFromSmiles(other))
    if n_db is None or n_other is None:
        return "unparseable"
    if n_other == n_db:
        return "ez_kept"
    return "ez_all_lost" if n_other == 0 else "ez_partly_lost"


def compare_chebi(rel: dict[str, str], db: pd.DataFrame) -> tuple[collections.Counter, pd.DataFrame]:
    stats, rows = collections.Counter(), []
    stats["release_smiles"] = len(rel)
    stats["release_smiles_with_backslash"] = sum("\\" in s for s in rel.values())
    stats["database_smiles"] = len(db)
    stats["database_smiles_with_backslash"] = int(db.smiles.str.contains("\\", regex=False).sum())
    for cid, r in db.iterrows():
        rs = rel.get(cid)
        if rs is None:
            stats["missing_from_release"] += 1
        elif rs == r.smiles:
            stats["identical"] += 1
        elif "\\" in r.smiles and rs == r.smiles.replace("\\", ""):
            kind = effect(r.smiles, rs)
            m, m_db = Chem.MolFromSmiles(rs), Chem.MolFromSmiles(r.smiles)
            release_key = Chem.MolToInchiKey(m) if m is not None else ""
            db_key = Chem.MolToInchiKey(m_db) if m_db is not None else ""
            stats["differs_only_by_dropped_backslashes"] += 1
            stats[kind] += 1
            stats[f"{kind}, 3-star"] += r.stars == "3"
            # The database SMILES gives the record's own InChIKey; the release SMILES does not.
            stats["inchikey_reproduced_by_database_not_release"] += (
                db_key == r.standard_inchi_key and release_key != r.standard_inchi_key)
            rows.append(dict(chebi=cid, name=r["name"], stars=r.stars, effect=kind,
                             ez_database=defined_ez(Chem.MolFromSmiles(r.smiles)),
                             ez_release=defined_ez(m), standard_inchi_key=r.standard_inchi_key,
                             release_smiles_inchi_key=release_key, database_smiles=r.smiles))
        else:
            stats["differs_otherwise"] += 1
    return stats, pd.DataFrame(rows)


def compare_examples(db: pd.DataFrame) -> tuple[collections.Counter, pd.DataFrame]:
    """ChEMROF classification examples whose SMILES lack E/Z that ChEBI's database has."""
    registry = GroupingRegistry.from_directory(EXAMPLES, cache=False)
    stats, rows = collections.Counter(), []
    for class_id, ex in classification_examples(registry):
        entity, smiles = ex.get("example_entity"), ex.get("smiles_string")
        if not smiles or entity not in db.index or "\\" not in db.at[entity, "smiles"]:
            continue
        db_smiles = db.at[entity, "smiles"]
        kind = effect(db_smiles, smiles)
        if kind not in ("ez_all_lost", "ez_partly_lost"):
            continue
        stripped = smiles == db_smiles.replace("\\", "")
        verdict, verdict_db = registry.is_member(class_id, smiles), registry.is_member(class_id, db_smiles)
        stats["examples_losing_ez"] += 1
        stats["exact_release_copy" if stripped else "rewritten_release_smiles"] += 1
        stats["verdict_unchanged" if verdict == verdict_db else "verdict_changes"] += 1
        rows.append(dict(grouping=class_id, chebi=entity, name=db.at[entity, "name"], effect=kind,
                         exact_release_copy=stripped, expected_member=ex.get("expected_member"),
                         verdict=verdict, verdict_with_database_smiles=verdict_db,
                         example_smiles=smiles, database_smiles=db_smiles))
    return stats, pd.DataFrame(rows)


def main(release_dir: Path) -> None:
    rel, db = release_smiles(release_dir / "chebi.obo.gz"), database_smiles(release_dir)
    chebi_stats, chebi_rows = compare_chebi(rel, db)
    chebi_rows.to_csv(HERE / "chebi_backslash_loss.tsv.gz", sep="\t", index=False, compression="gzip")
    ex_stats, ex_rows = compare_examples(db)
    ex_rows.sort_values(["grouping", "chebi"]).to_csv(HERE / "chemrof_examples.tsv", sep="\t", index=False)
    print(json.dumps({"chebi": chebi_stats, "chemrof_examples": ex_stats}, indent=1, default=int))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
