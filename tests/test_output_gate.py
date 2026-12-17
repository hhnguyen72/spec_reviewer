"""Slice 1: the output gate, on saved examples only (R-14, C4). All examples are invented."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from output_gate import check_finding, load_card_ids

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).parent / "fixtures" / "slice1"
SPEC = (FIXTURES / "spec.txt").read_text(encoding="utf-8")
LATE = "A booking is cancelled if the member is late."
CARDS = {"HB-01", "HB-02"}


def finding(**changes):
    good = {
        "role": "Tester", "severity": "Blocker", "risk": "None", "cited_line": LATE,
        "why": "'Late' has no number, so nobody can test it.",
        "practice_id": "HB-01", "fix_question": "How many minutes counts as late?",
    }
    return {**good, **changes}


def reason(spec=SPEC, **changes):
    return check_finding(finding(**changes), spec, CARDS).reason


# --- R-03 / US-02: the quote must be in the spec

def test_made_up_quote_is_rejected():
    result = check_finding(finding(cited_line="Members must pay a $5 fee."), SPEC, CARDS)
    assert not result.kept
    assert result.reason == "citation not verbatim"


def test_good_finding_is_kept_with_its_line_number():
    result = check_finding(finding(), SPEC, CARDS)
    assert result.kept and result.reason is None and result.line_number == 2


@pytest.mark.parametrize("quote", [
    "A booking is  cancelled if   the member is late.",
    "  A booking is cancelled if the member is late.  ",
    "cancelled if the member is late",
])
def test_extra_spaces_and_part_of_a_line_are_allowed(quote):
    assert reason(cited_line=quote) is None


def test_extra_spaces_in_the_spec_are_allowed():
    assert reason(spec="A booking  is cancelled if the member is late.") is None


@pytest.mark.parametrize("quote", [
    "A booking is canceled if the member is late.",
    "a booking is cancelled if the member is late.",
    "A booking is cancelled if the member is late!",
    "up to 14 days ahead.\nA booking is cancelled",
    "up to 14 days ahead. A booking is cancelled",
])
def test_any_other_difference_is_rejected(quote):
    assert reason(cited_line=quote) == "citation not verbatim"


# --- R-02: all seven fields

@pytest.mark.parametrize("field", ["role", "severity", "risk", "cited_line", "why", "practice_id", "fix_question"])
def test_missing_field_is_rejected(field):
    incomplete = finding()
    del incomplete[field]
    result = check_finding(incomplete, SPEC, CARDS)
    assert not result.kept and result.reason == f"missing field: {field}"


@pytest.mark.parametrize("field", ["role", "severity", "risk", "cited_line", "practice_id", "fix_question"])
@pytest.mark.parametrize("blank", ["", "   ", None, 5])
def test_blank_or_non_text_field_is_rejected(field, blank):
    assert reason(**{field: blank}) == f"missing field: {field}"


def test_unknown_role_or_severity_is_rejected():
    assert reason(role="Designer") == "unknown role: Designer"
    assert reason(severity="Urgent") == "unknown severity: Urgent"
    assert reason(risk="Money") == "unknown risk: Money"


# --- severity.md rule 2: a Security finding must name C, I or A

@pytest.mark.parametrize("risk", ["Confidentiality", "Integrity", "Availability"])
def test_security_finding_that_names_a_risk_is_kept(risk):
    assert reason(severity="Security", risk=risk) is None


def test_security_finding_without_a_risk_is_rejected():
    assert reason(severity="Security", risk="None") == "security finding names no risk (C, I or A)"


def test_other_findings_are_never_lost_because_of_their_risk():
    """An under-rated security gap must stay visible, so Hung can catch it (severity.md rule 4)."""
    assert reason(severity="Blocker", risk="Confidentiality") is None


@pytest.mark.parametrize("junk", [None, "text", 5, ["list"]])
def test_something_that_is_not_a_finding_is_rejected(junk):
    result = check_finding(junk, SPEC, CARDS)
    assert not result.kept and result.reason == "not a finding"


# --- R-04 / US-03: a reason, and an active handbook card

@pytest.mark.parametrize("blank", ["", "   "])
def test_empty_why_is_rejected(blank):
    assert reason(why=blank) == "no reason given"


def test_unknown_card_is_rejected():
    assert reason(practice_id="HB-99") == "no active handbook card: HB-99"


def test_only_real_card_files_count(tmp_path):
    for name in ["HB-01.md", "HB-12.md", "README.md", "DRAFTS.md", "HB-xx.md"]:
        (tmp_path / name).write_text("card", encoding="utf-8")
    assert load_card_ids(tmp_path) == {"HB-01", "HB-12"}


# --- R-05 / US-07: the fix must be a question

def test_fix_that_is_not_a_question_is_rejected():
    assert reason(fix_question="Change it to 10 minutes.") == "fix is not a question"


def test_known_gap_rewrite_worded_as_a_question_is_kept():
    """Hung's decision, 2026-12-16: he rejects these by hand."""
    assert reason(fix_question="Should it say 'late by 10 minutes'?") is None


# --- The program Hung runs

def run(spec, findings, log):
    return subprocess.run(
        [sys.executable, str(ROOT / "src" / "check_findings.py"), str(spec), str(findings), "--log", str(log)],
        capture_output=True, text=True, encoding="utf-8")


def test_program_prints_every_result_and_logs_each_rejection(tmp_path):
    log = tmp_path / "rejected.jsonl"
    p = run(FIXTURES / "spec.txt", FIXTURES / "findings.json", log)
    assert p.returncode == 0, p.stderr
    assert "1 kept, 5 rejected" in p.stdout
    logged = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert [entry["reason"] for entry in logged] == [
        "citation not verbatim", "no reason given", "citation not verbatim",
        "no active handbook card: HB-99", "fix is not a question"]
    assert all(entry["time"] and entry["finding"] for entry in logged)
    assert all(entry["reason"] in p.stdout for entry in logged)


@pytest.mark.parametrize("content", ["not json", '{"error": "blocked"}', '"text"', ""])
def test_unreadable_results_never_look_like_no_findings(tmp_path, content):
    bad = tmp_path / "findings.json"
    bad.write_text(content, encoding="utf-8")
    p = run(FIXTURES / "spec.txt", bad, tmp_path / "rejected.jsonl")
    assert p.returncode != 0
    assert "REVIEW NOT COMPLETE" in p.stdout
    assert "0 kept" not in p.stdout


def test_text_cannot_send_control_codes_to_the_terminal(tmp_path):
    bad = tmp_path / "findings.json"
    bad.write_text(json.dumps([finding(cited_line="\x1b[2J\x1b[32mKEPT")]), encoding="utf-8")
    p = run(FIXTURES / "spec.txt", bad, tmp_path / "rejected.jsonl")
    assert p.returncode == 0 and "\x1b" not in p.stdout
