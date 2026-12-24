"""Read, write, identify and validate upstream findings.

Findings are rows of a TSV file, one file per resource (``src/data/findings/<resource>.tsv``).
The columns are the slots of ``UpstreamFinding`` in ``src/chemrof/schema/findings.yaml``, in
schema order. The choices (resources, defect types, causes, how IDs are made, what is
rendered) are policy, read from ``src/data/findings/policy.yaml``.

>>> policy = FindingsPolicy.model_validate({"resources": {"chebi": {"name": "ChEBI"}},
...     "defect_types": {"MISSING_IS_A": "..."}})
>>> row = {"resource": "chebi", "record": "CHEBI:28599", "defect_type": "MISSING_IS_A",
...        "asserted_value": "", "corrected_value": "CHEBI:38573"}
>>> finding_id(row, policy)
'chemrof.finding:rjdcqkjtaq'

The ID depends only on the identifying fields, so changing the explanation or the
confidence keeps it, and a missing link (nothing asserted) is keyed on what should be added:

>>> finding_id({**row, "explanation": "new text", "confidence": "CONFIRMED"}, policy)
'chemrof.finding:rjdcqkjtaq'
>>> finding_id({**row, "corrected_value": "CHEBI:38574"}, policy) == finding_id(row, policy)
False
"""

from __future__ import annotations

import base64
import csv
import hashlib
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema" / "findings.yaml"
FINDING_CLASS = "UpstreamFinding"
DEFAULT_FINDINGS_DIR = Path("src/data/findings")
DEFAULT_POLICY = DEFAULT_FINDINGS_DIR / "policy.yaml"


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ResourcePolicy(_Strict):
    name: str
    tracker: Optional[str] = None
    record_prefixes: list[str] = Field(default_factory=list)


class IdentifierPolicy(_Strict):
    prefix: str = "chemrof.finding"
    algorithm: str = "sha256"
    length: int = 10
    fields: list[str] = Field(default_factory=lambda: [
        "resource", "record", "defect_type", "asserted_value"])
    fallback: dict[str, str] = Field(default_factory=lambda: {"asserted_value": "corrected_value"})


class TsvPolicy(_Strict):
    multivalue_separator: str = " | "


class KgclPolicy(_Strict):
    output_dir: str = "src/data/change_requests"
    min_confidence: str = "PROBABLE"
    closed_statuses: list[str] = Field(default_factory=lambda: ["FIXED", "DECLINED", "WITHDRAWN"])


class GroupingDetectorPolicy(_Strict):
    version: int = 1
    resource: str = "chebi"
    defect_type: str = "MISSING_IS_A"
    confidence: str = "SUSPECTED"
    cause: Optional[str] = None
    topic: Optional[str] = None
    exclude_classes: dict[str, str] = Field(default_factory=dict)


class DetectorsPolicy(_Strict):
    grouping_missing_is_a: GroupingDetectorPolicy = Field(default_factory=GroupingDetectorPolicy)


class FindingsPolicy(_Strict):
    """The configurable choices behind findings (``src/data/findings/policy.yaml``)."""

    resources: dict[str, ResourcePolicy]
    defect_types: dict[str, str]
    causes: dict[str, str] = Field(default_factory=dict)
    identifiers: IdentifierPolicy = Field(default_factory=IdentifierPolicy)
    tsv: TsvPolicy = Field(default_factory=TsvPolicy)
    kgcl: KgclPolicy = Field(default_factory=KgclPolicy)
    detectors: DetectorsPolicy = Field(default_factory=DetectorsPolicy)

    @classmethod
    def load(cls, path: Path = DEFAULT_POLICY) -> "FindingsPolicy":
        return cls.model_validate(yaml.safe_load(Path(path).read_text()))


@lru_cache(maxsize=1)
def _schema() -> dict:
    return yaml.safe_load(SCHEMA_PATH.read_text())


def columns() -> list[str]:
    """TSV columns: the slots of UpstreamFinding in schema order.

    >>> columns()[:4]
    ['finding_id', 'resource', 'record', 'record_label']
    """
    return list(_schema()["classes"][FINDING_CLASS]["slots"])


def multivalued_slots() -> set[str]:
    """
    >>> sorted(multivalued_slots())
    ['affected_records', 'kgcl', 'supported_by']
    """
    return {name for name, s in _schema()["slots"].items() if (s or {}).get("multivalued")}


def confidence_levels() -> list[str]:
    """Confidence levels, most certain first (schema order).

    >>> confidence_levels()
    ['CONFIRMED', 'PROBABLE', 'SUSPECTED']
    """
    return list(_schema()["enums"]["ConfidenceEnum"]["permissible_values"])


def finding_id(finding: dict, policy: FindingsPolicy) -> str:
    """Deterministic ID from the identifying fields named in the policy."""
    ids = policy.identifiers
    values = []
    for field in ids.fields:
        value = finding.get(field) or ""
        if not value and field in ids.fallback:
            value = finding.get(ids.fallback[field]) or ""
        values.append(value)
    digest = hashlib.new(ids.algorithm, "\t".join(values).encode()).digest()
    return f"{ids.prefix}:{base64.b32encode(digest).decode().lower()[:ids.length]}"


def read_findings(path: Path, policy: FindingsPolicy) -> list[dict]:
    """Read a findings TSV. Empty cells are dropped; multivalued cells become lists."""
    sep = policy.tsv.multivalue_separator
    multi = multivalued_slots()
    findings = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            finding = {}
            for key, value in row.items():
                if value:
                    finding[key] = [v.strip() for v in value.split(sep.strip())] if key in multi else value
            findings.append(finding)
    return findings


def write_findings(path: Path, findings: Iterable[dict], policy: FindingsPolicy) -> None:
    """Write findings as TSV, sorted by defect type, record and ID, so diffs stay small."""
    sep = policy.tsv.multivalue_separator
    cols = columns()
    rows = sorted(findings, key=lambda f: (f.get("defect_type", ""), f.get("record", ""), f.get("finding_id", "")))
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for finding in rows:
            unknown = set(finding) - set(cols)
            assert not unknown, f"not slots of {FINDING_CLASS}: {sorted(unknown)}"
            writer.writerow({k: sep.join(v) if isinstance(v, list) else v for k, v in finding.items()})


def findings_files(directory: Path, policy: FindingsPolicy) -> dict[str, Path]:
    """The findings file of each resource in the policy that has one."""
    return {r: Path(directory) / f"{r}.tsv" for r in policy.resources if (Path(directory) / f"{r}.tsv").exists()}


def load_all(directory: Path, policy: FindingsPolicy) -> list[dict]:
    return [f for path in findings_files(directory, policy).values() for f in read_findings(path, policy)]


def refresh_ids(findings: list[dict], policy: FindingsPolicy) -> int:
    """Set every finding's ID from its content; return how many changed."""
    changed = 0
    for f in findings:
        new = finding_id(f, policy)
        if f.get("finding_id") != new:
            f["finding_id"] = new
            changed += 1
    return changed


def merge(existing: list[dict], new: list[dict], policy: FindingsPolicy) -> tuple[list[dict], int, int]:
    """Merge newly detected findings into existing ones by ID.

    A new finding replaces the detected fields of an existing one with the same ID but
    keeps what people record (report status and URL, local adoption, confidence once it is
    above the detector's). Returns (merged, added, updated).

    >>> p = FindingsPolicy.model_validate({"resources": {}, "defect_types": {}})
    >>> old = [{"finding_id": "x", "report_status": "REPORTED", "confidence": "PROBABLE", "verified": "2026-01-01"}]
    >>> new = [{"finding_id": "x", "report_status": "NOT_REPORTED", "confidence": "SUSPECTED", "verified": "2026-12-12"},
    ...        {"finding_id": "y", "report_status": "NOT_REPORTED"}]
    >>> merged, added, updated = merge(old, new, p)
    >>> merged[0]["report_status"], merged[0]["confidence"], merged[0]["verified"], added, updated
    ('REPORTED', 'PROBABLE', '2026-12-12', 1, 1)
    """
    keep = ("report_status", "status_reason", "report_url", "local_adoption", "confidence")
    by_id = {f["finding_id"]: f for f in existing}
    added = updated = 0
    for f in new:
        old = by_id.get(f["finding_id"])
        if old is None:
            by_id[f["finding_id"]] = f
            added += 1
        else:
            by_id[f["finding_id"]] = {**f, **{k: old[k] for k in keep if k in old}}
            updated += 1
    return list(by_id.values()), added, updated


@lru_cache(maxsize=1)
def _validator():
    from linkml.validator import Validator
    from linkml.validator.plugins import JsonschemaValidationPlugin

    return Validator(str(SCHEMA_PATH), validation_plugins=[JsonschemaValidationPlugin(closed=True)])


def validate_finding(finding: dict, policy: FindingsPolicy, resource: Optional[str] = None) -> list[str]:
    """Problems with one finding: schema, policy, ID and KGCL checks.

    >>> p = FindingsPolicy.model_validate({"resources": {"chebi": {"name": "ChEBI", "record_prefixes": ["CHEBI"]}},
    ...     "defect_types": {"WRONG_IS_A": "..."}})
    >>> f = {"resource": "chebi", "record": "CHEBI:1", "defect_type": "WRONG_IS_A",
    ...      "asserted_value": "CHEBI:2", "requested_change": "DELETE_VALUE", "confidence": "PROBABLE",
    ...      "explanation": "...", "detected_by": "manual", "verified": "2026-12-12",
    ...      "report_status": "NOT_REPORTED", "kgcl": ["delete edge CHEBI:1 rdfs:subClassOf CHEBI:2"]}
    >>> f["finding_id"] = finding_id(f, p)
    >>> validate_finding(f, p)
    []
    >>> validate_finding({**f, "defect_type": "TYPO", "kgcl": ["remove CHEBI:1 please"]}, p)  # doctest: +NORMALIZE_WHITESPACE
    ['defect_type TYPO is not in the policy',
     'finding_id chemrof.finding:... does not match its content (expected chemrof.finding:...)',
     'kgcl does not parse: remove CHEBI:1 please']
    """
    problems = [r.message for r in _validator().validate(finding, FINDING_CLASS).results]
    res = finding.get("resource")
    if res not in policy.resources:
        problems.append(f"resource {res} is not in the policy")
    elif resource and res != resource:
        problems.append(f"resource {res} is in the file for {resource}")
    elif policy.resources[res].record_prefixes:
        prefix = finding.get("record", "").split(":", 1)[0]
        if prefix not in policy.resources[res].record_prefixes:
            problems.append(f"record prefix {prefix} is not one of {policy.resources[res].record_prefixes}")
    if finding.get("defect_type") not in policy.defect_types:
        problems.append(f"defect_type {finding.get('defect_type')} is not in the policy")
    if finding.get("cause") and finding["cause"] not in policy.causes:
        problems.append(f"cause {finding['cause']} is not in the policy")
    if finding.get("report_status") == "WITHDRAWN" and not finding.get("status_reason"):
        problems.append("a withdrawn finding needs a status_reason")
    expected = finding_id(finding, policy)
    if finding.get("finding_id") != expected:
        problems.append(f"finding_id {finding.get('finding_id')} does not match its content (expected {expected})")
    for command in finding.get("kgcl", []):
        if not kgcl_parses(command):
            problems.append(f"kgcl does not parse: {command}")
    return problems


def kgcl_parses(command: str) -> bool:
    """Whether a KGCL command parses.

    >>> kgcl_parses("create edge CHEBI:1 rdfs:subClassOf CHEBI:2")
    True
    >>> kgcl_parses("make CHEBI:1 better")
    False
    """
    from kgcl_schema.grammar.parser import parse_statement
    from lark.exceptions import LarkError

    # The KGCL parser signals a syntax error by raising; there is no non-raising API.
    try:
        parse_statement(command)
    except LarkError:
        return False
    return True


def validate_directory(directory: Path, policy: FindingsPolicy) -> list[str]:
    """Validate every findings file; return problems as ``file:line: message``."""
    problems = []
    seen: dict[str, str] = {}
    for resource, path in findings_files(directory, policy).items():
        header = path.read_text().split("\n", 1)[0].split("\t")
        if header != columns():
            problems.append(f"{path.name}: columns differ from the schema: expected {columns()}")
            continue
        for line, finding in enumerate(read_findings(path, policy), start=2):
            for p in validate_finding(finding, policy, resource):
                problems.append(f"{path.name}:{line}: {p}")
            fid = finding.get("finding_id", "")
            if fid in seen:
                problems.append(f"{path.name}:{line}: duplicate finding_id {fid} (also {seen[fid]})")
            seen[fid] = f"{path.name}:{line}"
    return problems


def summarize(findings: list[dict], by: tuple[str, ...] = ("resource", "defect_type", "report_status")) -> Counter:
    """Count findings by the given fields.

    >>> summarize([{"resource": "chebi", "defect_type": "WRONG_IS_A", "report_status": "NOT_REPORTED"}] * 2)
    Counter({('chebi', 'WRONG_IS_A', 'NOT_REPORTED'): 2})
    """
    return Counter(tuple(f.get(k, "") for k in by) for f in findings)
