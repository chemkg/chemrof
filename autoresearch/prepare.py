"""Build the fixed benchmark data for the grouping autoresearch run. Do not edit during a run.

Reads labels from a semsql build of ChEBI and writes, under ``cache_dir``:

- ``mols-<shard>.pkl``: molecules in the evaluator's standard form
- ``labels.pkl``: ids, names, structures, split groups, members of every class
- ``prepare_stats.yaml``: what was read, repaired and dropped

and, next to this file, ``targets.tsv``: the classes the run is scored on.
"""

from __future__ import annotations

import hashlib
import pickle
import random
import sqlite3
from collections import Counter, defaultdict
from itertools import chain, combinations
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import typer
import yaml
from rdkit import Chem, RDLogger

from chemrof.grouping.evaluate import GroupingRegistry, neutral_parent, standard_form

HERE = Path(__file__).parent
ROOT = HERE.parent
app = typer.Typer(add_completion=False)


def load_config() -> dict:
    return yaml.safe_load((HERE / "config.yaml").read_text())


def cache_dir(config: dict) -> Path:
    return ROOT / config["cache_dir"]


def aromatic_system(mol: Chem.Mol, start: set[int]) -> set[int]:
    """Atoms joined to *start* through aromatic bonds."""
    seen, stack = set(start), list(start)
    while stack:
        for bond in mol.GetAtomWithIdx(stack.pop()).GetBonds():
            for i in (bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()):
                if bond.GetIsAromatic() and i not in seen:
                    seen.add(i)
                    stack.append(i)
    return seen


def repair_aromatic_nh(smiles: str) -> Chem.Mol | None:
    """Parse a SMILES whose aromatic ``[nH]`` were written ``n``, as ChEBI's export does.

    In each ring system without a Kekulé structure a hydrogen is put on the first one or
    two nitrogens that give it one, five-membered rings first. None if none does.

    >>> Chem.MolToSmiles(repair_aromatic_nh("Cc1cnc2ccccc12"))
    'Cc1c[nH]c2ccccc12'
    >>> Chem.MolToSmiles(repair_aromatic_nh("C(c1cnc2ccccc12)c1cnc2ccccc12"))
    'c1ccc2c(Cc3c[nH]c4ccccc34)c[nH]c2c1'
    >>> Chem.MolToSmiles(repair_aromatic_nh("Cn1cnc2c(=O)nc(N)nc12"))  # 9-methylguanine
    'Cn1cnc2c(=O)[nH]c(N)nc21'
    >>> repair_aromatic_nh("c1cccc1") is None
    True
    """
    mol = Chem.MolFromSmiles(smiles, sanitize=False)
    if mol is None:
        return None

    def unkekulized(m: Chem.Mol) -> set[int]:
        out: set[int] = set()
        for problem in Chem.DetectChemistryProblems(m):
            if problem.GetType() == "KekulizeException":
                out |= set(problem.GetAtomIndices())
        return out

    five = {i for ring in Chem.GetSymmSSSR(mol) if len(ring) == 5 for i in ring}
    stuck = unkekulized(mol)
    while stuck:
        system = aromatic_system(mol, {min(stuck)})
        nitrogens = [
            i for i in sorted(system, key=lambda i: (i not in five, i))
            if mol.GetAtomWithIdx(i).GetAtomicNum() == 7 and mol.GetAtomWithIdx(i).GetDegree() == 2
            and not mol.GetAtomWithIdx(i).GetNumExplicitHs() and not mol.GetAtomWithIdx(i).GetFormalCharge()]
        for chosen in chain(combinations(nitrogens, 1), combinations(nitrogens, 2)):
            trial = Chem.RWMol(mol)
            for idx in chosen:
                trial.GetAtomWithIdx(idx).SetNumExplicitHs(1)
                trial.GetAtomWithIdx(idx).SetNoImplicit(True)
            left = unkekulized(trial)
            if not left & system:  # this ring system is solved; go on to the next
                mol, stuck = trial.GetMol(), left
                break
        else:
            return None
    if Chem.SanitizeMol(mol, catchErrors=True) != Chem.SanitizeFlags.SANITIZE_NONE:
        return None
    Chem.AssignStereochemistry(mol, cleanIt=True, force=True)
    return mol


def _prepare(item: tuple[str, str, str]) -> tuple:
    """``(id, status, binary, key, group)`` for one ``(id, smiles, inchikey)``."""
    chebi_id, smiles, inchikey = item
    mol, status = Chem.MolFromSmiles(smiles), "parsed"
    if mol is None:
        mol, status = repair_aromatic_nh(smiles), "repaired"
        if mol is None:
            return chebi_id, "unparsable", None, None, None
        if inchikey and Chem.MolToInchiKey(mol)[:14] != inchikey[:14]:
            return chebi_id, "repair_mismatch", None, None, None
    if Chem.DetectChemistryProblems(Chem.RemoveHs(mol, sanitize=False)):
        return chebi_id, "no_standard_form", None, None, None  # hydrogens as bridging atoms (CHEBI:229457)
    mol = standard_form(mol)
    group = Chem.MolToSmiles(neutral_parent(mol), isomericSmiles=False)
    return chebi_id, status, mol.ToBinary(), Chem.MolToSmiles(mol), group


def _quiet() -> None:
    RDLogger.DisableLog("rdApp.*")


def split_rank(seed: int, group: str) -> int:
    """A fixed pseudo-random rank for a structure group.

    >>> split_rank(1, "CCO") == split_rank(1, "CCO"), split_rank(1, "CCO") == split_rank(2, "CCO")
    (True, False)
    """
    return int.from_bytes(hashlib.sha256(f"{seed}|{group}".encode()).digest()[:8], "big") >> 1


@app.command()
def main() -> None:
    """Export labels, standardise structures and choose the target classes."""
    config = load_config()
    out = cache_dir(config)
    out.mkdir(parents=True, exist_ok=True)
    prefix = config["label_prefix"] + ":%"
    db = sqlite3.connect(f"file:{Path(config['chebi_db']).expanduser()}?mode=ro", uri=True)

    def values(predicate: str) -> dict[str, str]:
        return dict(db.execute(
            "select subject, value from statements where predicate=? and subject like ? and value is not null",
            (predicate, prefix)))

    names = values("rdfs:label")
    texts = values(config["definition_property"])
    deprecated = set(values("owl:deprecated"))
    inchikeys = values(config["inchikey_property"])
    all_smiles = {k: v for k, v in values(config["smiles_property"]).items() if k not in deprecated}
    concrete = {k: v for k, v in all_smiles.items() if "*" not in v}
    release = [r[0] for r in db.execute("select value from statements where predicate='owl:versionInfo' and value is not null")]

    with Pool(config["workers"], initializer=_quiet) as pool:
        prepared = pool.map(_prepare, [(k, concrete[k], inchikeys.get(k, "")) for k in sorted(concrete)], chunksize=500)
    status = Counter(p[1] for p in prepared)
    mols = [p for p in prepared if p[2] is not None]
    ids = [m[0] for m in mols]
    index = {k: i for i, k in enumerate(ids)}

    parents, members = defaultdict(set), defaultdict(list)
    for s, o in db.execute("select subject, object from entailed_edge where predicate=? and subject like ? and object like ?",
                           (config["is_a"], prefix, prefix)):
        if s != o:
            parents[s].add(o)
            if s in index:
                members[o].append(index[s])
    direct = defaultdict(list)
    for s, o in db.execute("select subject, object from edge where predicate=? and subject like ? and object like ?",
                           (config["is_a"], prefix, prefix)):
        direct[s].append(o)

    group_codes = {g: i for i, g in enumerate(sorted({m[4] for m in mols}))}
    labels = {
        "ids": ids,
        "names": names,
        "texts": texts,
        "keys": [m[3] for m in mols],
        "group": np.array([group_codes[m[4]] for m in mols], dtype=np.int64),
        "group_rank": np.array([split_rank(config["seed"], g) for g in sorted(group_codes)], dtype=np.int64),
        "members": {c: np.array(sorted(v), dtype=np.int64) for c, v in members.items()},
        "direct_parents": dict(direct),
    }
    (out / "labels.pkl").write_bytes(pickle.dumps(labels))
    n = config["shards"]
    for shard in range(n):
        rows = [(i, mols[i][2], mols[i][3]) for i in range(shard, len(mols), n)]
        (out / f"mols-{shard}.pkl").write_bytes(pickle.dumps(rows))

    registry = GroupingRegistry.from_directory(ROOT / config["definitions_dir"])
    merged = sorted(c for c in registry.classes() if c.startswith(config["label_prefix"] + ":"))
    eligible = sorted(
        c for c, m in members.items()
        if config["root_class"] in parents[c] and c not in registry.definitions and c not in deprecated
        and c not in concrete and len(m) >= config["sample_min_members"])
    sample = sorted(random.Random(config["seed"]).sample(eligible, config["sample_size"]))
    with open(HERE / "targets.tsv", "w") as fh:
        fh.write("class_id\tname\tset\tmembers\n")
        for kind, classes in (("merged", merged), ("sample", sample)):
            for c in classes:
                fh.write(f"{c}\t{names.get(c, '')}\t{kind}\t{len(members[c])}\n")
    stats = {
        "chebi_release": release, "concrete_structures": len(concrete), "structures_used": len(mols),
        "structure_status": dict(status), "structure_groups": len(group_codes),
        "merged_classes": len(merged), "eligible_undefined_classes": len(eligible), "sampled_classes": len(sample),
    }
    (HERE / "prepare_stats.yaml").write_text(yaml.safe_dump(stats, sort_keys=False))
    print(yaml.safe_dump(stats, sort_keys=False))


if __name__ == "__main__":
    app()
