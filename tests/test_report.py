"""Slice 4: the HTML report. No live calls, no browser needed."""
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
    # Changed 2026-12-17: the folded row now previews the worst finding's question (Hung,
    # design board Q1), so the order is checked inside each finding, after its line.
    body = html[html.index('id="findings"'):]
    body = re.sub(r"<summary>.*?</summary>", "", body)
    order = [body.index(t) for t in ("<mark>Staff", "Everyone sees everything.", "Name who can see it", "Who needs it?",
                                     "<mark>A booking", "Nobody can test late.", "Make it measurable", "How late is late?")]
    assert order == sorted(order)


def test_three_findings_on_one_line_make_one_group_and_all_stay():
    html = page(finding(role="PM", severity="Fix-later"), finding(),
                finding(role="Security", severity="Security", risk="Integrity"))
    assert html.count('class="group"') == 1 and html.count('class="finding"') == 3
    assert "Flagged by 3 agents: PM, Tester, Security" in html
    body = html[html.index('id="findings"'):]
    assert body.index(">Security<") < body.index(">Blocker<") < body.index(">Fix-later<")


def test_a_line_with_a_security_finding_comes_before_an_earlier_line_without_one():
    html = page(finding(), finding(cited_line="Staff can view all bookings."),
                finding(cited_line="Staff can view all bookings.", severity="Security", risk="Confidentiality"))
    assert html.index('id="group-3"') < html.index('id="group-2"') and html.count('class="finding"') == 3


def test_each_spec_line_links_to_the_one_group_with_all_its_findings():
    html = page(finding(severity="Fix-later"), finding(severity="Security", risk="Integrity"))
    assert html.count('href="#group-2"') == 1 and html.count('id="group-2"') == 1 and ">2 findings<" in html


def test_program_says_when_an_agent_is_missing(tmp_path, capsys):
    spec, saved, out = tmp_path / "s.txt", tmp_path / "r.json", tmp_path / "out.html"
    spec.write_text(SPEC, encoding="utf-8")
    saved.write_text(json.dumps({"findings": [finding()], "missing": {"PM": "no answer"}}), encoding="utf-8")
    assert report.main([str(spec), str(saved), "--out", str(out), "--no-open"]) == 2
    assert out.exists() and "REVIEW NOT COMPLETE: PM did not finish" in capsys.readouterr().out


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


def test_page_has_a_light_dark_switch_that_needs_no_script():
    html = page(finding())
    assert '<input type="checkbox" id="mode"' in html and '<label for="mode"' in html
    assert ":root:has(#mode:checked)" in html, "the switch must change the colours"
    assert "<script" not in html and "default-src 'none'" in html


def test_each_finding_has_a_tag_for_its_agent():
    html = page(finding(role="PM"), finding(), finding(role="Security", severity="Security", risk="Integrity"))
    for role in ("pm", "tester", "security"):
        assert html.count(f'class="tag role-{role}"') == 1
    assert '<span class="tag role-pm">PM</span>' in html


# --- Themes by practice card (code only, no AI): agreed by Hung 2026-12-17

def test_theme_summary_counts_each_card_once_and_links_to_its_lines():
    html = page(finding(), finding(role="PM"), finding(cited_line="Staff can view all bookings.", practice_id="HB-05"))
    themes = html[html.index('id="themes"'):html.index("</nav>")]
    assert themes.count("HB-01") == 1 and themes.count("HB-05") == 1
    assert "2 findings" in themes and "1 finding" in themes
    assert themes.index("HB-01") < themes.index("HB-05"), "most used first"
    assert 'href="#finding-1"' in themes and 'href="#finding-3"' in themes
    assert 'id="finding-1"' in html and 'id="finding-3"' in html


def test_theme_summary_comes_before_the_findings_and_hides_none():
    html = page(finding(), finding(practice_id="HB-05"))
    assert html.index('id="themes"') < html.index('class="group"') and html.count('class="finding"') == 2


def test_no_theme_summary_without_findings():
    assert 'id="themes"' not in page()


# --- GitHub style, worst first (Hung, design board 2026-12-17)

def test_lines_open_worst_first_and_a_switch_shows_spec_order():
    html = page(finding(), finding(cited_line="Staff can view all bookings.", severity="Security", risk="Confidentiality"))
    assert '<input type="radio" name="order" id="order-worst" checked' in html and 'id="order-spec"' in html
    assert html.index('id="group-3"') < html.index('id="group-2"'), "worst first in the page itself"
    assert "--spec: 2" in html and "--spec: 3" in html and ":root:has(#order-spec:checked)" in html
    assert "<script" not in html


def test_severity_filter_counts_each_level():
    html = page(finding(), finding(severity="Security", risk="Integrity"), finding(severity="Fix-later"))
    for label in ("All 3", "Security 1", "Blocker 1", "Fix-later 1"):
        assert label in re.sub(r"<[^>]+>", "", html).replace("  ", " ")
    assert 'data-has="security blocker fix-later"' in html


def test_each_severity_is_explained_once():
    html = page(finding())
    assert html.count("can't be built or tested as written") == 1 and html.count("the build can go ahead") == 1


def test_flagged_line_shows_the_lines_around_it():
    html = page(finding(cited_line="Staff can view all bookings."))
    group = html[html.index('id="group-3"'):]
    group = group[:group.index("</article>")]
    assert 'class="context"' in group and "A booking  is cancelled" in group and "Last line" in group


def test_findings_are_folded_under_their_line():
    html = page(finding(), finding(role="PM"))
    group = html[html.index('id="group-2"'):]
    assert group.index("<details") < group.index('class="finding"') and "<details open" not in group


def test_static_report_has_no_decided_counter():
    assert "Decided" not in page(finding())


def test_each_theme_says_what_it_means():
    themes = page(finding())
    themes = themes[themes.index('id="themes"'):themes.index("</nav>")]
    assert "replace judgment words" in themes


def test_the_spec_line_you_are_working_on_lights_up_without_a_script():
    """Hung, 18 Dec: show which spec line you are on (open, hovered or reached with Tab)."""
    html = page(finding(), finding(cited_line="Staff can view all bookings.", severity="Security", risk="Confidentiality"))
    for n in (2, 3):
        for state in ("details[open]", ":hover", ":focus-within"):
            sel = f":root:has(#group-{n}{state if state.startswith(':') else ' ' + state}) #line-{n}"
            assert sel in html, sel
    assert ":root:has(#group-1" not in html, "only flagged lines get a rule"
    assert "position:sticky" in html and "<script" not in html


# --- Help to decide, without AI deciding (Hung, 18 Dec: ideas 2 and 4)

def test_related_lines_share_a_rare_word_and_are_found_by_code():
    spec = "Title\nA member can keep a tool for 7 days.\nMembers can extend a loan online.\nPopular tools can be borrowed for 14 days."
    html = report.build(spec, [finding(cited_line="Popular tools can be borrowed for 14 days.")], CARDS, {})
    group = html[html.index('id="group-4"'):]
    group = group[:group.index("</article>")]
    assert "Also see" in group and 'href="#line-2"' in group, "line 2 shares the word days"
    assert 'href="#line-3"' not in group, "tool and member are in almost every line, so they do not count"


def test_card_example_from_another_topic_is_shown_when_known():
    html = report.build(SPEC, [finding()], CARDS, {}, examples={"HB-01": ("Orders go out quickly.", "Orders go out within 15 minutes.")})
    assert "Orders go out within 15 minutes." in html and "Orders go out quickly." in html
    assert "<script" not in html


def test_reason_chips_are_full_sentences_and_need_no_script():
    html = report.build(SPEC, [finding()], CARDS, {}, decide={"token": "t", "decisions": {}, "errors": {}})
    assert html.count('type="radio" name="preset"') == len(report.REASONS) >= 4
    assert all(len(sentence) >= 15 for sentence in report.REASONS.values())
    assert "<script" not in html


def test_templates_with_a_blank_have_a_number_box_and_need_no_script():
    html = report.build(SPEC, [finding()], CARDS, {}, decide={"token": "t", "decisions": {}, "errors": {}})
    assert 'name="ref"' in html and 'inputmode="numeric"' in html and "<script" not in html


# Added 2026-12-18 (Hung, revision 3): on narrow screens the spec is a side menu,
# opened by a button or a "Line N" link, styled to match the GitHub / SOC look.
def test_narrow_screens_open_the_spec_from_a_button_without_a_script():
    html = page(finding())
    assert 'class="spec-toggle" href="#spec"' in html
    assert "#spec:target" in html and "#spec:has(:target)" in html, "the button and every Line link open it"
    assert "<script" not in html and "default-src 'none'" in html


def test_spec_menu_rules_apply_only_below_desktop_width():
    html = page(finding())
    assert re.search(r"\.spec-toggle,\.spec-close,\.spec-scrim\{display:none\}", html), "hidden on desktop"
    assert re.search(r"@media\(max-width:999px\)\{#spec\{position:fixed", html)
    assert "@media(min-width:1000px){#spec{position:sticky" in html, "desktop keeps the panel beside the findings"


def test_closing_the_spec_menu_keeps_your_place():
    html = page(finding())
    assert 'class="spec-close" href="#reading"' in html and 'class="spec-scrim" href="#reading"' in html
    assert re.search(r"#reading\{position:fixed", html), "a fixed target means closing never scrolls the page"


def test_spec_button_names_the_file_and_counts_lines_and_severities():
    # Two findings on one line, so "flagged" (lines) and the finding count differ.
    html = report.build(SPEC, [finding(), finding(role="PM"), finding(role="Security", severity="Security", risk="Confidentiality",
                                                  cited_line="Staff can view all bookings.", practice_id="HB-05")],
                        CARDS, {}, title="<b>x</b>.txt")
    start = html.index('class="spec-toggle"')
    button = html[start:html.index("</a>", start)]
    assert "&lt;b&gt;x&lt;/b&gt;.txt" in button and "<b>x</b>" not in button
    assert "4 lines" in button and "2 flagged" in button
    assert "sev security" in button and "sev blocker" in button and "sev fix-later" not in button


# Added 2026-12-18 (Hung, revision 4): clearer order wording, keyboard shortcuts,
# and the ORDER / SHOW bar stays in view on phones.
def test_order_switch_says_highest_severity_first():
    html = page(finding())
    assert '<label class="pill" for="order-worst">Highest severity first</label>' in html
    assert "Worst first" not in html


def test_keyboard_shortcuts_work_without_a_script():
    html = page(finding())
    assert 'class="spec-toggle" href="#spec" accesskey="s"' in html and 'class="spec-close" href="#reading" accesskey="x"' in html
    assert 'id="order-worst" checked accesskey="1"' in html and 'id="order-spec" accesskey="2"' in html
    assert 'id="only-all" checked accesskey="a"' in html and 'id="mode" accesskey="m"' in html
    assert "<script" not in html


def test_each_shortcut_key_is_used_once_and_listed():
    html = page(finding(), finding(role="Security", severity="Security", risk="Confidentiality",
                                   cited_line="Staff can view all bookings.", practice_id="HB-05"))
    keys = re.findall(r'accesskey="(.)"', html)
    assert len(keys) == len(set(keys)) == 6
    legend = html[html.index('class="keys"'):]
    assert all(f"<kbd>{k.upper()}</kbd>" in legend for k in keys)


def test_shortcut_list_is_hidden_on_touch_screens():
    assert re.search(r"\.keys\{display:none\}@media\(hover:hover\) and \(pointer:fine\)\{\.keys\{display:", page(finding()))


def test_order_and_show_bar_stays_in_view_on_narrow_screens():
    html = page(finding())
    assert re.search(r"@media\(max-width:999px\)\{[^@]*\.controls\{position:sticky;top:0", html)
    assert re.search(r"@media\(max-width:999px\)\{[^@]*\.group\{scroll-margin-top:", html), "a jump must not hide the line under the bar"
