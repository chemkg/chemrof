"""Score grouping definitions against ChEBI's classification. Do not edit during a run.

For each target class the positives are the ChEBI members with a concrete structure and
the negatives are **all** other ChEBI structures, so precision is not estimated from a
sample. Members and non-members are split separately into a training and a held-out half,
by structure group: stereoisomers and charge states of one compound fall on the same side.

    uv run python autoresearch/evaluate.py out.tsv

With ``--reviewed`` it also scores against the reviewed labels (``chemrof.reviewed_labels``)
and reports both scores for each class, for all entries and by ChEBI star rating. Reviewed labels
are a stratified sample from both sides of the split, so the ChEBI score beside them covers both too.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import os
import pickle
import sqlite3
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import cached_property, lru_cache
from pathlib import Path

import numpy as np
import typer
import yaml
from rdkit import Chem, RDLogger

from chemrof.grouping.evaluate import GroupingRegistry, load_definitions, metaclass_of
from chemrof.grouping.predicates import PREDICATES, local_name
from chemrof.charge_scope import CHARGE_FORMS, COMPOSITIONS, covers, entity_form, principal_form, read_scopes
from chemrof.conventions import ConventionSettings
from chemrof.reviewed_labels import LabelPolicy, WeightedCounts, derive, judged_structures, read_answers, read_labels, weighted_counts
from prepare import HERE, ROOT, cache_dir, load_config

REFERENCES = ("genus", "counted_group", "conjugate_base_of", "conjugate_acid_of", "zwitterion_of", "component_in_class")
REFERENCE_SETS = ("intersection_of_classes", "union_of_classes")
NOT_LOGIC = ("name", "description", "classification_examples", "comments", "aliases", "see_also")
PROTONATION = ("AcidAnionGroupingClass", "BaseCationGroupingClass", "ZwitterionGroupingClass")
CHARGE_CONSTRAINTS = ("chemrof:elemental_charge", "chemrof:component_count", "chemrof:is_neutral_form", "chemrof:is_neutral_form_or_permanent_ion")
SEVERAL = "chemrof:MultiComponentEntity"
app = typer.Typer(add_completion=False)
RDLogger.DisableLog("rdApp.*")


# -- definitions ---------------------------------------------------------------------------

def references(definition: dict) -> set[str]:
    """Classes and counted groups a definition refers to directly.

    >>> sorted(references({"genus": "a", "differentiae": [{"counted_group": "b"}, {"on_property": "p"}]}))
    ['a', 'b']
    """
    out = {definition[k] for k in REFERENCES if definition.get(k)}
    for k in REFERENCE_SETS:
        out |= set(definition.get(k, []))
    for d in definition.get("differentiae", []):
        out |= references(d)
    return out


def closure(class_id: str, definitions: dict[str, dict]) -> set[str]:
    """*class_id* and every defined class its verdict depends on."""
    seen, stack = set(), [class_id]
    while stack:
        c = stack.pop()
        if c in definitions and c not in seen:
            seen.add(c)
            stack.extend(references(definitions[c]))
    return seen


def predicates_used(definition: dict) -> set[str]:
    """Library predicates a definition's own differentiae name."""
    named = [d["on_property"] for d in [definition, *definition.get("differentiae", [])] if d.get("on_property")]
    return {local_name(p) for p in named if local_name(p) in PREDICATES}


def tier(definition: dict | None) -> int | None:
    """1: data only. 2: a differentia uses the shared predicate library. 3: it uses free code.

    >>> tier({"type": "GroupingBySmarts", "smarts_string": "O", "genus": "a"}), tier(None)
    (1, None)
    """
    if definition is None:
        return None
    return max([1] + [PREDICATES[p].tier for p in predicates_used(definition)])


@lru_cache(maxsize=1)
def engine() -> str:
    """The code every verdict depends on, whichever definitions are in force."""
    return "".join((ROOT / "src/chemrof" / f).read_text() for f in ("charge_scope.py", "grouping/evaluate.py", "grouping/properties.py"))


def logic_hash(class_id: str, definitions: dict[str, dict], library: str) -> str:
    """A key for a class's verdicts: the logic it depends on, the code that evaluates it, and the library if it uses it."""
    used = sorted(closure(class_id, definitions))
    logic = [{k: v for k, v in definitions[c].items() if k not in NOT_LOGIC} for c in used]
    if any(predicates_used(definitions[c]) for c in used):
        logic.append(library)
    return hashlib.sha256(json.dumps([class_id, logic, engine()], sort_keys=True).encode()).hexdigest()[:24]


def without_charge(definitions: dict[str, dict]) -> dict[str, dict]:
    """The definitions with every condition on charge or number of components removed.

    >>> d = {"a": {"type": "GroupingByGenusAndDifferentiae", "differentiae": [{"on_property": "chemrof:elemental_charge", "max_value": 0}, {"counted_group": "g"}]}}
    >>> without_charge(d)["a"]["differentiae"]
    [{'counted_group': 'g'}]
    """
    always = {"on_property": "chemrof:component_count", "min_value": 1}
    out = {}
    for c, d in definitions.items():
        d = dict(d)
        if d.get("on_property") in CHARGE_CONSTRAINTS:
            d = {k: v for k, v in d.items() if k not in ("value", "value_datatype", "max_value")} | always
            d["type"] = "GroupingByGenusAndRangeRestriction"
        if "differentiae" in d:
            d["differentiae"] = [x for x in d["differentiae"] if x.get("on_property") not in CHARGE_CONSTRAINTS] or [always]
        out[c] = d
    return out


# -- worker processes ----------------------------------------------------------------------

_rows: list[tuple[int, Chem.Mol, str]] = []


def load_library(path: Path) -> None:
    """Make the predicates in the file at *path* the ones definitions are evaluated with."""
    spec = importlib.util.spec_from_file_location("candidate_predicates", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up
    spec.loader.exec_module(module)
    PREDICATES.clear()
    PREDICATES.update(module.PREDICATES)


def _load(directory: str, shards: list[int], nice: int, library: str) -> None:
    os.nice(nice)
    load_library(Path(library))
    for shard in shards:
        for i, binary, key in pickle.loads((Path(directory) / f"mols-{shard}.pkl").read_bytes()):
            mol = Chem.Mol(binary)
            if "+" in key:  # the stored molecules have implicit hydrogens and RDKit's aromaticity, but the charge as drawn
                mol = principal_form(mol)
                key = Chem.MolToSmiles(mol)
            _rows.append((i, mol, key))


def _members(definitions: list[dict], classes: list[str]) -> dict[str, list[int]]:
    """Row numbers of the molecules each class accepts, among this worker's molecules.

    The stored molecules are already in the evaluator's standard form, so the registry is
    entered just after the step that would compute it.
    """
    registry = GroupingRegistry(definitions)
    # verdicts of classes that use the predicate library are slow and shared by many others, so they outlive one class
    shared = {d["id"] for d in definitions if predicates_used(d)}
    out = {}
    for c in classes:
        out[c] = [i for i, mol, key in _rows if registry._member(c, mol, key)]
        for k in [k for k in registry._cache if k[0] not in shared]:
            del registry._cache[k]
    return out


# -- scoring -------------------------------------------------------------------------------

@dataclass(frozen=True)
class Score:
    """Agreement with ChEBI on one side of the split."""

    tp: int
    fp: int
    fn: int

    @property
    def precision(self) -> float:
        return self.tp / (self.tp + self.fp) if self.tp + self.fp else 0.0

    @property
    def recall(self) -> float:
        return self.tp / (self.tp + self.fn) if self.tp + self.fn else 0.0

    @property
    def f1(self) -> float:
        """
        >>> Score(8, 2, 2).f1, Score(0, 0, 5).f1
        (0.8, 0.0)
        """
        return 2 * self.tp / (2 * self.tp + self.fp + self.fn) if self.tp else 0.0


class Benchmark:
    """The prepared ChEBI data, and worker processes holding its molecules."""

    def __init__(self) -> None:
        self.config = load_config()
        self.cache = cache_dir(self.config)
        self.labels = pickle.loads((self.cache / "labels.pkl").read_bytes())
        self.ids: list[str] = self.labels["ids"]
        self.index = {k: i for i, k in enumerate(self.ids)}
        self.group: np.ndarray = self.labels["group"]
        self.definitions_dir = ROOT / self.config["definitions_dir"]
        self.library_path = ROOT / self.config["predicate_library"]
        self._pools: list[ProcessPoolExecutor] = []

    @cached_property
    def targets(self) -> list[dict]:
        with open(HERE / "targets.tsv") as fh:
            return list(csv.DictReader(fh, delimiter="\t"))

    @cached_property
    def stars(self) -> np.ndarray:
        """ChEBI's curation level of every molecule; 0 where it gives none."""
        db = sqlite3.connect(f"file:{Path(self.config['chebi_db']).expanduser()}?mode=ro", uri=True)
        out = np.zeros(len(self.ids), dtype=int)
        for subject, subset in db.execute("select subject, object from statements where predicate=?", (self.config["star_property"],)):
            if subject in self.index and subset in self.config["star_objects"]:
                out[self.index[subject]] = self.config["star_objects"][subset]
        return out

    @cached_property
    def charged(self) -> np.ndarray:
        """Molecules with a net charge or a zwitterion's opposite charges."""
        path = self.cache / f"entity_forms-{hashlib.sha256(engine().encode()).hexdigest()[:12]}.pkl"
        if not path.exists():
            path.write_bytes(pickle.dumps([entity_form(Chem.MolFromSmiles(k)) for k in self.labels["keys"]]))
        self.charge_forms = np.array(pickle.loads(path.read_bytes()))
        return np.isin(self.charge_forms, ["ANION", "CATION", "PERMANENT_ION", "ZWITTERION"])

    @cached_property
    def parts(self) -> np.ndarray:
        """Each entry as uncharged, charged or of several components: kinds that are sampled at different densities."""
        return np.where(self.charged, "charged", np.where(np.isin(self.charge_forms, COMPOSITIONS), "several", "uncharged"))

    @cached_property
    def net_charge(self) -> np.ndarray:
        return np.array([Chem.GetFormalCharge(Chem.MolFromSmiles(k)) for k in self.labels["keys"]])

    def star_mask(self, stars: tuple[int, ...] | None = None) -> np.ndarray:
        """Molecules with one of the given star ratings (default: those in the config)."""
        chosen = set(stars or self.config["stars"])
        if chosen == set(self.config["star_objects"].values()):
            return np.ones(len(self.ids), dtype=bool)  # no filter: unrated entries count too
        return np.isin(self.stars, list(chosen))

    def load(self) -> dict[str, dict]:
        """The definitions now in the working tree, by id."""
        return {d["id"]: d for d in load_definitions(self.definitions_dir)}

    def start(self) -> None:
        n = self.config["workers"]
        shards = [list(range(w, self.config["shards"], n)) for w in range(n)]
        self._pools = [
            ProcessPoolExecutor(1, initializer=_load, initargs=(str(self.cache), s, self.config["nice"], str(self.library_path)))
            for s in shards]

    def use_library(self, path: Path) -> None:
        """Evaluate with the predicate library at *path* from now on."""
        self.close()
        self.library_path = path
        load_library(path)

    def close(self) -> None:
        for pool in self._pools:
            pool.shutdown()
        self._pools = []

    def predict(self, definitions: dict[str, dict], classes: list[str]) -> dict[str, np.ndarray]:
        """A true/false vector over all molecules for each class; reuses stored vectors."""
        store = self.cache / "predictions"
        store.mkdir(exist_ok=True)
        library = self.library_path.read_text()
        paths = {c: store / f"{logic_hash(c, definitions, library)}.npy" for c in classes}
        todo = [c for c in classes if not paths[c].exists()]
        if todo:
            if not self._pools:
                self.start()
            needed = [definitions[c] for c in sorted(set().union(*(closure(c, definitions) for c in todo)))]
            vectors = {c: np.zeros(len(self.ids), dtype=bool) for c in todo}
            for part in [p.submit(_members, needed, todo) for p in self._pools]:
                for c, rows in part.result().items():
                    vectors[c][rows] = True
            for c in todo:
                np.save(paths[c], np.packbits(vectors[c]))
        return {c: np.unpackbits(np.load(p), count=len(self.ids)).astype(bool) for c, p in paths.items()}

    @lru_cache(maxsize=None)
    def members(self, class_id: str) -> np.ndarray:
        """ChEBI's members of a class, as a true/false vector."""
        out = np.zeros(len(self.ids), dtype=bool)
        out[self.labels["members"].get(class_id, [])] = True
        return out

    @lru_cache(maxsize=None)
    def heldout(self, class_id: str) -> np.ndarray:
        """Which molecules are held out for a class. Fixed by the seed; does not depend on definitions."""
        groups = np.zeros(len(self.labels["group_rank"]), dtype=bool)
        groups[self.group[self.members(class_id)]] = True
        held = np.zeros_like(groups)
        fraction = self.config["heldout_fraction"]
        for side in (np.flatnonzero(groups), np.flatnonzero(~groups)):
            order = side[np.argsort(self.labels["group_rank"][side], kind="stable")]
            steps = np.floor(np.arange(len(order) + 1) * fraction)
            held[order[np.diff(steps) > 0]] = True
        return held[self.group]

    def score(self, class_id: str, predicted: np.ndarray, stars: tuple[int, ...] | None = None) -> dict[str, Score]:
        """Training, held-out and combined scores against ChEBI. The class's own entry is not scored."""
        truth, held = self.members(class_id), self.heldout(class_id)
        use = self.star_mask(stars).copy()
        if class_id in self.index:
            use[self.index[class_id]] = False
        out = {}
        for name, side in (("train", use & ~held), ("heldout", use & held), ("both", use)):
            out[name] = Score(int((predicted & truth & side).sum()), int((predicted & ~truth & side).sum()),
                              int((~predicted & truth & side).sum()))
        return out

    def evaluate(self, definitions: dict[str, dict], classes: list[str] | None = None) -> list[dict]:
        """One result row per target class (or those in *classes*)."""
        targets = [t for t in self.targets if classes is None or t["class_id"] in classes]
        predicted = self.predict(definitions, [t["class_id"] for t in targets if t["class_id"] in definitions])
        rows = []
        for t in targets:
            c = t["class_id"]
            d = definitions.get(c)
            s = self.score(c, predicted.get(c, np.zeros(len(self.ids), dtype=bool)))
            row = {"class_id": c, "name": t["name"], "set": t["set"], "metaclass": metaclass_of(d) if d else "",
                   "tier": tier(d) or "", "members": t["members"]}
            for side in ("train", "heldout"):
                row[f"{side}_positives"] = s[side].tp + s[side].fn
                for measure in ("precision", "recall", "f1"):
                    row[f"{side}_{measure}"] = round(getattr(s[side], measure), 4)
            rows.append(row)
        return rows


class ReviewedLabels:
    """The reviewed labels, and the sampling strata they stand for."""

    def __init__(self, benchmark: Benchmark, policy_path: Path = ROOT / "src/data/reviewed_labels/policy.yaml",
                 config: Path = ROOT / "config.yaml") -> None:
        self.bench, self.policy, self.settings = benchmark, LabelPolicy.load(policy_path), ConventionSettings.load(config)
        self.sampling = {d["id"]: d for d in yaml.safe_load((ROOT / self.policy.sampling_definitions).read_text())}
        self.scopes = read_scopes(ROOT / self.policy.charge_scopes, ROOT / self.policy.salt_scopes)
        self.reload()

    def reload(self) -> None:
        self.answers = read_answers(ROOT / self.policy.answers)
        self.rows = derive(read_labels(ROOT / self.policy.labels), self.answers, self.settings, self.scopes)
        self.by_class: dict[str, list[dict]] = {}
        for row in self.rows:
            self.by_class.setdefault(row["class_id"], []).append(row)
        # labels decided on the canonical tautomer: the definition is judged on that structure too
        self.judged = judged_structures(self.answers, self.settings)

    @lru_cache(maxsize=None)
    def sampled_strata(self, class_id: str) -> dict[str, np.ndarray]:
        """The scored strata, as they were when the sample was drawn."""
        truth, accepted = self.bench.members(class_id), self.bench.predict(self.sampling, [class_id])[class_id]
        return {"AGREED_MEMBER": truth & accepted, "APPARENT_FALSE_POSITIVE": ~truth & accepted, "APPARENT_FALSE_NEGATIVE": truth & ~accepted}

    def outside(self, class_id: str, predicted: np.ndarray) -> np.ndarray:
        """Molecules a definition accepts that lie outside the sampled strata."""
        out = predicted & ~np.logical_or.reduce(list(self.sampled_strata(class_id).values()))
        if class_id in self.bench.index:
            out[self.bench.index[class_id]] = False
        return out

    def accepted(self, class_id: str, definitions: dict[str, dict], predicted: np.ndarray) -> set[str]:
        """Labelled molecules of the class that the definition accepts."""
        registry = GroupingRegistry([definitions[c] for c in closure(class_id, definitions)])
        out = set()
        for row in self.by_class.get(class_id, []):
            judged = self.judged.get((class_id, row["molecule"]))
            if registry.is_member(class_id, judged) if judged else predicted[self.bench.index[row["molecule"]]]:
                out.add(row["molecule"])
        return out

    def score(self, class_id: str, definitions: dict[str, dict], predicted: np.ndarray, sides: tuple[str, ...] = ("train", "heldout"),
              stars: tuple[int, ...] | None = None) -> WeightedCounts:
        """Score a definition on the given sides of the split and star ratings, with sizes recomputed for them."""
        held, mask = self.bench.heldout(class_id), self.bench.star_mask(stars).copy()
        if class_id in self.bench.index:
            mask[self.bench.index[class_id]] = False
        side = {"train": mask & ~held, "heldout": mask & held}
        strata, parts = self.sampled_strata(class_id), self.bench.parts
        beyond = self.outside(class_id, predicted)
        rows = [{**r, "part": str(parts[self.bench.index[r["molecule"]]])} for r in self.by_class.get(class_id, [])
                if r["split"] in sides and mask[self.bench.index[r["molecule"]]]]
        accepted = self.accepted(class_id, definitions, predicted)
        # charged and multi-component entries are sampled more densely, so each labelled kind stands for its own kind;
        # a kind without a decided label is counted with the uncharged molecules
        decided = {(r["stratum"] if r["stratum"] in strata else "outside", r["split"], r["part"]) for r in rows
                   if r["resolved_verdict"] in ("IN", "OUT") and (r["stratum"] in strata or r["molecule"] in accepted)}
        newly: dict = {}
        for r in rows:
            name = r["stratum"] if r["stratum"] in strata else "outside"
            labelled = {part for n, side_, part in decided if (n, side_) == (name, r["split"])}
            pool = (strata[name] if name in strata else beyond) & side[r["split"]]
            if len(labelled) > 1:
                rest = {"uncharged", "charged", "several"} - labelled
                home = "uncharged" if "uncharged" in labelled else sorted(labelled)[0]
                own = {r["part"], *(rest if r["part"] == home else ())}
                pool = pool & np.isin(parts, list(own))
            else:
                r["part"] = "all"
            r["stratum_size"] = int(pool.sum())
            if name == "outside":
                newly[r["split"], r["part"]] = r["stratum_size"]
        return weighted_counts(rows, accepted, self.policy.scored_strata, newly)


def scope_mask(bench: Benchmark, scope: dict) -> np.ndarray:
    """The molecules whose charge form a scope covers."""
    bench.charged  # fills charge_forms
    sign = np.sign(bench.net_charge)
    out = np.zeros(len(bench.ids), dtype=bool)
    for form, s in set(zip(bench.charge_forms, sign)):
        if covers(scope, form, int(s)):
            out |= (bench.charge_forms == form) & (sign == s)
    return out


def component_queries(classes: list[str]) -> dict[str, dict]:
    """For each class, a definition of the entities of several components with a component in the class."""
    return {f"tmp:{c}": {"id": f"tmp:{c}", "type": "GroupingByGenusAndComponent", "genus": SEVERAL, "component_in_class": c} for c in classes}


def parent_queries(classes: list[str]) -> dict[str, dict]:
    """As :func:`component_queries`, but a component also counts when its neutral parent is in the class.

    >>> parent_queries(["a"])["tmp:a"]["component_in_class"], sorted(parent_queries(["a"]))
    ('tmp:any:a', ['tmp:a', 'tmp:anion:a', 'tmp:any:a', 'tmp:cation:a', 'tmp:zwitterion:a'])
    """
    out = {}
    for c in classes:
        states = {f"tmp:anion:{c}": {"type": "AcidAnionGroupingClass", "conjugate_base_of": c}, f"tmp:cation:{c}": {"type": "BaseCationGroupingClass", "conjugate_acid_of": c},
                  f"tmp:zwitterion:{c}": {"type": "ZwitterionGroupingClass", "zwitterion_of": c}}
        out |= {k: {"id": k, **d} for k, d in states.items()}
        out[f"tmp:any:{c}"] = {"id": f"tmp:any:{c}", "type": "GroupingByUnion", "union_of_classes": [c, *states]}
        out[f"tmp:{c}"] = {**component_queries([c])[f"tmp:{c}"], "component_in_class": f"tmp:any:{c}"}
    return out


def scope_conflicts(bench: Benchmark, definitions: dict[str, dict], scopes: dict[str, dict], classes: list[str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Where definitions contradict their recorded charge and salt scopes, over every structure.

    For each class: the entities it accepts outside its scope, and those it rejects although the scope covers them.
    An entity of several components may only be accepted because a component is a member, unless the class is about
    salts itself. For single molecules the second list needs a definition that states a structure apart from its charge, so it
    has none for classes defined as the ion or zwitterion of another class.
    """
    free = without_charge(definitions)
    apart = [c for c in classes if not any(metaclass_of(definitions[x]) in PROTONATION for x in closure(c, definitions))]
    queries = component_queries(classes)
    accepted, fits = bench.predict(definitions, classes), bench.predict(free, apart)
    by_component = bench.predict({**definitions, **queries}, list(queries))
    out = {}
    several = np.isin(scope_forms(bench), COMPOSITIONS)
    for c in classes:
        covered = scope_mask(bench, scopes[c])
        matched = by_component[f"tmp:{c}"]
        leaked = accepted[c] & ~covered
        missed = fits[c] & covered & ~accepted[c] & ~several if c in fits else np.zeros_like(covered)
        if scopes[c]["scope"] == "SALT":  # it has no component class to compare with, but it must hold salts
            assert (accepted[c] & several).any(), f"{c} accepts no entity of several components"
        else:
            leaked |= accepted[c] & several & ~matched
            missed |= matched & covered & ~accepted[c]
        out[c] = leaked, missed
    return out


def scope_forms(bench: Benchmark) -> np.ndarray:
    bench.charged  # fills charge_forms
    return bench.charge_forms


def reviewed_rows(reviewed: ReviewedLabels, definitions: dict[str, dict]) -> list[dict]:
    """ChEBI and reviewed scores over both sides of the split, for all entries and by star rating."""
    bench, rows = reviewed.bench, []
    ratings = [tuple(bench.config["stars"])] + [(s,) for s in sorted(bench.config["stars"], reverse=True)]
    for t in bench.targets:
        c = t["class_id"]
        if c not in reviewed.by_class or c not in definitions:
            continue
        predicted = bench.predict(definitions, [c])[c]
        separate = reviewed.settings.options["origin_or_use"] == "separate_track" and c in reviewed.policy.origin_track_classes
        row = {"class_id": c, "name": t["name"], "set": t["set"], "track": "origin" if separate else "structural",
               "tier": tier(definitions[c]), "members": t["members"]}
        for stars in ratings:
            suffix = f"_{stars[0]}star" if len(stars) == 1 and len(ratings) > 2 else ""
            star = bench.star_mask(stars)
            row[f"members{suffix or '_scored'}"] = int((bench.members(c) & star).sum())
            row[f"decided{suffix}"] = sum(r["resolved_verdict"] in ("IN", "OUT") and bool(star[bench.index[r["molecule"]]])
                                          for r in reviewed.by_class[c])
            for source, score in (("chebi", bench.score(c, predicted, stars)["both"]), ("reviewed", reviewed.score(c, definitions, predicted, stars=stars))):
                for measure in ("precision", "recall", "f1"):
                    row[f"{source}_{measure}{suffix}"] = round(getattr(score, measure), 4)
        rows.append(row)
    return rows


def reviewed_summary(rows: list[dict]) -> dict:
    """Macro averages for each track, and by star rating over the classes that can be scored for every rating compared."""
    out: dict = {}
    for track in ("structural", "origin"):
        chosen = [r for r in rows if r["track"] == track and r["decided"]]
        if chosen:
            out[track] = {"classes": len(chosen), **{f"{s}_{m}": round(sum(r[f"{s}_{m}"] for r in chosen) / len(chosen), 4)
                                                     for s in ("chebi", "reviewed") for m in ("precision", "recall", "f1")}}
    if rows and "chebi_f1_3star" in rows[0] and "chebi_f1_2star" in rows[0]:
        both = [r for r in rows if r["track"] == "structural" and all(r[f"members_{s}star"] >= 5 and r[f"decided_{s}star"] >= 5 for s in (2, 3))]
        out["by_star"] = {"classes with 5+ members and labels of both ratings": len(both), **{
            f"{source}_{m}_{s}star": round(sum(r[f"{source}_{m}_{s}star"] for r in both) / len(both), 4)
            for s in (3, 2) for source in ("chebi", "reviewed") for m in ("precision", "recall", "f1")}}
    return out


def disagreement(reviewed: ReviewedLabels) -> dict:
    """How often the reviewed labels differ from ChEBI, by star rating of the molecule.

    ``members reviewed out`` are ChEBI members with the verdict OUT, ``others reviewed in`` non-members with the verdict IN. The sample
    over-represents doubtful cases, so ``weighted`` gives each label the number of molecules it stands for, then averages over classes.
    """
    bench, out = reviewed.bench, {}
    for star in (None, *sorted(bench.config["stars"], reverse=True)):
        mask = bench.star_mask((star,) if star else None)
        counts = {}
        for title, strata, contradicts in (("members reviewed out", ("AGREED_MEMBER", "APPARENT_FALSE_NEGATIVE"), "OUT"),
                                           ("others reviewed in", ("APPARENT_FALSE_POSITIVE",), "IN")):
            labels = contradicted = by_convention = 0
            shares = []
            for c, rows in reviewed.by_class.items():
                weight = differing = 0.0
                for name in strata:
                    checked = [r for r in rows if r["stratum"] == name and mask[bench.index[r["molecule"]]] and r["resolved_verdict"] in ("IN", "OUT")]
                    bad = [r for r in checked if r["resolved_verdict"] == contradicts]
                    labels, contradicted = labels + len(checked), contradicted + len(bad)
                    by_convention += sum(bool(r.get("resolved_by")) for r in bad)
                    if checked:
                        size = int((reviewed.sampled_strata(c)[name] & mask).sum())
                        weight, differing = weight + size, differing + size * len(bad) / len(checked)
                if weight:
                    shares.append(differing / weight)
            counts[title] = {"labels": labels, "contradicted": contradicted, "of which by a convention": by_convention,
                             "sample rate": round(contradicted / labels, 4) if labels else None,
                             "weighted": round(sum(shares) / len(shares), 4) if shares else None, "classes": len(shares)}
        out[f"{star} star" if star else "all"] = counts
    return out


def macro_f1(rows: list[dict], kind: str | None = None) -> float:
    """Mean held-out F1 over classes with a held-out positive.

    >>> macro_f1([{"set": "a", "heldout_positives": 3, "heldout_f1": 0.5}, {"set": "a", "heldout_positives": 0, "heldout_f1": 0}])
    0.5
    """
    scored = [r["heldout_f1"] for r in rows if r["heldout_positives"] and kind in (None, r["set"])]
    return sum(scored) / len(scored)


def write_rows(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def summary(rows: list[dict]) -> dict:
    tiers = [r["tier"] for r in rows]
    return {
        "macro_f1_heldout": {k: round(macro_f1(rows, None if k == "all" else k), 4) for k in ("all", "merged", "sample")},
        "classes_scored": sum(1 for r in rows if r["heldout_positives"]),
        "classes_by_tier": {str(t or "undefined"): tiers.count(t) for t in (1, 2, 3, "")},
    }


@app.command()
def main(output: Path = typer.Argument(..., help="TSV to write, one row per target class."),
         reviewed: bool = typer.Option(False, "--reviewed", help="Score against reviewed labels as well as ChEBI's."),
         definitions_file: Path = typer.Option(None, "--definitions", help="Score the definitions in this YAML list instead of the working tree's."),
         config: Path = typer.Option(ROOT / "config.yaml", help="File with the conventions: section that resolves the labels."),
         policy: Path = typer.Option(ROOT / "src/data/reviewed_labels/policy.yaml", help="Reviewed-label policy file.")) -> None:
    """Score every target class with the definitions in the working tree."""
    benchmark = Benchmark()
    definitions = {d["id"]: d for d in yaml.safe_load(definitions_file.read_text())} if definitions_file else benchmark.load()
    if reviewed:
        labels = ReviewedLabels(benchmark, policy, config)
        rows = reviewed_rows(labels, definitions)
        totals = {**reviewed_summary(rows), "disagreement": disagreement(labels)}
    else:
        rows = benchmark.evaluate(definitions)
        totals = summary(rows)
    benchmark.close()
    write_rows(output, rows)
    output.with_suffix(".yaml").write_text(yaml.safe_dump(totals, sort_keys=False))
    print(yaml.safe_dump(totals, sort_keys=False))


if __name__ == "__main__":
    app()
