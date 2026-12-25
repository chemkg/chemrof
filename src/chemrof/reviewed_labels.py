"""Read, write and validate reviewed class membership labels, and score against them.

Labels are rows of a TSV file whose columns are the slots of ``ReviewedLabel`` in
``src/chemrof/schema/reviewed_labels.yaml``. Reviewers, conventions, sample sizes and the
file's location are policy, read from ``src/data/reviewed_labels/policy.yaml``.

A sample over-represents the strata where the source and a definition disagree, so scores
weight each label by how many molecules it stands for:

>>> rows = [dict(stratum="AGREED_MEMBER", stratum_size=90, split="train", resolved_verdict="IN", molecule="a"),
...         dict(stratum="APPARENT_FALSE_POSITIVE", stratum_size=10, split="train", resolved_verdict="IN", molecule="b"),
...         dict(stratum="APPARENT_FALSE_POSITIVE", stratum_size=10, split="train", resolved_verdict="OUT", molecule="c")]
>>> s = weighted_counts(rows, {"a", "b", "c"}, ["AGREED_MEMBER", "APPARENT_FALSE_POSITIVE"])
>>> s.tp, s.fp, s.precision
(95.0, 5.0, 0.95)
"""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Optional

import yaml
from pydantic import BaseModel, ConfigDict
from rdkit import Chem

from chemrof.charge_scope import COMPOSITIONS, covers, entity_form
from chemrof.conventions import CONVENTIONS, KEYS, ConventionSettings
from chemrof.grouping.evaluate import GroupingRegistry

SCHEMA_PATH = Path(__file__).resolve().parent / "schema" / "reviewed_labels.yaml"
LABEL_CLASS, ANSWER_CLASS, DISAGREEMENT_CLASS = "ReviewedLabel", "ConventionAnswer", "LabelDisagreement"
DEFAULT_POLICY = Path("src/data/reviewed_labels/policy.yaml")
DECIDED = ("IN", "OUT")


class SamplePolicy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seed: int
    per_stratum: dict[str, int]
    repeat_classes: int = 0
    spot_check: int = 0


class KeptDisagreement(BaseModel):
    """Labels a definition contradicts on purpose, and why."""

    model_config = ConfigDict(extra="forbid")

    molecules: list[str]
    reason: str


class LabelPolicy(BaseModel):
    """The configurable choices behind reviewed labels."""

    model_config = ConfigDict(extra="forbid")

    labels: Path
    answers: Path
    disagreements: Path
    kept_disagreements: dict[str, KeptDisagreement] = {}
    source: str
    sampling_definitions: Path
    top_up_per_split: int
    charge_scopes: Path
    salt_scopes: Path
    charge_probes_per_split: int
    salt_probes_per_split: int
    class_guidance: dict[str, str] = {}
    origin_track_classes: dict[str, str] = {}
    sample: SamplePolicy
    scored_strata: list[str]
    reviewers: dict[str, dict]

    @classmethod
    def load(cls, path: Path = DEFAULT_POLICY) -> "LabelPolicy":
        return cls.model_validate(yaml.safe_load(Path(path).read_text()))


@lru_cache(maxsize=1)
def _schema() -> dict:
    return yaml.safe_load(SCHEMA_PATH.read_text())


def columns(cls: str = LABEL_CLASS) -> list[str]:
    """
    >>> columns()[:3]
    ['class_id', 'class_label', 'molecule']
    """
    return list(_schema()["classes"][cls]["slots"])


def _read(path: Path) -> list[dict]:
    integers = {k for k, slot in _schema()["slots"].items() if (slot or {}).get("range") == "integer"}
    rows = []
    with open(path, newline="") as fh:
        for raw in csv.DictReader(fh, delimiter="\t"):
            row = {k: int(v) if k in integers else v for k, v in raw.items() if v}
            if "spot_check" in row:
                row["spot_check"] = row["spot_check"] == "true"
            rows.append(row)
    return rows


def _write(path: Path, rows: Iterable[dict], cls: str, order: tuple[str, ...]) -> None:
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns(cls), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in sorted(rows, key=lambda r: tuple(r[k] for k in order)):
            writer.writerow({k: str(v).lower() if isinstance(v, bool) else v for k, v in row.items()})


def read_labels(path: Path) -> list[dict]:
    """Read labels. Empty cells are dropped; numbers and booleans are typed."""
    return _read(path)


def write_labels(path: Path, rows: Iterable[dict]) -> None:
    """Write labels as TSV, sorted by class, stratum and molecule."""
    _write(path, rows, LABEL_CLASS, ("class_id", "stratum", "molecule"))


def read_answers(path: Path) -> list[dict]:
    """Read convention answers."""
    return _read(path)


def write_answers(path: Path, rows: Iterable[dict]) -> None:
    """Write convention answers as TSV."""
    _write(path, rows, ANSWER_CLASS, ("class_id", "molecule", "convention", "option"))


def resolve(label: dict, answers: list[dict], settings: ConventionSettings, covered: Optional[bool] = None, several: bool = False, about_salts: bool = False) -> tuple[str, str]:
    """The verdict to score a label with, and the settings that decided it.

    *answers* are the convention answers for the label's class and molecule. A label no
    convention touches keeps its verdict. Where several do, one that puts the molecule out is enough.
    *covered* says whether the class's recorded scope covers the entity's charge form or, when it has *several*
    components, its composition. If not it is out. If so, only the structure is judged: of the molecule whatever its charge, or of the
    main component, unless the class is *about_salts* itself.

    >>> label = {"verdict": "CONVENTION", "convention": "CHARGE_STATE"}
    >>> answers = [{"convention": "CHARGE_STATE", "option": "follow_source_split", "answer": "OUT"},
    ...            {"convention": "CHARGE_STATE", "option": "agnostic", "answer": "IN"}]
    >>> resolve(label, answers, ConventionSettings(charge="follow_source_split"))
    ('OUT', 'charge=follow_source_split')
    >>> resolve(label, answers, ConventionSettings(), covered=True), resolve({"verdict": "IN"}, [], ConventionSettings(), covered=False)
    (('IN', 'charge=recorded_scope'), ('OUT', 'charge=recorded_scope'))
    >>> resolve(label, answers, ConventionSettings(charge="agnostic"))
    ('IN', 'charge=agnostic')
    >>> resolve({"verdict": "CONVENTION", "convention": "ORIGIN_OR_USE"}, [], ConventionSettings())
    ('EXCLUDED', 'origin_or_use=separate_track')
    >>> resolve({"verdict": "IN"}, [], ConventionSettings())
    ('IN', '')
    """
    setting = "salts_and_mixtures" if several else "charge"
    if settings.options[setting] == "recorded_scope" and covered is False:
        return "OUT", f"{setting}=recorded_scope"
    by = {}
    for key in sorted({a["convention"] for a in answers} | ({label["convention"]} if "convention" in label else set())):
        option = settings.selected(key)
        if (KEYS[key], option) == ("origin_or_use", "separate_track"):
            by[key] = "EXCLUDED"
        else:
            if option == "recorded_scope":
                option = "agnostic" if key == "CHARGE_STATE" else "exclude" if about_salts else "include_by_component"
            given = [a["answer"] for a in answers if a["convention"] == key and a["option"] == option]
            by[key] = given[0] if given else "UNDECIDED"
    verdicts = {"UNDECIDED" if v == "UNCLEAR" else v for v in by.values()} or {label["verdict"]}
    verdict = next(v for v in ("EXCLUDED", "OUT", "UNDECIDED", "IN", "UNCLEAR", "CONVENTION") if v in verdicts)
    return (verdict if verdict in ("IN", "OUT", "EXCLUDED") else "UNDECIDED",
            "; ".join(f"{KEYS[k]}={settings.selected(k)}" for k in by))


@lru_cache(maxsize=None)
def _form(smiles: str) -> tuple[str, int]:
    mol = Chem.MolFromSmiles(smiles)
    return entity_form(mol), Chem.GetFormalCharge(mol)


def derive(labels: list[dict], answers: list[dict], settings: ConventionSettings, scopes: dict[str, dict]) -> list[dict]:
    """Labels with ``resolved_verdict`` and ``resolved_by`` set from the settings and the recorded charge *scopes*."""
    index = defaultdict(list)
    for a in answers:
        index[a["class_id"], a["molecule"]].append(a)
    out = []
    for row in labels:
        scope = scopes.get(row["class_id"])
        form = _form(row["smiles"])
        covered = covers(scope, *form) if scope else None
        verdict, by = resolve(row, index[row["class_id"], row["molecule"]], settings, covered, form[0] in COMPOSITIONS, bool(scope) and scope["scope"] == "SALT")
        out.append({**{k: v for k, v in row.items() if k != "resolved_by"}, "resolved_verdict": verdict, **({"resolved_by": by} if by else {})})
    return out


def judged_structures(answers: list[dict], settings: ConventionSettings) -> dict[tuple[str, str], str]:
    """The canonical tautomer, by class and molecule, for labels that were decided on it rather than on the drawing."""
    return {(a["class_id"], a["molecule"]): a["judged_smiles"] for a in answers
            if a["convention"] == "TAUTOMER_OR_DRAWING" and a["option"] == settings.selected("TAUTOMER_OR_DRAWING")}


def disagreements(rows: list[dict], judged: dict[tuple[str, str], str], registry: GroupingRegistry, policy: LabelPolicy) -> list[dict]:
    """Every decided label that the definitions in *registry* contradict, sorted by class and molecule."""
    keep, out = ("class_id", "class_label", "molecule", "molecule_label", "resolved_verdict", "confidence", "resolved_by", "stratum", "split"), []
    for row in rows:
        c, m = row["class_id"], row["molecule"]
        if row["resolved_verdict"] not in DECIDED or c not in registry.definitions:
            continue
        verdict = "IN" if registry.is_member(c, judged.get((c, m), row["smiles"])) else "OUT"
        if verdict != row["resolved_verdict"]:
            kept = policy.kept_disagreements.get(c)
            on_purpose = kept is not None and m in kept.molecules
            out.append({**{k: row[k] for k in keep if k in row}, "definition_verdict": verdict,
                        "handling": "KEPT" if on_purpose else "OPEN", **({"note": kept.reason} if on_purpose else {})})
    return sorted(out, key=lambda r: (r["class_id"], r["molecule"]))


def write_disagreements(path: Path, rows: Iterable[dict]) -> None:
    """Write disagreements as TSV."""
    _write(path, rows, DISAGREEMENT_CLASS, ("class_id", "molecule"))


def validate_labels(rows: list[dict], policy: LabelPolicy) -> list[str]:
    """Problems with a set of labels: schema, policy keys and duplicates."""
    from linkml.validator import Validator
    from linkml.validator.plugins import JsonschemaValidationPlugin

    validator = Validator(str(SCHEMA_PATH), validation_plugins=[JsonschemaValidationPlugin(closed=True)])
    problems = [r.message for r in validator.validate({"labels": rows}, "ReviewedLabelCollection").results]
    seen = set()
    for row in rows:
        where = f"{row['class_id']} {row['molecule']}"
        if (row["class_id"], row["molecule"]) in seen:
            problems.append(f"{where}: labelled twice")
        seen.add((row["class_id"], row["molecule"]))
        if (row["verdict"] == "CONVENTION") != ("convention" in row):
            problems.append(f"{where}: a convention is given if and only if the verdict is CONVENTION")
        if row.get("convention", next(iter(KEYS))) not in KEYS:
            problems.append(f"{where}: convention {row['convention']} is not known")
        if row["reviewer"] not in policy.reviewers:
            problems.append(f"{where}: reviewer {row['reviewer']} is not in the policy")
    return problems


def validate_answers(rows: list[dict], policy: LabelPolicy) -> list[str]:
    """Problems with convention answers: schema, option names and reviewers."""
    from linkml.validator import Validator
    from linkml.validator.plugins import JsonschemaValidationPlugin

    validator = Validator(str(SCHEMA_PATH), validation_plugins=[JsonschemaValidationPlugin(closed=True)])
    problems = [r.message for r in validator.validate({"answers": rows}, "ConventionAnswerCollection").results]
    for row in rows:
        known = row["convention"] in KEYS and row["option"] in CONVENTIONS[KEYS[row["convention"]]][1]
        if not known or row["reviewer"] not in policy.reviewers:
            problems.append(f"{row['class_id']} {row['molecule']}: unknown convention, option or reviewer")
    return problems


@dataclass(frozen=True)
class WeightedCounts:
    """Estimated numbers of molecules, from weighted labels."""

    tp: float
    fp: float
    fn: float

    @property
    def precision(self) -> float:
        return self.tp / (self.tp + self.fp) if self.tp + self.fp else 0.0

    @property
    def recall(self) -> float:
        return self.tp / (self.tp + self.fn) if self.tp + self.fn else 0.0

    @property
    def f1(self) -> float:
        return 2 * self.tp / (2 * self.tp + self.fp + self.fn) if self.tp else 0.0


def weighted_counts(rows: list[dict], accepted: set[str], strata: list[str], newly_accepted: Optional[dict] = None) -> WeightedCounts:
    """Score a definition that accepts the molecules in *accepted* against one class's labels.

    Each stratum's decided labels share its size equally. Rows may carry a ``part`` that divides a stratum
    further; ``stratum_size`` is then the size of that part. *newly_accepted* gives, for each split (or split
    and part), how many molecules outside the sampled strata the definition accepts; the labelled ones among them share that number. Members that neither the source nor any scored
    definition accepts are not seen, so recall is an upper bound.
    """
    groups: dict[tuple, list] = defaultdict(list)
    outside: dict[object, list] = defaultdict(list)
    for row in rows:
        if row["resolved_verdict"] in DECIDED:
            if row["stratum"] in strata:
                groups[row["stratum"], row["split"], row.get("part")].append((row["molecule"], row["resolved_verdict"], row["stratum_size"]))
            elif row["molecule"] in accepted:
                outside[(row["split"], row["part"]) if "part" in row else row["split"]].append((row["molecule"], row["resolved_verdict"]))
    tp = fp = fn = 0.0
    for members in groups.values():
        for molecule, decided, total in members:
            weight = total / len(members)
            if molecule in accepted:
                tp, fp = (tp + weight, fp) if decided == "IN" else (tp, fp + weight)
            elif decided == "IN":
                fn += weight
    for split, members in outside.items():
        for _, decided in members:
            weight = (newly_accepted or {}).get(split, 0) / len(members)
            tp, fp = (tp + weight, fp) if decided == "IN" else (tp, fp + weight)
    return WeightedCounts(tp, fp, fn)
