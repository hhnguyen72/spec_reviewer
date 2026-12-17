"""Slice 4 (draft): the HTML report. No live calls, no browser needed."""
import json
import re
from pathlib import Path

import report

SPEC = "Title line\nA booking  is cancelled if the member is late.\nStaff can view all bookings.\nLast line"
CARDS = {"HB-01": "Make it measurable: replace judgment words.", "HB-05": "Name who can see it: say which role."}


def finding(**changes):
    return {"role": "Tester", "severity": "Blocker", "risk": "None", "cited_line": "A booking is cancelled if the member is late.",
            "why": "Nobody can test late.", "practice_id": "HB-01", "fix_question": "How late is late?", **changes}


def page(*findings, spec=SPEC, missing=None):
    return report.build(spec, list(findings), CARDS, missing or {})


def test_spec_text_is_never_run_as_html_or_script():
    nasty = '<script>alert(1)</script><img src=x onerror=alert(2)> & "quotes"'
    html = page(finding(cited_line=nasty, why=nasty, fix_question=nasty + "?", role="Security"), spec=nasty,
                missing={nasty: nasty})
    assert "<script" not in html and "<img" not in html
    assert "&lt;script&gt;" in html
    assert "default-src 'none'" in html, "even if something slips through, the browser must block it"


def test_rejected_text_is_escaped_too():
    html = page(finding(cited_line="<b>made up</b>"))
    assert "<b>made up</b>" not in html and "&lt;b&gt;made up&lt;/b&gt;" in html


def test_hidden_characters_are_removed():
    assert "\u202e" not in page(finding(why="abc\u202edef")) and "\x1b" not in page(finding(why="\x1b[2J"))


def test_cited_line_is_highlighted_in_the_spec_and_beside_the_finding():
    html = page(finding())
    assert html.count("<mark>A booking  is cancelled if the member is late.</mark>") == 2
    assert "<mark>Staff" not in html


def test_only_the_quoted_part_is_highlighted():
    assert "A booking  is cancelled if <mark>the member is late</mark>." in page(finding(cited_line="the member is late"))


def test_overlapping_quotes_give_one_clean_highlight():
    html = page(finding(cited_line="is cancelled if the member"), finding(cited_line="the member is late"))
    assert "A booking  <mark>is cancelled if the member is late</mark>." in html


def test_every_finding_shows_its_line_why_card_and_question_in_that_order():
    html = page(finding(), finding(role="Security", severity="Security", risk="Confidentiality", cited_line="Staff can view all bookings.",
                                   why="Everyone sees everything.", practice_id="HB-05", fix_question="Who needs it?"))
    assert html.count('class="finding"') == 2
    body = html[html.index('id="findings"'):]
    order = [body.index(t) for t in ("<mark>Staff", "Everyone sees everything.", "Name who can see it", "Who needs it?",
                                     "<mark>A booking", "Nobody can test late.", "Make it measurable", "How late is late?")]
    assert order == sorted(order)


def test_risk_is_shown_only_when_there_is_one():
    assert "Risk: Integrity" in page(finding(severity="Security", risk="Integrity"))
    assert "Risk:" not in page(finding())


def test_possible_duplicates_are_noted_and_both_stay():
    html = page(finding(), finding(role="PM"))
    assert html.count("Possibly the same gap as 1 (same line)") == 1 and html.count('class="finding"') == 2


def test_missing_agent_is_shown_before_anything_else():
    html = page(finding(), missing={"Security": "no answer"})
    assert html.index("Review not complete") < html.index('id="findings"') and "Security did not finish" in html


def test_empty_review_is_only_called_finished_when_it_was():
    assert "The review finished and reported no findings" in page()
    assert "The review finished" not in page(missing={"PM": "no answer"})


def test_every_link_goes_somewhere_on_the_page():
    html = page(finding(), finding(cited_line="Staff can view all bookings."))
    ids = set(re.findall(r'id="([^"]+)"', html))
    assert set(re.findall(r'href="#([^"]+)"', html)) <= ids and 'href="http' not in html


def test_program_writes_the_page(tmp_path, capsys):
    spec, saved, out = tmp_path / "s.txt", tmp_path / "r.json", tmp_path / "out.html"
    spec.write_text(SPEC, encoding="utf-8")
    saved.write_text(json.dumps({"findings": [finding()], "missing": {}}), encoding="utf-8")
    assert report.main([str(spec), str(saved), "--out", str(out), "--no-open"]) == 0
    assert "Nobody can test late." in out.read_text(encoding="utf-8")


def test_unreadable_review_writes_no_page(tmp_path, capsys):
    spec, saved, out = tmp_path / "s.txt", tmp_path / "r.json", tmp_path / "out.html"
    spec.write_text(SPEC, encoding="utf-8")
    saved.write_text("broken", encoding="utf-8")
    assert report.main([str(spec), str(saved), "--out", str(out), "--no-open"]) == 2
    assert not out.exists() and "REVIEW NOT COMPLETE" in capsys.readouterr().out
