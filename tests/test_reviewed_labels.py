"""Reviewed class membership labels: file format, policy checks and weighted scoring."""

import pytest
from typer.testing import CliRunner

from chemrof.cli.main import app
from chemrof.conventions import CONVENTIONS, DERIVED_OPTIONS, ConventionSettings
from chemrof.grouping.evaluate import GroupingRegistry
from chemrof.reviewed_labels import LabelPolicy, columns, derive, disagreements, judged_structures, read_answers, read_labels, resolve, validate_labels, weighted_counts, write_labels

STRATA = ["AGREED_MEMBER", "APPARENT_FALSE_POSITIVE", "APPARENT_FALSE_NEGATIVE"]


@pytest.fixture(scope="module")
def policy() -> LabelPolicy:
    return LabelPolicy.load()


@pytest.fixture
def label(policy) -> dict:
    return {"class_id": "CHEBI:30879", "class_label": "alcohol", "molecule": "CHEBI:16236", "molecule_label": "ethanol",
            "smiles": "CCO", "source_label": "MEMBER", "stratum": "AGREED_MEMBER", "stratum_size": 10, "split": "train",
            "verdict": "IN", "reason": "hydroxy group on a saturated carbon", "confidence": "HIGH", "basis": "TEXT_DEFINITION",
            "reviewer": next(iter(policy.reviewers)), "reviewed_on": "2026-12-23", "review_status": "AGENT_REVIEWED"}


def test_round_trip(tmp_path, label):
    rows = [{**label, "spot_check": True}]
    write_labels(tmp_path / "x.tsv", rows)
    assert read_labels(tmp_path / "x.tsv") == rows
    assert (tmp_path / "x.tsv").read_text().split("\n")[0].split("\t") == columns()


@pytest.mark.parametrize("change,problem", [
    ({}, None),
    ({"verdict": "MAYBE"}, "MAYBE"),
    ({"verdict": "CONVENTION"}, "if and only if"),
    ({"convention": "CHARGE_STATE"}, "if and only if"),
    ({"verdict": "CONVENTION", "convention": "NO_SUCH"}, "not known"),
    ({"reviewer": "nobody"}, "not in the policy"),
])
def test_validation(label, policy, change, problem):
    problems = validate_labels([{**label, **change}], policy)
    assert (problems == []) if problem is None else any(problem in p for p in problems)


def test_duplicate_labels_are_reported(label, policy):
    assert any("twice" in p for p in validate_labels([label, label], policy))


def _row(molecule, stratum, size, verdict, split="train"):
    return {"molecule": molecule, "stratum": stratum, "stratum_size": size, "split": split, "resolved_verdict": verdict}


def test_undecided_labels_leave_their_share_to_the_decided_ones():
    rows = [_row("a", "AGREED_MEMBER", 10, "IN"), _row("b", "APPARENT_FALSE_POSITIVE", 30, "UNDECIDED"),
            _row("c", "APPARENT_FALSE_POSITIVE", 30, "OUT"), _row("d", "APPARENT_FALSE_POSITIVE", 30, "EXCLUDED")]
    assert weighted_counts(rows, {"a", "b", "c", "d"}, STRATA).fp == 30


def test_a_changed_definition_can_be_scored():
    """Weights belong to the sample, so the labels also score a definition other than the sampled one."""
    rows = [_row("a", "AGREED_MEMBER", 10, "IN"), _row("b", "APPARENT_FALSE_NEGATIVE", 5, "IN")]
    assert weighted_counts(rows, {"a"}, STRATA).fn == 5
    assert weighted_counts(rows, {"a", "b"}, STRATA).f1 == 1


def test_molecules_accepted_outside_the_sample_count():
    """A definition cannot gain by accepting many molecules nobody sampled."""
    rows = [_row("a", "AGREED_MEMBER", 10, "IN"), _row("x", "NEWLY_ACCEPTED", 40, "OUT"), _row("y", "NEAR_NEGATIVE", 0, "OUT")]
    assert weighted_counts(rows, {"a"}, STRATA).fp == 0
    assert weighted_counts(rows, {"a", "x", "y"}, STRATA, {"train": 40}).fp == 40


@pytest.mark.parametrize("setting", CONVENTIONS)
def test_every_convention_is_configurable(setting):
    """Changing a setting changes the derived verdict, from the answers alone."""
    key, options = CONVENTIONS[setting]
    first, second = [o for o in options if (setting, o) not in DERIVED_OPTIONS]
    answers = [{"convention": key, "option": first, "answer": "OUT"}, {"convention": key, "option": second, "answer": "IN"}]
    label = {"verdict": "CONVENTION", "convention": key}
    assert resolve(label, answers, ConventionSettings(**{setting: first}))[0] == ("EXCLUDED" if first == "separate_track" else "OUT")
    assert resolve(label, answers, ConventionSettings(**{setting: second})) == ("IN", f"{setting}={second}")


@pytest.mark.parametrize("scope,verdict", [
    ({"scope": "NEUTRAL", "permanent_ions": "INCLUDED", "zwitterions": "EXCLUDED", "salts": "EXCLUDED"}, "IN"),
    ({"scope": "NEUTRAL", "permanent_ions": "EXCLUDED", "zwitterions": "EXCLUDED", "salts": "EXCLUDED"}, "OUT"),
])
def test_the_recorded_scope_decides_charge_and_the_reviewer_the_structure(scope, verdict):
    choline = {"class_id": "c", "molecule": "m", "smiles": "C[N+](C)(C)CCO", "verdict": "OUT"}
    answers = [{"class_id": "c", "molecule": "m", "convention": "CHARGE_STATE", "option": "agnostic", "answer": "IN"}]
    [row] = derive([choline], answers, ConventionSettings(), {"c": scope})
    assert (row["resolved_verdict"], row["resolved_by"]) == (verdict, "charge=recorded_scope")


def test_charged_molecules_are_weighted_as_their_own_part_of_a_stratum():
    rows = [{**_row("a", "AGREED_MEMBER", 90, "IN"), "part": "uncharged"}, {**_row("b", "AGREED_MEMBER", 10, "OUT"), "part": "charged"},
            {**_row("c", "AGREED_MEMBER", 10, "OUT"), "part": "charged"}]
    assert weighted_counts(rows, {"a", "b", "c"}, STRATA).precision == 0.9


def test_one_convention_that_excludes_is_enough():
    answers = [{"convention": "CHARGE_STATE", "option": "follow_source_split", "answer": "IN"},
               {"convention": "SALT_OR_MIXTURE", "option": "exclude", "answer": "OUT"}]
    assert resolve({"verdict": "IN"}, answers, ConventionSettings(charge="follow_source_split", salts_and_mixtures="exclude"))[0] == "OUT"


def test_config_file_uses_the_approved_defaults():
    assert ConventionSettings.load().options == ConventionSettings().options


def test_every_open_question_has_an_answer_for_every_option(policy):
    answers = {(a["class_id"], a["molecule"], a["convention"], a["option"]) for a in read_answers(policy.answers)}
    for row in read_labels(policy.labels):
        if row["verdict"] == "CONVENTION" and row["stratum"] != "NEWLY_ACCEPTED" and row["class_id"] not in policy.class_guidance:
            setting, options = next((s, o) for s, (k, o) in CONVENTIONS.items() if k == row["convention"])
            for option, rule in options.items():
                assert not rule or (setting, option) in DERIVED_OPTIONS or (row["class_id"], row["molecule"], row["convention"], option) in answers


def test_committed_labels_are_valid():
    result = CliRunner().invoke(app, ["labels", "validate"])
    assert result.exit_code == 0, result.output


def test_the_list_of_contradicted_labels_is_current(policy):
    """A definition that contradicts a label must say so in disagreements.tsv; run `chemrof labels disagreements` if this fails."""
    judged = judged_structures(read_answers(policy.answers), ConventionSettings.load("config.yaml"))
    found = disagreements(read_labels(policy.labels), judged, GroupingRegistry.from_directory("src/data/examples/valid"), policy)
    assert found == read_labels(policy.disagreements)


def test_disagreements_kept_on_purpose_still_occur(policy):
    listed = {(r["class_id"], r["molecule"]): r for r in read_labels(policy.disagreements)}
    for c, kept in policy.kept_disagreements.items():
        for m in kept.molecules:
            assert listed[c, m]["handling"] == "KEPT" and listed[c, m]["note"] == kept.reason


def test_disagreements_are_found_in_both_directions(policy, label):
    registry = GroupingRegistry([{"id": "CHEBI:30879", "type": "GroupingBySmarts", "genus": "CHEBI:23367", "smarts_string": "[OX2H1]"}])
    rows = [{**label, "resolved_verdict": v, "molecule": m, "smiles": s} for m, s, v in (
        ("right", "CCO", "IN"), ("wrongly accepted", "CO", "OUT"), ("wrongly rejected", "CC", "IN"), ("undecided", "CC", "UNDECIDED"))]
    found = disagreements(rows, {}, registry, policy)
    assert [(r["molecule"], r["definition_verdict"], r["handling"]) for r in found] == [("wrongly accepted", "IN", "OPEN"), ("wrongly rejected", "OUT", "OPEN")]
