"""Slice 4: show a saved review as a local web page.

Run:  python src/report.py spec.txt runs/raw/review-....json
Findings are grouped by spec line, and every one is shown (R-07, R-09).
The page has no scripts and loads nothing from the internet.
"""
from __future__ import annotations

import argparse
import re
import sys
import webbrowser
from html import escape
from itertools import groupby
from pathlib import Path

from check_findings import ROOT, by_line, flagged_by, read_inputs, safe, same_gap_notes, show_missing, sort_findings
from live_review import load_cards
from output_gate import spec_lines

HEADINGS = {"Security": "Lines with a Security finding", "Blocker": "Lines with a Blocker", "Fix-later": "Lines to fix later"}
STYLE = """
:root{--page:#f3f5f2;--sheet:#fff;--ink:#1d2b2a;--soft:#586765;--line:#d5dcd8;--mark:#ffe45c;--mark-ink:#1d2b2a;
--security:#a8231c;--blocker:#8a5200;--later:#3f5f6e;--pm:#5b3fb0;--pm-bg:#f1edfb;--tester:#0d6b5c;--tester-bg:#e5f4f0;--sec:#1f5c99;--sec-bg:#e8f0f9;color-scheme:light}
:root:has(#mode:checked){--page:#151c1b;--sheet:#1d2625;--ink:#e6ecea;--soft:#9fb0ad;--line:#34413f;
--mark:#d9bd2e;--mark-ink:#151c1b;--security:#ff9c93;--blocker:#f0b866;--later:#9cc3d4;--pm:#c4b5f5;--pm-bg:#2b2540;--tester:#8fd9c6;--tester-bg:#1c3530;--sec:#9cc5f0;--sec-bg:#1d2c3d;color-scheme:dark}
@media(prefers-color-scheme:dark){:root{--page:#151c1b;--sheet:#1d2625;--ink:#e6ecea;--soft:#9fb0ad;--line:#34413f;
--mark:#d9bd2e;--mark-ink:#151c1b;--security:#ff9c93;--blocker:#f0b866;--later:#9cc3d4;--pm:#c4b5f5;--pm-bg:#2b2540;--tester:#8fd9c6;--tester-bg:#1c3530;--sec:#9cc5f0;--sec-bg:#1d2c3d;color-scheme:dark}
:root:has(#mode:checked){--page:#f3f5f2;--sheet:#fff;--ink:#1d2b2a;--soft:#586765;--line:#d5dcd8;--mark:#ffe45c;--mark-ink:#1d2b2a;
--security:#a8231c;--blocker:#8a5200;--later:#3f5f6e;--pm:#5b3fb0;--pm-bg:#f1edfb;--tester:#0d6b5c;--tester-bg:#e5f4f0;--sec:#1f5c99;--sec-bg:#e8f0f9;color-scheme:light}}
#mode{position:absolute;opacity:0}.switch{float:right;cursor:pointer;font-size:14px;color:var(--soft);border:1px solid var(--line);border-radius:6px;padding:6px 12px;background:var(--sheet)}#mode:focus-visible+header .switch{outline:3px solid var(--mark)}
.to-light{display:none}:root:has(#mode:checked) .to-dark{display:none}:root:has(#mode:checked) .to-light{display:inline}
@media(prefers-color-scheme:dark){.to-dark{display:none}.to-light{display:inline}:root:has(#mode:checked) .to-light{display:none}:root:has(#mode:checked) .to-dark{display:inline}}
@media print{.switch{display:none}}
#themes{background:var(--sheet);border:1px solid var(--line);border-radius:6px;padding:14px 18px;margin-bottom:28px}
#themes h2{font-size:16px;margin:0 0 8px}#themes ul{list-style:none;margin:0;padding:0}#themes li{padding:4px 0;display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline}
.theme{font-weight:600}.count,#themes a{color:var(--soft);font-size:14px}
.who{display:flex;align-items:center;flex-wrap:wrap;gap:6px 10px}.who .level{min-width:0;margin:0}
.tag{display:inline-block;font-size:13px;font-weight:600;line-height:1;padding:5px 10px;border-radius:999px;border:1px solid}
.role-pm{color:var(--pm);background:var(--pm-bg);border-color:var(--pm)}.role-tester{color:var(--tester);background:var(--tester-bg);border-color:var(--tester)}.role-security{color:var(--sec);background:var(--sec-bg);border-color:var(--sec)}
.num{color:var(--soft);font-size:14px}.risk{margin-left:0}
*{box-sizing:border-box}html{scroll-behavior:smooth}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--page);color:var(--ink);font:16px/1.55 "Segoe UI",system-ui,sans-serif}
a{color:inherit}a:focus-visible,summary:focus-visible{outline:3px solid var(--mark);outline-offset:2px}
header{padding:28px 32px 18px;max-width:1280px;margin:auto}h1{font-size:26px;line-height:1.2;margin:0 0 6px}
header p{margin:0;color:var(--soft)}
.warn{max-width:1216px;margin:0 auto 18px;padding:14px 18px;background:var(--sheet);border:2px solid var(--security);border-radius:6px}
.warn h2{margin:0 0 4px;font-size:18px;color:var(--security)}.warn p{margin:4px 0;overflow-wrap:anywhere}
main{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:28px;max-width:1280px;margin:auto;padding:0 32px 48px;align-items:start}
#spec{position:sticky;top:16px;max-height:calc(100vh - 32px);overflow:auto;background:var(--sheet);border:1px solid var(--line);border-radius:6px;padding:16px 0}
#spec h2{font-size:16px;margin:0 18px 8px}ol{list-style:none;margin:0;padding:0}
#spec li{display:grid;grid-template-columns:44px minmax(0,1fr);padding:4px 18px 4px 0;scroll-margin:80px}
#spec li:target{box-shadow:inset 4px 0 0 var(--mark)}
.n{color:var(--soft);text-align:right;padding-right:14px;font-variant-numeric:tabular-nums;user-select:none}
.t{overflow-wrap:anywhere;white-space:pre-wrap}mark{background:var(--mark);color:var(--mark-ink);border-radius:2px;padding:1px 0}
.more{font-size:14px;color:var(--soft);white-space:nowrap}
#findings h2{font-size:20px;margin:0 0 12px}section+section{margin-top:32px}
.level{display:inline-block;min-width:76px;margin-right:10px;font-weight:600}
.level.security{color:var(--security)}.level.blocker{color:var(--blocker)}.level.fix-later{color:var(--later)}
.group{background:var(--sheet);border:1px solid var(--line);border-radius:6px;margin-bottom:16px;scroll-margin:16px}
.cited{margin:0;padding:14px 18px;border-bottom:1px solid var(--line);font-size:17px;overflow-wrap:anywhere}
.cited p{margin:0}.cited a,.cited .by{color:var(--soft);font-size:14px}.cited .by{margin-top:4px}
.finding{padding:14px 18px}.finding+.finding{border-top:1px solid var(--line)}
.finding p{margin:0 0 8px;overflow-wrap:anywhere;max-width:68ch}.finding p:last-child{margin:0}
.who,.card,.note{color:var(--soft);font-size:15px}.risk{color:var(--security);margin-left:10px}.note{font-style:italic}.ask{font-weight:600}
details{margin-top:32px;border-top:1px solid var(--line);padding-top:14px}summary{cursor:pointer}details li{margin:10px 0;overflow-wrap:anywhere}
@media(max-width:820px){header{padding:20px 16px 14px}main{grid-template-columns:minmax(0,1fr);padding:0 16px 32px}.warn{margin:0 16px 16px}
#spec{position:static;max-height:45vh}}
@media print{main{display:block}#spec{position:static;max-height:none;margin-bottom:24px}.group{break-inside:avoid}}
"""


def text(value) -> str:
    """Untrusted text (C2): hidden characters removed, then escaped so it can only be read."""
    return escape(safe(value))


def highlight(line: str, quotes: list[str]) -> str:
    """Marks every quoted part of one spec line. Overlapping quotes become one mark."""
    spans = []
    for quote in quotes:
        words = [re.escape(word) for word in quote.strip(" ").split(" ") if word]
        found = re.search(" +".join(words), line) if words else None
        if found:
            spans.append(found.span())
    out, end = "", 0
    for start, stop in sorted(spans):
        if stop <= end:
            continue
        if start <= end and out.endswith("</mark>"):
            out = out[:-len("</mark>")] + text(line[end:stop]) + "</mark>"
        else:
            out += text(line[end:start]) + "<mark>" + text(line[start:stop]) + "</mark>"
        end = stop
    return out + text(line[end:])


def count(number: int, word: str) -> str:
    return f"{number} {word}" + ("" if number == 1 else "s")


def build(spec: str, findings: list, cards: dict[str, str], missing: dict) -> str:
    lines = spec_lines(spec.rstrip())
    kept, rejected = sort_findings(spec, findings, set(cards))
    groups = by_line(kept)
    quotes = {number: [f["cited_line"] for f in found] for number, found in groups}

    notes = iter(enumerate(same_gap_notes(kept), start=1))
    by_card = {}
    for place, (f, _) in enumerate(kept, start=1):  # same numbers as the findings below
        by_card.setdefault(f["practice_id"], []).append(place)
    themes = ""
    if kept:
        items = "".join(
            f'<li><span class="theme">{text(card)}: {text(cards[card].split(":")[0])}</span> '
            f'<span class="count">{count(len(where), "finding")}</span> '
            + " ".join(f'<a href="#finding-{n}">#{n}</a>' for n in where) + "</li>"
            for card, where in sorted(by_card.items(), key=lambda item: (-len(item[1]), item[0])))
        themes = f'<nav id="themes" aria-label="Themes"><h2>Themes</h2><ul>{items}</ul></nav>'
    sections = []
    for severity, same_rank in groupby(groups, key=lambda group: group[1][0]["severity"]):
        articles = ""
        for number, found in same_rank:
            rows = ""
            for f in found:
                place, note = next(notes)
                risk = f'<span class="risk">Risk: {text(f["risk"])}</span>' if f["risk"] != "None" else ""
                rows += (f'<div class="finding" id="finding-{place}"><p class="who"><span class="level {f["severity"].lower()}">{f["severity"]}</span>'
                         f'<span class="tag role-{f["role"].lower()}">{text(f["role"])}</span><span class="num">#{place}</span>{risk}</p><p>{text(f["why"])}</p>'
                         f'<p class="card">{text(f["practice_id"])}: {text(cards[f["practice_id"]])}</p>'
                         f'<p class="ask">{text(f["fix_question"])}</p>'
                         + (f'<p class="note">{text(note)}</p>' if note else "") + "</div>")
            articles += (f'<article class="group" id="group-{number}"><div class="cited"><a href="#line-{number}">Line {number}</a>'
                         f'<p>{highlight(lines[number - 1], quotes[number])}</p><p class="by">{flagged_by(found)}</p></div>{rows}</article>')
        sections.append(f'<section class="{severity.lower()}"><h2>{HEADINGS[severity]}</h2>{articles}</section>')

    rows = []
    for number, line in enumerate(lines, start=1):
        about = quotes.get(number, [])
        link = f' <a class="more" href="#group-{number}">{count(len(about), "finding")}</a>' if about else ""
        rows.append(f'<li id="line-{number}"><span class="n">{number}</span><span class="t">{highlight(line, about)}{link}</span></li>')

    warning = ""
    if missing:
        warning = ('<div class="warn" role="alert"><h2>Review not complete</h2>'
                   + "".join(f"<p>{text(role)} did not finish. Reason: {text(why)}</p>" for role, why in missing.items()) + "</div>")
    if not sections:
        sections = ["<p>The review finished and reported no findings.</p>" if not missing and not rejected
                    else "<p>No findings to show.</p>"]
    if rejected:
        sections.append(f"<details><summary>{count(len(rejected), 'finding')} thrown out by the checks</summary><ul>" + "".join(
            f'<li>{text(reason)}: {text(f.get("cited_line", "(no quote)") if isinstance(f, dict) else "(no quote)")}</li>'
            for f, reason in rejected) + "</ul></details>")

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Spec review</title><style>{STYLE}</style></head><body>
<input type="checkbox" id="mode" aria-label="Switch between light and dark">
<header><label for="mode" class="switch"><span class="to-dark">Dark mode</span><span class="to-light">Light mode</span></label><h1>Spec review</h1><p>{count(len(kept), "finding")} on {count(len(quotes), "line")}. You decide every one.</p></header>
{warning}<main><div id="spec" tabindex="0"><h2>Your spec</h2><ol>{"".join(rows)}</ol></div>
<div id="side">{themes}<div id="findings">{"".join(sections)}</div></div></main></body></html>
"""


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Show a saved review as a local web page.")
    ap.add_argument("spec", type=Path)
    ap.add_argument("review", type=Path)
    ap.add_argument("--out", type=Path, help="default: next to the review file")
    ap.add_argument("--no-open", action="store_true")
    args = ap.parse_args(argv)
    try:
        spec, findings, missing = read_inputs(args.spec, args.review)
    except (OSError, ValueError) as error:
        print(f"REVIEW NOT COMPLETE: {safe(error)}")
        return 2
    out = args.out or args.review.with_suffix(".html")
    out.write_text(build(spec, findings, load_cards(ROOT / "docs" / "handbook"), missing), encoding="utf-8")
    show_missing(missing)
    print(f"Report: {out}")
    if not args.no_open:
        webbrowser.open(out.resolve().as_uri())
    return 2 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
