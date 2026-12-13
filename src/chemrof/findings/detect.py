"""Detectors that turn ChEMROF checks into upstream findings.

``grouping_missing_is_a`` looks at the classification examples of the grouping
definitions (the benchmark set in ``src/data/examples/valid``). A negative example is a
molecule ChEBI does not place under the class; if the definition nevertheless classifies
it as a member, ChEBI may lack an is_a link the definition entails. Such cases become
SUSPECTED MISSING_IS_A findings: a person must still decide whether ChEBI is incomplete
or the definition is too broad.

The detector records which definition found the finding and that definition's content
hash (:func:`chemrof.grouping.identifier.grouping_ids`, under the identifier policy in
``config.yaml``), so a finding can be traced to the exact rule that produced it. The hash
covers only the definition's logic: renaming or redescribing a class, or editing its
examples, leaves it unchanged.

>>> defs = [{"id": "CHEBI:33575", "type": "GroupingBySmarts", "genus": "CHEBI:23367",
...          "smarts_string": "[CX3](=O)[OX2H1]"}]
>>> detected_by("CHEBI:33575", grouping_ids(defs), "1")
'grouping_missing_is_a@1; definition=CHEBI:33575#g1cjihfge7njxie7vrfo7g'
"""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path
from typing import Callable, Optional

from chemrof.findings.model import FindingsPolicy, finding_id
from chemrof.grouping.identifier import DEFAULT_POLICY, grouping_ids
from chemrof.identifier_policy import IdentifierPolicy

DETECTOR = "grouping_missing_is_a"


def detected_by(class_id: str, hashes: dict[str, str], version: str) -> str:
    """The ``detected_by`` value for a finding produced by the definition of *class_id*."""
    return f"{DETECTOR}@{version}; definition={class_id}#{hashes[class_id]}"


def semsql_is_a_checker(db_path: Path) -> Callable[[str, str], bool]:
    """A function ``(entity, class) -> bool`` saying whether a semsql ontology database
    entails ``entity rdfs:subClassOf class``. Used to re-verify findings against a release."""
    connection = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)

    def is_a(entity: str, cls: str) -> bool:
        row = connection.execute(
            "SELECT 1 FROM entailed_edge WHERE subject=? AND predicate='rdfs:subClassOf' AND object=?",
            (entity, cls)).fetchone()
        return row is not None

    return is_a


def grouping_missing_is_a(
    registry,
    policy: FindingsPolicy,
    verified: date,
    is_a: Optional[Callable[[str, str], bool]] = None,
    id_policy: IdentifierPolicy = DEFAULT_POLICY,
) -> list[dict]:
    """SUSPECTED MISSING_IS_A findings from classification examples.

    *registry* is a :class:`chemrof.grouping.evaluate.GroupingRegistry`. When *is_a* is
    given (see :func:`semsql_is_a_checker`), an example ChEBI now classifies under the
    class is dropped, and *verified* is the date of that check. *id_policy* sets how the
    definition hash in ``detected_by`` is computed.
    """
    from chemrof.grouping.evaluate import check_examples

    config = policy.detectors.grouping_missing_is_a
    hashes = grouping_ids(registry.definitions.values(), id_policy)
    findings = []
    for row in check_examples(registry):
        class_id, entity = row["class_id"], row["example_entity"]
        if row["expected_member"] or not row["evaluated_member"]:
            continue
        if class_id in config.exclude_classes or not class_id.startswith("CHEBI:") or not entity.startswith("CHEBI:"):
            continue
        if is_a is not None and is_a(entity, class_id):
            continue
        finding = {
            "resource": config.resource,
            "record": entity,
            "record_label": row["example_name"],
            "slot": "rdfs:subClassOf",
            "defect_type": config.defect_type,
            "corrected_value": class_id,
            "corrected_label": row["class_name"],
            "requested_change": "ADD",
            "confidence": config.confidence,
            "explanation": (
                f"ChEBI does not classify {entity} ({row['example_name']}) under {class_id} "
                f"({row['class_name']}), directly or by inference, but the ChEMROF definition of "
                f"{row['class_name']} (a {row['metaclass']}) classifies its structure as a member. "
                f"Automated and not yet reviewed: either ChEBI's classification is incomplete or "
                f"the definition is too broad."),
            "detected_by": detected_by(class_id, hashes, config.version),
            "verified": verified.isoformat(),
            "report_status": "NOT_REPORTED",
            "kgcl": [f"create edge {entity} rdfs:subClassOf {class_id}"],
        }
        for key in ("cause", "topic"):
            if getattr(config, key):
                finding[key] = getattr(config, key)
        finding["finding_id"] = finding_id(finding, policy)
        findings.append(finding)
    return findings


def _finding_for_example(entity: str, class_id: str, expected_member: bool, findings: list[dict]) -> Optional[str]:
    """The finding that explains a known disagreement, if any.

    A negative example the definition accepts is explained by a MISSING_IS_A finding
    adding the class; a positive example it rejects by a WRONG_IS_A finding on the
    molecule or on a class above it (listed in affected_records).

    >>> fs = [{"finding_id": "f1", "defect_type": "MISSING_IS_A", "record": "CHEBI:1", "corrected_value": "CHEBI:9"},
    ...       {"finding_id": "f2", "defect_type": "WRONG_IS_A", "record": "CHEBI:5", "affected_records": ["CHEBI:2"]}]
    >>> _finding_for_example("CHEBI:1", "CHEBI:9", False, fs), _finding_for_example("CHEBI:2", "CHEBI:9", True, fs)
    ('f1', 'f2')
    >>> _finding_for_example("CHEBI:1", "CHEBI:8", False, fs) is None
    True
    """
    for f in findings:
        if expected_member:
            if f["defect_type"] == "WRONG_IS_A" and entity in [f["record"], *f.get("affected_records", [])]:
                return f["finding_id"]
        elif f["defect_type"] == "MISSING_IS_A" and f["record"] == entity and f.get("corrected_value") == class_id:
            return f["finding_id"]
    return None


def link_example_text(text: str, class_id: str, findings: list[dict]) -> str:
    """Set ``upstream_finding`` on each known disagreement in a definition file's text.

    Edits lines rather than re-serialising, so the rest of the file is untouched.

    >>> text = '''id: CHEBI:9
    ... classification_examples:
    ... - example_entity: CHEBI:1
    ...   expected_member: false
    ...   known_definition_disagreement: true
    ... - example_entity: CHEBI:3
    ...   expected_member: true
    ... '''
    >>> fs = [{"finding_id": "f1", "defect_type": "MISSING_IS_A", "record": "CHEBI:1", "corrected_value": "CHEBI:9"}]
    >>> print(link_example_text(text, "CHEBI:9", fs), end="")
    id: CHEBI:9
    classification_examples:
    - example_entity: CHEBI:1
      expected_member: false
      known_definition_disagreement: true
      upstream_finding: f1
    - example_entity: CHEBI:3
      expected_member: true
    >>> link_example_text(link_example_text(text, "CHEBI:9", fs), "CHEBI:9", fs) == link_example_text(text, "CHEBI:9", fs)
    True
    >>> "upstream_finding" in link_example_text(link_example_text(text, "CHEBI:9", fs), "CHEBI:9", [])
    False
    """
    out: list[str] = []
    entity, expected = None, None
    for line in text.splitlines():
        if line.startswith("- example_entity: "):
            entity = line.split(": ", 1)[1].strip()
        elif line.startswith("  expected_member: "):
            expected = line.split(": ", 1)[1].strip() == "true"
        elif line.startswith("  upstream_finding: "):
            continue
        out.append(line)
        if line == "  known_definition_disagreement: true":
            fid = _finding_for_example(entity, class_id, expected, findings)
            if fid:
                out.append(f"  upstream_finding: {fid}")
    return "\n".join(out) + "\n"


def link_examples(definitions_dir: Path, findings: list[dict]) -> int:
    """Link known disagreements in every definition file to findings; return the number linked."""
    import yaml

    linked = 0
    for path in sorted(Path(definitions_dir).glob("*.yaml")):
        text = path.read_text()
        if "known_definition_disagreement: true" not in text:
            continue
        class_id = yaml.safe_load(text)["id"]
        new = link_example_text(text, class_id, findings)
        linked += new.count("  upstream_finding: ")
        if new != text:
            path.write_text(new)
    return linked
