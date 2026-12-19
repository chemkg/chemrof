"""The existing knowledge a new entry is checked and placed against.

A :class:`ReferenceSet` holds known molecules (id, name, stars, SMILES, InChIKey,
charge), the ``is_a`` graph over molecules and classes, and names for every id.
It answers three questions for ``chemrof add``: is this structure already known
(by full InChIKey or by its first block), which known molecules are most similar
(Morgan fingerprint), and what are an id's ancestors.

>>> ref = ReferenceSet.from_records(
...     molecules=[
...         {"id": "X:1", "name": "L-alanine", "stars": 3, "smiles": "C[C@H](N)C(=O)O",
...          "inchikey": "QNAYBMKLOCPYGJ-REOHCLBHSA-N", "charge": 0},
...         {"id": "X:2", "name": "alanine", "stars": 3, "smiles": "CC(N)C(=O)O",
...          "inchikey": "QNAYBMKLOCPYGJ-UHFFFAOYSA-N", "charge": 0},
...     ],
...     names={"X:9": "alpha-amino acid"},
...     is_a=[("X:1", "X:2"), ("X:2", "X:9")],
... )
>>> ref.by_key("QNAYBMKLOCPYGJ-REOHCLBHSA-N")
['X:1']
>>> sorted(ref.by_first_block("QNAYBMKLOCPYGJ"))
['X:1', 'X:2']
>>> sorted(ref.ancestors("X:1"))
['X:2', 'X:9']
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Optional

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import rdFingerprintGenerator

_TAG = re.compile(r"<[^>]+>")
#: ChEBI relation_type ids
IS_A = "5"


def plain_name(name: Optional[str]) -> str:
    """ChEBI names carry HTML markup; strip it.

    >>> plain_name("<small>L</small>-thiocystine")
    'L-thiocystine'
    """
    return _TAG.sub("", name or "")


def _rdkit_smiles(smiles: Optional[str], molfile: Optional[str]) -> Optional[str]:
    """ChEBI's SMILES if RDKit reads it, else SMILES written from ChEBI's molfile.

    Some ChEBI SMILES (aromatic pyridones and pyrimidinediones drawn without
    ``[nH]``) cannot be kekulised; the molfile can.

    >>> _rdkit_smiles("CCO", None)
    'CCO'
    >>> _rdkit_smiles("O=c1ccnc2ccccc12", Chem.MolToMolBlock(Chem.MolFromSmiles("O=c1cc[nH]c2ccccc12")))
    'O=c1cc[nH]c2ccccc12'
    """
    RDLogger.DisableLog("rdApp.*")
    if isinstance(smiles, str) and ("*" in smiles or Chem.MolFromSmiles(smiles) is not None):
        return smiles
    mol = Chem.MolFromMolBlock(molfile) if isinstance(molfile, str) else None
    return Chem.MolToSmiles(mol) if mol is not None else smiles


@dataclass
class Neighbour:
    id: str
    name: str
    similarity: float
    parents: list[str]


@dataclass
class ReferenceSet:
    molecules: pd.DataFrame
    names: dict[str, str]
    parents: dict[str, set[str]]
    _by_key: dict[str, list[str]] = field(default_factory=dict)
    _by_block: dict[str, list[str]] = field(default_factory=dict)
    _fp_cache: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        for mid, key in zip(self.molecules.id, self.molecules.inchikey):
            if isinstance(key, str) and key:
                self._by_key.setdefault(key, []).append(mid)
                self._by_block.setdefault(key.split("-")[0], []).append(mid)

    @classmethod
    def from_records(cls, molecules: list[dict], names: dict[str, str], is_a: Iterable[tuple[str, str]]) -> "ReferenceSet":
        """Build from plain records (used in tests and doctests)."""
        df = pd.DataFrame(molecules, columns=["id", "name", "stars", "smiles", "inchikey", "charge"])
        df["fragments"] = df.smiles.str.count(r"\.") + 1
        parents: dict[str, set[str]] = defaultdict(set)
        for child, parent in is_a:
            parents[child].add(parent)
        all_names = {**names, **dict(zip(df.id, df.name))}
        return cls(df, all_names, dict(parents))

    @classmethod
    def from_chebi_flat_files(cls, directory: Path, exclude: Iterable[str] = ()) -> "ReferenceSet":
        """Load a ChEBI flat-file release (compounds, structures, chemical_data, relation).

        *exclude* lists ChEBI ids (``CHEBI:n`` or ``n``) left out entirely: as
        molecules, as names, and from both ends of every ``is_a`` edge.
        Deprecated entries are dropped.
        """
        directory = Path(directory)
        drop = {str(e).removeprefix("CHEBI:") for e in exclude}

        def read(name: str, **kw) -> pd.DataFrame:
            return pd.read_csv(directory / f"{name}.tsv.gz", sep="\t", dtype=str, **kw)

        comp = read("compounds", usecols=["id", "name", "status_id", "stars"])
        comp = comp[(comp.status_id != "7") & ~comp.id.isin(drop)]
        st = read("structures", usecols=["compound_id", "molfile", "smiles", "standard_inchi_key",
                                         "default_structure"])
        st = st[st.default_structure.str.lower().isin(["t", "true"])].drop_duplicates("compound_id")
        st["smiles"] = [_rdkit_smiles(smi, mf) for smi, mf in zip(st.smiles, st.molfile)]
        chem = read("chemical_data", usecols=["compound_id", "charge"]).drop_duplicates("compound_id")
        mols = comp.merge(st, left_on="id", right_on="compound_id").merge(chem, on="compound_id", how="left")
        mols = mols[mols.smiles.notna() & ~mols.smiles.str.contains("*", regex=False, na=False)]
        molecules = pd.DataFrame({
            "id": "CHEBI:" + mols.id,
            "name": mols.name.map(plain_name),
            "stars": pd.to_numeric(mols.stars, errors="coerce").fillna(0).astype(int),
            "smiles": mols.smiles,
            "inchikey": mols.standard_inchi_key.fillna(""),
            "charge": pd.to_numeric(mols.charge, errors="coerce").fillna(0).astype(int),
            "fragments": mols.smiles.str.count(r"\.") + 1,
        }).reset_index(drop=True)
        names = {f"CHEBI:{i}": plain_name(n) for i, n in zip(comp.id, comp.name)}
        rel = read("relation", usecols=["relation_type_id", "init_id", "final_id", "status_id"])
        rel = rel[(rel.relation_type_id == IS_A) & ~rel.init_id.isin(drop) & ~rel.final_id.isin(drop)]
        parents: dict[str, set[str]] = defaultdict(set)
        for c, p in zip(rel.init_id, rel.final_id):
            parents[f"CHEBI:{c}"].add(f"CHEBI:{p}")
        return cls(molecules, names, dict(parents))

    # -- lookups ---------------------------------------------------------------

    def name(self, mid: str) -> str:
        return self.names.get(mid, mid)

    def by_key(self, inchikey: str) -> list[str]:
        return list(self._by_key.get(inchikey, []))

    def by_first_block(self, block: str) -> list[str]:
        return list(self._by_block.get(block, []))

    def molecule(self, mid: str) -> dict:
        row = self.molecules[self.molecules.id == mid]
        return row.iloc[0].to_dict() if len(row) else {}

    def ancestors(self, mid: str) -> set[str]:
        seen: set[str] = set()
        stack = [mid]
        while stack:
            for p in self.parents.get(stack.pop(), ()):
                if p not in seen:
                    seen.add(p)
                    stack.append(p)
        return seen

    def most_specific(self, ids: Iterable[str]) -> list[str]:
        """Drop every id that is an ancestor of another in *ids*.

        >>> ref = ReferenceSet.from_records([], {}, [("a", "b"), ("b", "c")])
        >>> ref.most_specific(["a", "c", "d"])
        ['a', 'd']
        """
        ids = list(dict.fromkeys(ids))
        implied = set().union(*(self.ancestors(i) for i in ids)) if ids else set()
        return [i for i in ids if i not in implied]

    # -- similarity ------------------------------------------------------------

    def _fingerprints(self, radius: int, n_bits: int, min_stars: int):
        key = (radius, n_bits, min_stars)
        if key not in self._fp_cache:
            RDLogger.DisableLog("rdApp.*")
            gen = rdFingerprintGenerator.GetMorganGenerator(radius=radius, fpSize=n_bits)
            rows, fps = [], []
            for i, (smi, stars) in enumerate(zip(self.molecules.smiles, self.molecules.stars)):
                if stars < min_stars:
                    continue
                mol = Chem.MolFromSmiles(smi)
                if mol is None:
                    continue
                rows.append(i)
                fps.append(gen.GetFingerprint(mol))
            self._fp_cache[key] = (gen, np.array(rows), fps)
        return self._fp_cache[key]

    def neighbours(self, mol: Chem.Mol, k: int, min_similarity: float, radius: int = 2,
                   n_bits: int = 2048, min_stars: int = 3,
                   charge_sign: Optional[int] = None, fragments: Optional[int] = None,
                   exclude_keys: Iterable[str] = ()) -> list[Neighbour]:
        """The *k* most similar reference molecules at or above *min_similarity*.

        With *charge_sign* set, only molecules whose net charge has that sign
        (-1, 0, 1) are returned; with *fragments* set, only molecules with that
        many disconnected fragments. Molecules whose InChIKey is in
        *exclude_keys* are skipped.
        """
        gen, rows, fps = self._fingerprints(radius, n_bits, min_stars)
        sims = np.array(DataStructs.BulkTanimotoSimilarity(gen.GetFingerprint(mol), fps))
        skip = set(exclude_keys)
        out: list[Neighbour] = []
        for j in np.argsort(-sims):
            if sims[j] < min_similarity or len(out) >= k:
                break
            row = self.molecules.iloc[rows[j]]
            if row.inchikey in skip:
                continue
            if charge_sign is not None and int(np.sign(row.charge)) != charge_sign:
                continue
            if fragments is not None and row.fragments != fragments:
                continue
            out.append(Neighbour(row.id, row["name"], round(float(sims[j]), 3),
                                 sorted(self.parents.get(row.id, ()))))
        return out
