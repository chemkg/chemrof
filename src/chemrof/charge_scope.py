"""The charge forms of a molecule, and which of them a grouping class covers.

ChEBI keeps the protonation states of a compound apart: a class named for a neutral compound does not
hold its carboxylates or ammoniums, and an ion class does not hold the neutral compound. Ions that no
proton transfer can neutralise (quaternary ammoniums, flavyliums) have no neutral entry to stand for
them, and ChEBI often files them under the structural class. What a class covers is a reading of
ChEBI, so it is recorded per class with its evidence in ``src/data/charge_scope/``. The definitions
are checked against that record.

A molecule has exactly one charge form:

>>> [charge_form(Chem.MolFromSmiles(s)) for s in ("CC(=O)O", "CC(=O)[O-]", "C[NH3+]", "[NH3+]CC(=O)[O-]", "C[N+](C)(C)C", "CC(=O)[O-].[Na+]")]
['NEUTRAL', 'ANION', 'CATION', 'ZWITTERION', 'PERMANENT_ION', 'MULTI_COMPONENT']

A betaine, a nitro group and an N-oxide have opposite charges but no uncharged tautomer, so they are
the neutral compound, not a zwitterion:

>>> [charge_form(Chem.MolFromSmiles(s)) for s in ("C[N+](C)(C)CC(=O)[O-]", "C[N+](=O)[O-]", "C[N+](C)(C)[O-]")]
['NEUTRAL', 'NEUTRAL', 'NEUTRAL']
"""

from __future__ import annotations

import csv
from functools import lru_cache
from pathlib import Path
from typing import Iterable

import yaml
from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize

#: Kinds of entity with several components.
COMPOSITIONS = ("SALT", "PERMANENT_ION_SALT", "SOLVATE", "MIXTURE", "DETACHED_PROTON")
SOLVENTS = frozenset(Chem.CanonSmiles(s) for s in (
    "O", "[2H]O[2H]", "CO", "CCO", "CC(C)O", "CC(C)=O", "CS(C)=O", "CC#N", "ClCCl", "CN(C)C=O", "CCOC(C)=O", "c1ccccc1", "Cc1ccccc1"))
STRONG_ACID = "[$([F,Cl,Br,I;H1;D0]),$([OX2H1][SX4](=O)(=O)),$([OX2H1][N+](=O)[O-]),$([OX2H1][Cl])]"
WEAK_ACID = "[$([OX2H1][CX3]=O),$([OX2H1]P=O)]"
#: A nitrogen that can take up a proton. The charge of a nitro or nitrone nitrogen rules it out.
BASE = "[$([NX3;+0;!$(N[#6]=[O,S]);!$(N[#16,#15]=O)]),$([NX2]=[#6]),$([nX2])]"
#: Groups that only a strong acid protonates: the oxygen of an N-oxide or a carboxylate, and a sulfilimine nitrogen.
WEAK_BASE = "[$([O-][NX4+]),$([O-][n+]),$([O-][#6]=O),$([NX2]=[#16;!$(*=O)])]"

#: Elements that can hold a delocalised positive charge with a complete octet.
CHARGE_CARRIERS = frozenset({7, 8, 16, 34})

CHARGE_FORMS = ("NEUTRAL", "ZWITTERION", "ANION", "CATION", "PERMANENT_ION", "MULTI_COMPONENT")


@lru_cache(maxsize=1)
def _uncharger() -> rdMolStandardize.Uncharger:
    return rdMolStandardize.Uncharger()


def _conjugated_cations(mol: Chem.Mol) -> list[int]:
    """Atoms of a Kekulé structure whose positive charge can move: N, O, S or Se with one double bond, not in a dipole such as a nitro group."""
    return [a.GetIdx() for a in mol.GetAtoms() if a.GetFormalCharge() == 1 and a.GetAtomicNum() in CHARGE_CARRIERS
            and sum(b.GetBondType() == Chem.BondType.DOUBLE for b in a.GetBonds()) == 1
            and not any(n.GetFormalCharge() < 0 for n in a.GetNeighbors())]


def _charge_paths(mol: Chem.Mol, site: int) -> dict[int, tuple[int, ...]]:
    """Where else the charge at *site* can sit with every octet complete, and the atoms its double bonds shift along.

    The path alternates double and single bonds and ends at a lone pair. Which Kekulé structure is given does not matter:
    two structures that differ in where the charge sits always differ by such a path.
    """
    paths: dict[int, tuple[int, ...]] = {}
    stack = [(site,)]
    while stack:
        path = stack.pop()
        for bond in mol.GetAtomWithIdx(path[-1]).GetBonds():
            x = bond.GetOtherAtom(mol.GetAtomWithIdx(path[-1]))
            if bond.GetBondType() != Chem.BondType.DOUBLE or x.GetIdx() in path:
                continue
            for b in x.GetBonds():
                y = b.GetOtherAtom(x)
                if b.GetBondType() != Chem.BondType.SINGLE or y.GetIdx() in path:
                    continue
                longer = (*path, x.GetIdx(), y.GetIdx())
                orders = [c.GetBondType() for c in y.GetBonds()]
                if orders.count(Chem.BondType.DOUBLE) == 1:
                    stack.append(longer)
                elif set(orders) == {Chem.BondType.SINGLE} and y.GetAtomicNum() in CHARGE_CARRIERS and y.GetFormalCharge() == 0:
                    paths.setdefault(y.GetIdx(), longer)
    return paths


def _shift_charge(kekule: Chem.Mol, path: tuple[int, ...]) -> Chem.Mol:
    """The resonance form with the charge moved from the first atom of *path* to the last."""
    out = Chem.RWMol(kekule)
    for i, (a, b) in enumerate(zip(path, path[1:])):
        out.GetBondBetweenAtoms(a, b).SetBondType(Chem.BondType.DOUBLE if i % 2 else Chem.BondType.SINGLE)
    for idx, charge in ((path[0], 0), (path[-1], 1)):
        atom = out.GetAtomWithIdx(idx)
        atom.SetNumExplicitHs(atom.GetTotalNumHs())
        atom.SetNoImplicit(True)
        atom.SetFormalCharge(charge)
    Chem.SanitizeMol(out)
    return out.GetMol()


def resonance_forms(mol: Chem.Mol) -> list[Chem.Mol]:
    """The other ways to draw *mol* with one delocalised positive charge moved and every octet complete.

    >>> [Chem.MolToSmiles(m) for m in resonance_forms(Chem.MolFromSmiles("CN(C)c1cc[nH+]cc1"))]
    ['C[N+](C)=c1cc[nH]cc1']
    """
    kekule = Chem.Mol(mol)
    Chem.Kekulize(kekule, clearAromaticFlags=True)
    return [_shift_charge(kekule, path) for site in _conjugated_cations(kekule) for path in _charge_paths(kekule, site).values()]


def intact_aromatic_rings(mol: Chem.Mol) -> int:
    """Aromatic rings that are not quinoid: no double bond leaves the ring, and a six-membered ring has three of its own.

    >>> [intact_aromatic_rings(Chem.MolFromSmiles(s)) for s in ("c1ccc2ncccc2c1", "O=c1cc[nH]cc1", "c1cc[nH]c1")]
    [2, 0, 1]
    """
    def intact(ring: tuple[int, ...]) -> bool:
        atoms = [mol.GetAtomWithIdx(i) for i in ring]
        return all(a.GetIsAromatic() for a in atoms) and not any(
            b.GetBondType() == Chem.BondType.DOUBLE and b.GetOtherAtomIdx(a.GetIdx()) not in ring for a in atoms for b in a.GetBonds()
        ) and not (len(ring) == 6 and any(a.GetAtomicNum() in CHARGE_CARRIERS and a.GetFormalCharge() == 0 and a.GetTotalDegree() + (a.GetAtomicNum() != 7) == 3 for a in atoms))
    return sum(intact(r) for r in mol.GetRingInfo().AtomRings())


def _skeleton_ranks(mol: Chem.Mol) -> list[int]:
    """Atom ranks that ignore bond orders and charges, so they are the same for every resonance form. Equivalent atoms share one."""
    out = Chem.RWMol(mol)
    for atom in out.GetAtoms():
        atom.SetNumExplicitHs(atom.GetTotalNumHs())
        atom.SetNoImplicit(True)
        atom.SetFormalCharge(0)
        atom.SetIsAromatic(False)
    for bond in out.GetBonds():
        bond.SetBondType(Chem.BondType.SINGLE)
        bond.SetIsAromatic(False)
    out.UpdatePropertyCache(strict=False)
    Chem.FastFindRings(out)
    return list(Chem.CanonicalRankAtoms(out, breakTies=False, includeChirality=False))


def principal_form(mol: Chem.Mol) -> Chem.Mol:
    """*mol* with each delocalised positive charge drawn in one place, however it was drawn before.

    Of the resonance forms with complete octets, the one with most intact aromatic rings is taken, and among equals one
    with the charge on an atom that has a hydrogen, then one with it on nitrogen. Atoms keep their order. Rhodamine 110, drawn as an iminium or an oxonium:

    >>> [Chem.MolToSmiles(principal_form(Chem.MolFromSmiles(s))) for s in ("[NH2+]=c1ccc2cc3ccc(N)cc3oc-2c1", "Nc1ccc2cc3ccc(N)cc3[o+]c2c1")]
    ['Nc1ccc2cc3ccc(N)cc3[o+]c2c1', 'Nc1ccc2cc3ccc(N)cc3[o+]c2c1']
    """
    if not any(a.GetFormalCharge() > 0 and any(b.GetBondType() in (Chem.BondType.DOUBLE, Chem.BondType.AROMATIC) for b in a.GetBonds()) for a in mol.GetAtoms()):
        return mol
    kekule = Chem.Mol(mol)
    Chem.Kekulize(kekule, clearAromaticFlags=True)
    out, ranks = mol, _skeleton_ranks(mol)
    for site in _conjugated_cations(kekule):
        if kekule.GetAtomWithIdx(site).GetFormalCharge() != 1:
            continue
        paths = {site: (site,), **_charge_paths(kekule, site)}
        forms = {i: _shift_charge(kekule, p) if len(p) > 1 else out for i, p in paths.items()}
        def preference(i: int) -> tuple:
            atom = forms[i].GetAtomWithIdx(i)
            hydrogens = atom.GetTotalNumHs()
            return intact_aromatic_rings(forms[i]), hydrogens > 0, atom.GetAtomicNum() == 7, hydrogens, ranks[i], Chem.MolToSmiles(forms[i])

        best = max(forms, key=preference)
        out = forms[best]
        kekule = Chem.Mol(out)
        Chem.Kekulize(kekule, clearAromaticFlags=True)
    return out


def neutral_parent(mol: Chem.Mol) -> Chem.Mol:
    """Neutralise *mol* by adding or removing protons where possible.

    >>> Chem.MolToSmiles(neutral_parent(Chem.MolFromSmiles("[NH3+]CC(=O)[O-]")))
    'NCC(=O)O'

    A delocalised charge is read from the :func:`principal_form`, so the result does not depend on the resonance form drawn:

    >>> [Chem.MolToSmiles(neutral_parent(Chem.MolFromSmiles(s))) for s in ("CN(C)c1cc[nH+]cc1", "C[N+](C)=c1cc[nH]cc1")]
    ['CN(C)c1ccncc1', 'CN(C)c1ccncc1']
    """
    return _uncharger().uncharge(Chem.Mol(principal_form(mol)))


def same_protons(mol: Chem.Mol, parent: Chem.Mol) -> bool:
    """Whether *parent*, the :func:`neutral_parent` of *mol*, has its hydrogens where *mol* has them.

    >>> [same_protons(m, neutral_parent(m)) for m in map(Chem.MolFromSmiles, ("C[N+](C)(C)CC(=O)[O-]", "[NH3+]CC(=O)[O-]"))]
    [True, False]
    """
    return all(a.GetTotalNumHs() == b.GetTotalNumHs() for a, b in zip(mol.GetAtoms(), parent.GetAtoms()))


def charge_form(mol: Chem.Mol) -> str:
    """One of :data:`CHARGE_FORMS`.

    ANION and CATION are ions made by losing or gaining protons. PERMANENT_ION is an ion whose
    protonation sites are all in their neutral state already. A delocalised cation is permanent when its charge
    has no hydrogen beside it in the form with most intact aromatic rings (:func:`principal_form`). So a
    hydroxyflavylium is permanent, although losing its proton gives a neutral quinoid compound, and a
    protonated aminopyridine is not. The verdict is the same for every resonance form.

    >>> charge_form(Chem.MolFromSmiles("C[N+](C)(C)CC(=O)O"))  # drawn with its acid group protonated
    'PERMANENT_ION'
    >>> [charge_form(Chem.MolFromSmiles(s)) for s in ("Oc1ccc2ccc(-c3ccccc3)[o+]c2c1", "[OH+]=c1ccc2ccc(-c3ccccc3)oc-2c1")]
    ['PERMANENT_ION', 'PERMANENT_ION']
    """
    if len(Chem.GetMolFrags(mol)) > 1:
        return "MULTI_COMPONENT"
    charge = Chem.GetFormalCharge(mol)
    if not any(a.GetFormalCharge() for a in mol.GetAtoms()):
        return "NEUTRAL"
    parent = neutral_parent(mol)
    unchanged = same_protons(mol, parent)
    if charge == 0:
        return "NEUTRAL" if unchanged else "ZWITTERION"
    if unchanged:
        return "PERMANENT_ION"
    return "ANION" if charge < 0 else "CATION"


@lru_cache(maxsize=None)
def _query(smarts: str) -> Chem.Mol:
    return Chem.MolFromSmarts(smarts)


def composition(mol: Chem.Mol) -> str:
    """The kind of an entity with several components, one of :data:`COMPOSITIONS`.

    A salt has an ion and its counter-ion, or an acid and a base drawn uncharged; it may be hydrated as well.
    PERMANENT_ION_SALT is a salt of an organic ion, positive or negative, that no proton transfer neutralises. A solvate is a compound with
    a solvent, usually water. DETACHED_PROTON is one compound whose proton is drawn apart. Anything else is a mixture.

    >>> [composition(Chem.MolFromSmiles(s)) for s in ("CC(=O)[O-].[Na+]", "CCN.Cl", "C[N+](C)(C)C.[Cl-]", "Oc1ccccc1.O", "CCCCC.c1ccncc1", "CC(=O)[O-].[H+]")]
    ['SALT', 'SALT', 'PERMANENT_ION_SALT', 'SOLVATE', 'MIXTURE', 'DETACHED_PROTON']

    An acid makes a salt only with something it can protonate:

    >>> [composition(Chem.MolFromSmiles(s)) for s in ("CC(=O)O.Cl", "O=[N+]([O-])c1ccccc1.Cl", "C[N+](C)(C)[O-].Cl", "C#C[B-](C#C)(C#C)C#C.[K+]")]
    ['MIXTURE', 'MIXTURE', 'SALT', 'PERMANENT_ION_SALT']
    """
    parts = Chem.GetMolFrags(mol, asMols=True)
    protons = [p for p in parts if p.GetNumAtoms() == 1 and p.GetAtomWithIdx(0).GetAtomicNum() == 1]
    rest = [p for p in parts if p not in protons]
    if protons and len(rest) == 1:
        return "DETACHED_PROTON"
    solute = {Chem.MolToSmiles(p): p for p in rest if Chem.MolToSmiles(p) not in SOLVENTS}
    has = lambda smarts: any(p.HasSubstructMatch(_query(smarts)) for p in solute.values())  # noqa: E731
    charged = bool(protons) or any(Chem.GetFormalCharge(p) for p in rest)
    if charged or (len(solute) > 1 and ((has(BASE) and (has(STRONG_ACID) or has(WEAK_ACID))) or (has(STRONG_ACID) and has(WEAK_BASE)))):
        permanent = any(any(a.GetAtomicNum() == 6 for a in p.GetAtoms()) and Chem.GetFormalCharge(neutral_parent(p)) != 0 for p in solute.values())
        return "PERMANENT_ION_SALT" if permanent else "SALT"
    return "SOLVATE" if len(solute) == 1 and len(solute) < len(rest) and sum(Chem.MolToSmiles(p) not in SOLVENTS for p in rest) == 1 else "MIXTURE"


def entity_form(mol: Chem.Mol) -> str:
    """The charge form of a single molecule, or the composition of an entity with several components."""
    form = charge_form(mol)
    return composition(mol) if form == "MULTI_COMPONENT" else form


# -- the recorded scopes ---------------------------------------------------------------------

SCHEMA_PATH = Path(__file__).resolve().parent / "schema" / "charge_scope.yaml"
DEFAULT_SCOPES = Path("src/data/charge_scope/chebi.tsv")
DEFAULT_SALTS = Path("src/data/charge_scope/salts.tsv")
CHARGE, SALTS = "ChargeScope", "SaltScope"

#: The column of the salt record that decides each composition.
SALT_COLUMNS = {"SALT": "salts", "PERMANENT_ION_SALT": "permanent_ion_salts", "SOLVATE": "solvates", "MIXTURE": "mixtures", "DETACHED_PROTON": "mixtures"}


def columns(cls: str = CHARGE) -> list[str]:
    """
    >>> columns()[:3], columns("SaltScope")[2]
    (['class_id', 'class_label', 'scope'], 'salts')
    """
    return list(yaml.safe_load(SCHEMA_PATH.read_text())["classes"][cls]["slots"])


def read_records(path: Path) -> dict[str, dict]:
    """The rows of a charge or salt record, by class. Empty cells are dropped."""
    with open(path, newline="") as fh:
        return {r["class_id"]: {k: v for k, v in r.items() if v} for r in csv.DictReader(fh, delimiter="\t")}


def read_scopes(path: Path = DEFAULT_SCOPES, salts: Path = DEFAULT_SALTS) -> dict[str, dict]:
    """What each class covers: its charge scope, with the four decisions of its salt scope added."""
    decisions = read_records(salts)
    return {c: {**r, **{k: decisions[c][k] for k in dict.fromkeys(SALT_COLUMNS.values())}} for c, r in read_records(path).items()}


def recorded_reading(record: dict) -> dict[str, str]:
    """The second reader's answers in a charge or salt record, by column.

    >>> recorded_reading({"second_reading": "NEUTRAL; permanent ions YES; zwitterions NO", "second_reading_reason": "why"})
    {'scope': 'NEUTRAL', 'permanent_ions': 'YES', 'zwitterions': 'NO', 'reason': 'why'}
    """
    out = {}
    for part in record["second_reading"].split("; "):
        name, _, answer = part.rpartition(" ")
        out[name.replace(" ", "_") or "scope"] = answer
    return {**out, "reason": record["second_reading_reason"]}


def write_records(path: Path, rows: Iterable[dict], cls: str = CHARGE) -> None:
    """Write a charge or salt record as TSV, sorted by class."""
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns(cls), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: r["class_id"]))


def covers(scope: dict, form: str, charge: int) -> bool:
    """Whether a class with this scope covers an entity of the given form (:func:`entity_form`) and net charge.

    >>> neutral = {"scope": "NEUTRAL", "permanent_ions": "INCLUDED", "zwitterions": "EXCLUDED",
    ...            "salts": "EXCLUDED", "permanent_ion_salts": "INCLUDED", "solvates": "EXCLUDED", "mixtures": "EXCLUDED"}
    >>> [covers(neutral, *x) for x in (("NEUTRAL", 0), ("ANION", -1), ("PERMANENT_ION", 1), ("ZWITTERION", 0), ("SALT", 0), ("PERMANENT_ION_SALT", 0))]
    [True, False, True, False, False, True]
    >>> covers({"scope": "ANION"}, "ANION", -2), covers({"scope": "ANION"}, "ZWITTERION", 0)
    (True, False)
    """
    if form in SALT_COLUMNS:
        return scope[SALT_COLUMNS[form]] == "INCLUDED"
    kind = scope["scope"]
    if kind == "NEUTRAL":
        option = {"PERMANENT_ION": "permanent_ions", "ZWITTERION": "zwitterions"}.get(form)
        return form == "NEUTRAL" or (option is not None and scope[option] == "INCLUDED")
    return {"EITHER": True, "SALT": False, "ANION": charge < 0, "CATION": charge > 0, "ZWITTERION": form == "ZWITTERION"}[kind]


def validate_records(rows: Iterable[dict], cls: str = CHARGE) -> list[str]:
    """Problems found by the schema in charge or salt records."""
    from linkml.validator import Validator
    from linkml.validator.plugins import JsonschemaValidationPlugin

    validator = Validator(str(SCHEMA_PATH), validation_plugins=[JsonschemaValidationPlugin(closed=True)])
    return [r.message for r in validator.validate({"scopes": list(rows)}, f"{cls}Collection").results]
