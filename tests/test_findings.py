"""Tests for upstream findings: the recorded findings, the policy, KGCL rendering, the
grouping detector and the ``chemrof findings`` CLI."""

import re
import shutil
from datetime import date
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from chemrof.cli.main import app
from chemrof.findings.detect import grouping_missing_is_a, link_examples
from chemrof.findings.kgcl import GENERATED_MARKER, render_all
from chemrof.findings.model import (
    FindingsPolicy,
    columns,
    finding_id,
    load_all,
    read_findings,
    validate_directory,
    validate_finding,
    write_findings,
)
from chemrof.grouping.evaluate import GroupingRegistry, load_definitions
from chemrof.grouping.identifier import grouping_ids
from chemrof.identifier_policy import IdentifierPolicy

ROOT = Path(__file__).resolve().parent.parent
FINDINGS_DIR = ROOT / "src" / "data" / "findings"
POLICY_PATH = FINDINGS_DIR / "policy.yaml"
DEFINITIONS = ROOT / "src" / "data" / "examples" / "valid"
CHANGE_REQUESTS = ROOT / "src" / "data" / "change_requests"

runner = CliRunner()


@pytest.fixture(scope="module")
def policy():
    return FindingsPolicy.load(POLICY_PATH)


@pytest.fixture(scope="module")
def findings(policy):
    return load_all(FINDINGS_DIR, policy)


@pytest.fixture
def workspace(tmp_path):
    """A copy of the findings directory to modify."""
    shutil.copytree(FINDINGS_DIR, tmp_path / "findings")
    return tmp_path


def _finding(**kw):
    f = {"resource": "chebi", "record": "CHEBI:1", "defect_type": "WRONG_IS_A", "asserted_value": "CHEBI:2",
         "requested_change": "DELETE_VALUE", "confidence": "PROBABLE", "explanation": "x",
         "detected_by": "manual", "verified": "2026-12-12", "report_status": "NOT_REPORTED"}
    return {**f, **kw}


# --- the recorded findings ---------------------------------------------------------

def test_recorded_findings_are_valid(policy):
    assert validate_directory(FINDINGS_DIR, policy) == []


def test_every_resource_file_is_in_the_policy(policy):
    files = {p.stem for p in FINDINGS_DIR.glob("*.tsv")}
    assert files <= set(policy.resources)


@pytest.mark.parametrize("resource,minimum", [("chebi", 29), ("wikidata", 2)])
def test_seed_findings_present(findings, resource, minimum):
    assert sum(f["resource"] == resource for f in findings) >= minimum


def test_wikidata_geranoyl_coa(findings):
    by_type = {f["defect_type"]: f for f in findings if f["record"] == "wd:Q27098078"}
    assert by_type["STALE_OR_WRONG_MAPPING"]["corrected_value"] == "CHEBI:747450"
    assert by_type["NAME_STRUCTURE_MISMATCH"]["asserted_value"] == "cis-geranoyl-CoA"


def test_generated_kgcl_is_up_to_date(findings, policy, tmp_path):
    written, _ = render_all(findings, policy, tmp_path, Path("src/data/findings"))
    assert written
    for path in written:
        committed = CHANGE_REQUESTS / path.relative_to(tmp_path)
        assert committed.read_text() == path.read_text(), f"re-run `chemrof findings kgcl` ({committed})"


def test_heme_kgcl_is_generated():
    assert GENERATED_MARKER in (CHANGE_REQUESTS / "chebi" / "heme.kgcl").read_text()


def test_linked_examples_point_to_findings(findings):
    ids = {f["finding_id"] for f in findings}
    linked = re.findall(r"upstream_finding: (\S+)", "".join(p.read_text() for p in DEFINITIONS.glob("*.yaml")))
    assert linked
    assert set(linked) <= ids


def test_only_disagreements_are_linked():
    for path in DEFINITIONS.glob("*.yaml"):
        for ex in yaml.safe_load(path.read_text()).get("classification_examples", []):
            if "upstream_finding" in ex:
                assert ex.get("known_definition_disagreement"), (path.name, ex["example_entity"])


# --- model and policy ----------------------------------------------------------------

def test_columns_follow_schema():
    assert columns()[0] == "finding_id"
    assert "kgcl" in columns()


@pytest.mark.parametrize("change,stable", [
    ({"explanation": "other words"}, True),
    ({"confidence": "CONFIRMED", "report_status": "REPORTED"}, True),
    ({"asserted_value": "CHEBI:3"}, False),
    ({"record": "CHEBI:9"}, False),
    ({"defect_type": "MISSING_IS_A"}, False),
])
def test_finding_id_depends_only_on_identity(policy, change, stable):
    f = _finding()
    assert (finding_id({**f, **change}, policy) == finding_id(f, policy)) is stable


def test_policy_controls_resources(policy):
    f = _finding(resource="lipidmaps", record="LM:1")
    f["finding_id"] = finding_id(f, policy)
    assert any("lipidmaps" in p for p in validate_finding(f, policy))
    config = policy.model_dump()
    config["resources"]["lipidmaps"] = {"name": "LIPID MAPS"}
    extended = FindingsPolicy.model_validate(config)
    assert validate_finding(f, extended) == []


@pytest.mark.parametrize("bad,message", [
    ({"confidence": "SURE"}, "SURE"),
    ({"defect_type": "TYPO"}, "TYPO"),
    ({"cause": "GREMLINS"}, "GREMLINS"),
    ({"record": "wd:Q1"}, "record prefix"),
    ({"kgcl": ["please fix"]}, "kgcl does not parse"),
])
def test_validation_catches(policy, bad, message):
    f = _finding(**bad)
    f["finding_id"] = finding_id(f, policy)
    assert any(message in p for p in validate_finding(f, policy))


def test_tsv_round_trip(policy, tmp_path):
    f = _finding(supported_by=["https://a", "https://b"], kgcl=["delete edge CHEBI:1 rdfs:subClassOf CHEBI:2"])
    f["finding_id"] = finding_id(f, policy)
    write_findings(tmp_path / "chebi.tsv", [f], policy)
    assert read_findings(tmp_path / "chebi.tsv", policy) == [f]


# --- KGCL rendering -------------------------------------------------------------------

def test_render_skips_suspected_and_closed(policy, tmp_path):
    fs = []
    for rec, conf, status in [("CHEBI:1", "PROBABLE", "NOT_REPORTED"), ("CHEBI:2", "SUSPECTED", "NOT_REPORTED"),
                              ("CHEBI:3", "CONFIRMED", "FIXED")]:
        f = _finding(record=rec, confidence=conf, report_status=status, topic="t",
                     kgcl=[f"delete edge {rec} rdfs:subClassOf CHEBI:2"])
        f["finding_id"] = finding_id(f, policy)
        fs.append(f)
    written, _ = render_all(fs, policy, tmp_path, Path("x"))
    text = written[0].read_text()
    assert "CHEBI:1 rdfs" in text and "CHEBI:2 rdfs" not in text and "CHEBI:3 rdfs" not in text


def test_render_removes_stale_generated_files_only(policy, tmp_path):
    (tmp_path / "chebi").mkdir()
    (tmp_path / "chebi" / "old.kgcl").write_text(GENERATED_MARKER + "\n")
    (tmp_path / "chebi" / "hand.kgcl").write_text("# written by hand\n")
    _, removed = render_all([], policy, tmp_path, Path("x"))
    assert [p.name for p in removed] == ["old.kgcl"]
    assert (tmp_path / "chebi" / "hand.kgcl").exists()


# --- detector -------------------------------------------------------------------------

@pytest.fixture(scope="module")
def detected(policy):
    return grouping_missing_is_a(GroupingRegistry.from_directory(DEFINITIONS), policy, date(2026, 12, 12))


def test_detector_finds_suspected_missing_is_a(detected, policy):
    assert len(detected) > 50
    assert {f["confidence"] for f in detected} == {"SUSPECTED"}
    assert {f["defect_type"] for f in detected} == {"MISSING_IS_A"}
    assert all(validate_finding(f, policy) == [] for f in detected)
    assert all("#" in f["detected_by"] for f in detected)


def test_detector_records_the_grouping_hash(detected):
    """detected_by carries the definition's content hash from the identifier policy (#110)."""
    hashes = grouping_ids(load_definitions(DEFINITIONS))
    for f in detected:
        assert f["detected_by"].endswith(f"; definition={f['corrected_value']}#{hashes[f['corrected_value']]}")


def test_detector_hash_follows_the_identifier_policy(policy):
    short = IdentifierPolicy.load(**{"grouping.hash.length": 8})
    found = grouping_missing_is_a(GroupingRegistry.from_directory(DEFINITIONS), policy, date(2026, 12, 12),
                                  id_policy=short)
    assert found and all(len(f["detected_by"].rsplit("#", 1)[1]) == len("g1") + 8 for f in found)


def test_recorded_detector_findings_are_current(detected, findings):
    """The committed findings carry the current definition hashes; rerun detect-groupings if not."""
    recorded = {f["finding_id"]: f["detected_by"] for f in findings}
    assert {f["finding_id"]: f["detected_by"] for f in detected}.items() <= recorded.items()


def test_detector_skips_excluded_classes(detected, policy):
    excluded = set(policy.detectors.grouping_missing_is_a.exclude_classes)
    assert not {f["corrected_value"] for f in detected} & excluded


def test_detector_findings_are_recorded(detected, findings):
    recorded = {f["finding_id"] for f in findings}
    assert {f["finding_id"] for f in detected} <= recorded


def test_detector_respects_is_a_check(policy):
    registry = GroupingRegistry.from_directory(DEFINITIONS)
    assert grouping_missing_is_a(registry, policy, date(2026, 12, 12), is_a=lambda e, c: True) == []


def test_link_examples(tmp_path):
    src = DEFINITIONS / "AcidAnionGroupingClass-alpha_amino_acid_anion.yaml"
    path = tmp_path / src.name
    path.write_text(re.sub(r"\n  upstream_finding: \S+", "", src.read_text()))
    fs = [{"finding_id": "chemrof.finding:aaaa", "defect_type": "MISSING_IS_A", "record": "CHEBI:144484",
           "corrected_value": "CHEBI:33558"}]
    assert link_examples(tmp_path, fs) == 1
    ex = {e["example_entity"]: e for e in yaml.safe_load(path.read_text())["classification_examples"]}
    assert ex["CHEBI:144484"]["upstream_finding"] == "chemrof.finding:aaaa"


# --- CLI ------------------------------------------------------------------------------

def test_cli_validate():
    result = runner.invoke(app, ["findings", "validate", "--findings-dir", str(FINDINGS_DIR), "--policy", str(POLICY_PATH)])
    assert result.exit_code == 0, result.output
    assert "0 problems" in result.output


def test_cli_validate_fails_on_bad_id(workspace):
    path = workspace / "findings" / "wikidata.tsv"
    path.write_text(path.read_text().replace("chemrof.finding:", "chemrof.finding:zz", 1))
    result = runner.invoke(app, ["findings", "validate", "--findings-dir", str(workspace / "findings"),
                                 "--policy", str(POLICY_PATH)])
    assert result.exit_code == 1
    assert "does not match its content" in result.output


def test_cli_ids_repairs(workspace):
    path = workspace / "findings" / "wikidata.tsv"
    original = path.read_text()
    path.write_text(original.replace("chemrof.finding:", "chemrof.finding:zz", 1))
    result = runner.invoke(app, ["findings", "ids", "--findings-dir", str(workspace / "findings"), "--policy", str(POLICY_PATH)])
    assert result.exit_code == 0, result.output
    assert "1 IDs set" in result.output
    assert path.read_text() == original


def test_cli_kgcl(tmp_path):
    result = runner.invoke(app, ["findings", "kgcl", "--findings-dir", str(FINDINGS_DIR), "--policy", str(POLICY_PATH),
                                 "-o", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert (tmp_path / "chebi" / "heme.kgcl").exists()


def test_cli_summary():
    result = runner.invoke(app, ["findings", "summary", "--findings-dir", str(FINDINGS_DIR), "--policy", str(POLICY_PATH)])
    assert result.exit_code == 0, result.output
    assert "wikidata\tSTALE_OR_WRONG_MAPPING\tNOT_REPORTED\t1" in result.output
    assert result.output.strip().splitlines()[-1].startswith("total")


def test_cli_summary_by_confidence():
    result = runner.invoke(app, ["findings", "summary", "--by", "confidence", "--findings-dir", str(FINDINGS_DIR),
                                 "--policy", str(POLICY_PATH)])
    assert result.exit_code == 0, result.output
    assert "SUSPECTED\t" in result.output


def test_cli_detect_groupings_is_idempotent(workspace, findings):
    args = ["findings", "detect-groupings", "--definitions", str(DEFINITIONS), "--verified", "2026-12-12",
            "--findings-dir", str(workspace / "findings"), "--policy", str(POLICY_PATH), "--no-link"]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert " 0 new" in result.output
    policy = FindingsPolicy.load(POLICY_PATH)
    assert len(load_all(workspace / "findings", policy)) == len(findings)


def test_cli_detect_groupings_needs_a_date(workspace):
    result = runner.invoke(app, ["findings", "detect-groupings", "--findings-dir", str(workspace / "findings"), "--no-link"])
    assert result.exit_code != 0


def test_withdrawn_findings_need_a_reason_and_are_never_requested(policy, tmp_path):
    findings = [f for f in read_findings(FINDINGS_DIR / "chebi.tsv", policy) if f["report_status"] == "WITHDRAWN"]
    assert findings
    without = {k: v for k, v in findings[0].items() if k != "status_reason"}
    assert "a withdrawn finding needs a status_reason" in validate_finding(without, policy)
    confirmed = [{**f, "confidence": "CONFIRMED"} for f in findings]
    written, _ = render_all(confirmed, policy, tmp_path, FINDINGS_DIR)
    assert written == []
