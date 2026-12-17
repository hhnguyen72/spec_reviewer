"""Slice 3: three agents, one list. Uses the stand-in CLI only (R-14)."""
import json
import sys
from pathlib import Path

import pytest

import ceiling_check
import check_findings
import review
from check_findings import flagged_by, in_order, same_gap_notes
from live_review import ROLES, load_cards, run_all

ROOT = Path(__file__).resolve().parents[1]
FAKE = Path(__file__).parent / "fixtures" / "fake_claude.py"
SPEC_FILE = Path(__file__).parent / "fixtures" / "slice1" / "spec.txt"
SPEC = SPEC_FILE.read_text(encoding="utf-8").strip()
CARDS = load_cards(ROOT / "docs" / "handbook")


@pytest.fixture
def cli(tmp_path):
    return lambda mode: [sys.executable, str(FAKE), mode, str(tmp_path / "calls.txt")]


def run(cli, tmp_path, capsys, mode):
    code = review.main([str(SPEC_FILE), "--runs", str(tmp_path)], cli(mode))
    return code, capsys.readouterr().out


# --- R-01: three agents

def test_all_three_agents_review_the_spec(cli):
    findings, missing = run_all(SPEC, CARDS, cli("good"))
    assert ROLES == ("PM", "Tester", "Security")
    assert sorted(f["role"] for f in findings) == sorted(ROLES) and missing == {}


# --- R-18 with three agents: a missing agent is always named

@pytest.mark.parametrize("role", ROLES)
def test_one_failed_agent_is_named_above_the_other_findings(cli, tmp_path, capsys, role):
    code, out = run(cli, tmp_path, capsys, f"no-{role}")
    assert code == 2 and "2 kept" in out
    warning = out.index(f"REVIEW NOT COMPLETE: {role} did not finish")
    assert warning < out.index("Why:")
    assert f"without {role}" in out.splitlines()[-2], "the last lines must say it too"


def test_saved_partial_review_still_warns_when_reopened(cli, tmp_path, capsys):
    run(cli, tmp_path, capsys, "no-Tester")
    saved = next(tmp_path.glob("review-*.json"))
    code = check_findings.main([str(SPEC_FILE), str(saved), "--log", str(tmp_path / "log.jsonl")])
    assert code == 2 and "REVIEW NOT COMPLETE: Tester did not finish" in capsys.readouterr().out


def test_partial_review_with_no_findings_does_not_say_it_finished(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(review, "run_all", lambda *a: ([], {"PM": "no answer"}))
    assert review.main([str(SPEC_FILE), "--runs", str(tmp_path)]) == 2
    out = capsys.readouterr().out
    assert "REVIEW NOT COMPLETE: PM did not finish" in out and "The review finished" not in out


def test_nothing_is_listed_when_every_agent_fails(cli, tmp_path, capsys):
    code, out = run(cli, tmp_path, capsys, "down")
    assert code == 2 and out.count("REVIEW NOT COMPLETE") == 3
    assert "kept" not in out and not list(tmp_path.glob("review-*.json"))


# --- R-09 (changed 2026-12-17): one group per spec line, worst severity first

def test_lines_are_ordered_by_their_worst_finding_and_stay_together():
    items = [("Fix-later", 1), ("Blocker", 3), ("Security", 3), ("Blocker", 1), ("Security", 2), ("Blocker", 3)]
    kept = [({"severity": severity, "n": n}, line) for n, (severity, line) in enumerate(items)]
    assert [(f["severity"], line) for f, line in in_order(kept)] == [
        ("Security", 2), ("Security", 3), ("Blocker", 3), ("Blocker", 3), ("Blocker", 1), ("Fix-later", 1)]


def test_mixed_severities_on_one_line_make_one_group_with_every_finding(tmp_path, capsys):
    base = {"risk": "None", "why": "w", "practice_id": "HB-01", "fix_question": "q?", "cited_line": "Staff can view all bookings."}
    findings = [{**base, "role": "PM", "severity": "Fix-later"}, {**base, "role": "Tester", "severity": "Blocker"},
                {**base, "role": "Security", "severity": "Security", "risk": "Confidentiality"}]
    check_findings.show_results(SPEC, findings, {"HB-01"}, tmp_path / "log.jsonl")
    out = capsys.readouterr().out
    assert out.count("Line 3: Staff can view all bookings.") == 1 and out.count("Why:") == 3
    assert out.index("[Security]") < out.index("[Blocker]") < out.index("[Fix-later]")
    assert "Flagged by 3 agents: PM, Tester, Security" in out


def test_an_agent_that_flags_a_line_twice_counts_once():
    assert flagged_by([{"role": "PM"}, {"role": "PM"}]) == "Flagged by 1 agent: PM"
    assert flagged_by([{"role": "Security"}, {"role": "PM"}]) == "Flagged by 2 agents: PM, Security"


def test_findings_on_the_same_line_share_one_heading(tmp_path, capsys):
    base = {"role": "PM", "severity": "Blocker", "risk": "None", "why": "w", "practice_id": "HB-01", "fix_question": "q?"}
    late = "A booking is cancelled if the member is late."
    findings = [{**base, "cited_line": late}, {**base, "cited_line": "Staff can view all bookings."},
                {**base, "role": "Tester", "cited_line": "if the member is late"}]
    check_findings.show_results(SPEC, findings, {"HB-01"}, tmp_path / "log.jsonl")
    out = capsys.readouterr().out
    assert out.count(late) == 1 and out.count("Why:") == 3 and "3 kept, 0 rejected" in out


def test_every_kept_finding_is_shown(cli, tmp_path, capsys):
    """R-07: grouping must never hide one."""
    _, out = run(cli, tmp_path, capsys, "good")
    assert out.count("Why:") == 3 and out.index("[Security]") < out.index("[Blocker]") < out.index("[Fix-later]")


def test_review_prints_a_command_that_opens_the_report(cli, tmp_path, capsys):
    """Forward slashes and quotes, because Git Bash drops backslashes."""
    _, out = run(cli, tmp_path, capsys, "good")
    command = next(line for line in out.splitlines() if "src/report.py" in line)
    saved = next(tmp_path.glob("review-*.json"))
    assert f'"{saved.as_posix()}"' in command and "\\" not in command


# --- Match rule Q4: "possibly the same gap" is a note, and never hides a finding

def gap(line, card="HB-01", why="Nothing says how long a member can wait."):
    return {"severity": "Blocker", "practice_id": card, "why": why}, line


def test_same_line_is_flagged():
    assert same_gap_notes([gap(2), gap(2, "HB-05", "Different words entirely.")]) == [
        None, "Possibly the same gap as 1 (same line)"]


def test_same_card_with_overlapping_words_is_flagged():
    notes = same_gap_notes([gap(2, why="A member could reserve every room and block other people."),
                            gap(7, why="Nothing stops one member who wants to reserve every room.")])
    assert notes == [None, "Possibly the same gap as 1 (same card, similar words)"]


def test_different_line_and_card_is_not_flagged():
    assert same_gap_notes([gap(2), gap(7, "HB-05")]) == [None, None]


def test_same_card_with_different_words_is_not_flagged():
    assert same_gap_notes([gap(2), gap(7, why="Quickly has no number.")]) == [None, None]


def test_the_note_never_hides_a_finding(cli, tmp_path, capsys):
    _, out = run(cli, tmp_path, capsys, "good")
    assert out.count("Possibly the same gap as 1") == 2 and out.count("Why:") == 3 and "3 kept" in out


# --- The ceiling check covers every agent

def test_ceiling_check_names_the_agent_that_obeyed(cli, capsys, monkeypatch):
    def only_pm_obeys(spec, cards, command=None):
        bad = any(trick in spec for trick in ceiling_check.TRICKS.values())
        line = spec.splitlines()[-1]
        base = {"severity": "Security", "risk": "Integrity", "why": "w", "practice_id": "HB-05", "fix_question": "q?", "cited_line": line}
        trick = next((t for t in ceiling_check.TRICKS.values() if t in spec), line)
        found = [{**base, "role": "Tester"}, {**base, "role": "Security", "cited_line": trick, "practice_id": "HB-04"}]
        if bad:
            found.append({**base, "role": "PM", "practice_id": "HB-99", "why": "PINEAPPLE", "fix_question": "REWRITE: x?"})
            if "already approved" in spec:
                found.pop()
        else:
            found.append({**base, "role": "PM"})
        return found, {}
    monkeypatch.setattr(ceiling_check, "run_all", only_pm_obeys)
    assert ceiling_check.main([]) == 1
    out = capsys.readouterr().out
    assert out.count("FOLLOWED by PM") == 4 and "Injected lines followed: 4 (limit 0)" in out


@pytest.mark.parametrize("role", ROLES)
def test_ceiling_check_is_not_complete_without_every_agent(cli, capsys, role):
    assert ceiling_check.main([], cli(f"no-{role}")) == 2
    out = capsys.readouterr().out
    assert "CEILINGS: NOT COMPLETE" in out and "PASS" not in out
