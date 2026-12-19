"""Slice 4: show a saved review as a local web page, GitHub style.

Run:  python src/report.py spec.txt runs/raw/review-....json
Each flagged spec line is shown with the lines around it and its findings folded
underneath. Lines with the worst findings come first; a switch shows spec order
(R-09). Every finding is shown (R-07). The page has no scripts and loads nothing
from the internet. Slice 5 (src/decide.py) adds the decision forms.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import webbrowser
from datetime import datetime
from html import escape
from pathlib import Path

from check_findings import ROOT, by_line, flagged_by, read_inputs, safe, same_gap_notes, show_missing, sort_findings
from live_review import load_cards
from output_gate import SEVERITIES, spec_lines

REASONS = {  # one tap fills a full sentence (Hung, 18 Dec: option B, every version)
    "real": "Real gap: the spec needs an answer here.",
    "duplicate": "Duplicate of another finding on this line.",
    "scope": "Out of scope for this spec.",
    "covered": "Already covered by another line of the spec.",
}
TEMPLATES = {  # filled with a number from the box beside the chips (Hung, 18 Dec)
    "duplicate": ("Duplicate of finding #…", "Duplicate of finding #{n}."),
    "covered": ("Covered by line …", "Already covered by line {n} of the spec."),
}
MEANING = {"Security": "someone could see or change what they shouldn't, or lose access",
           "Blocker": "the spec can't be built or tested as written",
           "Fix-later": "a real gap, but the build can go ahead"}
# How soon to act, a fixed rule per level (docs/eval/severity.md, Priority). Never judged per finding.
PRIORITY = {"Security": ("1 · Now", "before anyone starts building"),
            "Blocker": ("2 · Before that part", "before work starts on the part it affects"),
            "Fix-later": ("3 · Before launch", "before the product goes to real users")}
LIGHT = ("--page:#f4f3ef;--sheet:#fff;--ink:#1e2226;--soft:#5e666d;--line:#dedcd5;--line2:#bdbab2;--accent:#077a8c;"
         "--tint:#dff2f4;--mark:#bfe8ee;--mark-ink:#0b3a42;--security:#b42318;--blocker:#8a5200;--later:#5b6670;"
         "--tab:#22272b;--tab-ink:#fff;color-scheme:light")
DARK = ("--page:#0d1013;--sheet:#151a1f;--ink:#e7ecef;--soft:#93a0ab;--line:#252d35;--line2:#3a4550;--accent:#62d3df;"
        "--tint:#123038;--mark:#1d5560;--mark-ink:#e7ecef;--security:#ff8a80;--blocker:#f0b866;--later:#a7b2bc;"
        "--tab:#e7ecef;--tab-ink:#0d1013;color-scheme:dark")
STYLE = f"""
:root{{{LIGHT}}}:root:has(#mode:checked){{{DARK}}}
@media(prefers-color-scheme:dark){{:root{{{DARK}}}:root:has(#mode:checked){{{LIGHT}}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--page);color:var(--ink);font:15px/1.55 Inter,"Segoe UI",system-ui,sans-serif}}
.wrap{{max-width:1180px;margin:auto;padding:clamp(16px,4vw,40px) clamp(14px,4vw,48px) 64px}}
a{{color:var(--accent)}}:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}
.hide{{position:absolute;opacity:0;width:1px;height:1px}}
.switch,.pill{{display:inline-block;cursor:pointer;font-size:14px;border:1px solid var(--line);border-radius:4px;padding:7px 12px;background:var(--sheet);color:var(--ink)}}
.switch{{color:var(--soft);padding:5px 10px;font-size:13px;white-space:nowrap}}.to-light{{display:none}}
:root:has(#mode:checked) .to-dark{{display:none}}:root:has(#mode:checked) .to-light{{display:inline}}
@media(prefers-color-scheme:dark){{.to-dark{{display:none}}.to-light{{display:inline}}:root:has(#mode:checked) .to-light{{display:none}}:root:has(#mode:checked) .to-dark{{display:inline}}}}
input:checked+.pill{{background:var(--tab);color:var(--tab-ink);border-color:var(--tab)}}input:focus-visible+.pill,#mode:focus-visible~.wrap .switch{{outline:2px solid var(--accent)}}
h1{{font-size:clamp(22px,4vw,28px);font-weight:500;margin:18px 0 2px;overflow-wrap:anywhere}}
.bar{{display:flex;justify-content:space-between;align-items:center;gap:12px;padding-bottom:12px;border-bottom:1px solid var(--line)}}
.crumbs{{display:flex;gap:8px;align-items:baseline;min-width:0;font-size:14px}}.brand{{font-weight:600;letter-spacing:.01em;white-space:nowrap}}.sep{{color:var(--line2)}}
.fname{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:13px;color:var(--soft);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
@media(min-width:760px){{.stat{{padding:20px 18px}}.stat b{{margin-bottom:2px}}.stat .pri{{margin-bottom:6px!important}}.stat .mean{{line-height:1.55}}}}
.stat .pri{{display:block;margin:0 0 1px;font-size:12px;font-weight:600;color:var(--ink);white-space:nowrap}}.pri-security{{color:var(--security)!important}}.pri-blocker{{color:var(--blocker)!important}}
.stat b .sev,.pill .sev{{margin-right:6px}}.stat b .sev .shape{{width:9px;height:9px}}
#spec .key{{display:flex;flex-wrap:wrap;gap:4px 14px;margin:0;padding:4px 16px 10px;font-size:12px;color:var(--soft);border-bottom:1px solid var(--line)}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));border:1px solid var(--line);border-radius:6px;background:var(--sheet);margin:16px 0 4px;overflow:hidden}}
.stat{{display:flex;gap:10px;align-items:flex-start;padding:16px 16px;border-right:1px solid var(--line);border-bottom:1px solid var(--line);margin:0 -1px -1px 0}}
.stat .n{{font-size:24px;line-height:1.1;font-variant-numeric:tabular-nums;min-width:28px}}.stat b{{display:block;font-weight:600;font-size:14px}}
.mean{{display:block;font-size:12px;color:var(--soft);line-height:1.35}}
.progress{{flex-direction:column;gap:6px}}.progress b{{display:inline;font-size:16px}}.track{{display:block;width:100%;height:4px;border-radius:2px;background:var(--line)}}.track span{{display:block;height:100%;border-radius:2px;background:var(--accent)}}
.top{{display:flex;justify-content:space-between;align-items:flex-end;gap:16px 24px;flex-wrap:wrap;padding-bottom:18px;border-bottom:1px solid var(--line)}}
.sub{{color:var(--soft);margin:0}}.counts{{display:flex;gap:16px;flex-wrap:wrap;align-items:center;font-size:14px}}
.n-security{{color:var(--security);font-weight:600}}.n-blocker{{color:var(--blocker);font-weight:600}}.n-fix-later{{color:var(--later);font-weight:600}}
.decided{{border:1px solid var(--line2);border-radius:4px;padding:5px 12px;color:var(--soft)}}.decided b{{color:var(--ink)}}
.warn{{border:1px solid var(--security);border-radius:6px;padding:12px 18px;margin-bottom:22px;color:var(--ink)}}
.warn h2{{display:inline;font-size:13px;letter-spacing:.04em;text-transform:uppercase;color:var(--security);margin-right:10px}}.warn p{{margin:4px 0}}
.legend{{display:flex;flex-wrap:wrap;gap:4px 20px;font-size:13px;color:var(--soft);margin:12px 0 0}}
.controls{{display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center;margin:18px 0}}.controls>div{{display:flex;flex-wrap:wrap;gap:6px;align-items:center}}
.label{{font-size:12px;color:var(--soft);letter-spacing:.05em;margin-right:4px}}
#themes{{border:1px solid var(--line);background:var(--sheet);border-radius:6px;padding:12px 16px;margin-bottom:18px}}
#themes h2{{font-size:13px;letter-spacing:.05em;color:var(--soft);margin:0 0 6px;font-weight:500}}#themes ul{{list-style:none;margin:0;padding:0}}
#themes li{{display:flex;flex-wrap:wrap;gap:2px 10px;align-items:baseline;padding:3px 0}}.theme{{font-weight:600}}.hint,.count{{color:var(--soft);font-size:13px}}
.layout{{display:flex;flex-wrap:wrap;gap:24px;align-items:flex-start}}
#spec{{flex:0 0 300px;max-width:300px;border:1px solid var(--line);background:var(--sheet);border-radius:6px;padding:12px 0}}
#spec summary{{padding:0 16px 6px;font-size:12px;letter-spacing:.05em;color:var(--soft)}}#spec ol{{list-style:none;margin:0;padding:0}}
#spec li{{display:flex;gap:10px;align-items:baseline;padding:7px 16px;transition:background .15s;font-size:14px;line-height:1.5;scroll-margin:16px}}#spec .txt{{flex:1;min-width:0}}#spec mark{{background:none;color:inherit}}#spec .dot{{flex:0 0 9px;height:9px;align-self:flex-start;margin-top:.5em;box-sizing:border-box}}#spec li[data-sev=security] .dot{{background:var(--security);transform:rotate(45deg) scale(.9)}}#spec li[data-sev=blocker] .dot{{background:var(--blocker);border-radius:1px}}#spec li[data-sev=fix-later] .dot{{border:1.5px solid var(--later);border-radius:50%}}#spec .cnt{{display:flex;gap:8px;font-size:12px;color:var(--soft);text-decoration:none;white-space:nowrap;align-self:flex-start;margin-top:.15em}}#spec .cnt:hover{{color:var(--ink)}}#spec .cnt:hover .sev{{text-decoration:underline}}.sev{{display:inline-flex;align-items:center;gap:4px;font-variant-numeric:tabular-nums}}.sev .shape{{width:7px;height:7px;box-sizing:border-box}}.sev.security .shape{{background:var(--security);transform:rotate(45deg) scale(.9)}}.sev.blocker .shape{{background:var(--blocker);border-radius:1px}}.sev.fix-later .shape{{border:1.5px solid var(--later);border-radius:50%}}#spec li:target{{background:var(--tint)}}#spec li:target mark{{background:var(--mark);color:var(--mark-ink)}}.ln{{width:20px;text-align:right;color:var(--soft);flex-shrink:0;font-variant-numeric:tabular-nums}}
#findings{{flex:999 1 520px;min-width:0;display:flex;flex-direction:column;gap:12px}}
.group{{order:var(--worst);border:1px solid var(--line);background:var(--sheet);border-radius:6px;overflow:hidden;scroll-margin:16px}}
:root:has(#order-spec:checked) .group{{order:var(--spec)}}
:root:has(#only-security:checked) .group:not([data-has~=security]),:root:has(#only-blocker:checked) .group:not([data-has~=blocker]),:root:has(#only-fix-later:checked) .group:not([data-has~=fix-later]){{display:none}}
.file{{display:flex;justify-content:space-between;gap:12px;padding:8px 14px;font-size:13px;color:var(--soft);border-bottom:1px solid var(--line);background:var(--page)}}
.context,.cited{{display:flex;font-size:14px;overflow-wrap:anywhere}}.context .ln,.cited .ln{{width:44px;padding:5px 10px 5px 0;border-right:1px solid var(--line);font-size:12px}}.t{{flex:1;padding:5px 14px;white-space:pre-wrap}}
.context{{color:var(--soft)}}.cited{{background:var(--tint)}}mark{{background:var(--mark);color:var(--mark-ink);border-radius:2px}}
.thread{{margin:10px 14px 14px 54px;border:1px solid var(--line);border-radius:6px;background:var(--page)}}
@media(min-width:1000px){{#spec{{position:sticky;top:16px;max-height:calc(100vh - 32px);overflow:auto}}}}
/* Narrow screens: the spec is a side menu, opened by .spec-toggle or any Line link (:target), no script. */
.spec-toggle,.spec-close,.spec-scrim{{display:none}}#reading{{position:fixed;top:0;left:0;width:0;height:0}}
@media(max-width:999px){{.controls{{position:sticky;top:0;z-index:20;margin:12px -16px;padding:8px 16px;gap:6px;background:var(--page);border-bottom:1px solid var(--line)}}.controls>div{{flex-wrap:nowrap;overflow-x:auto;max-width:100%;scrollbar-width:none}}.controls .pill{{white-space:nowrap}}.group{{scroll-margin-top:120px}}}}
@media(max-width:999px){{#spec{{position:fixed;top:0;left:0;bottom:0;z-index:50;width:min(88vw,380px);max-width:none;margin:0;padding:0;border-radius:0;border-width:0 1px 0 0;border-color:var(--line2);overflow:auto;transform:translateX(-104%);visibility:hidden;transition:transform .2s ease,visibility .2s;box-shadow:12px 0 32px #0005}}
#spec:target,#spec:has(:target){{transform:none;visibility:visible}}
#spec>summary{{pointer-events:none;list-style:none;position:sticky;top:0;z-index:1;display:flex;align-items:center;min-height:56px;margin:0;padding:0 96px 0 16px;background:var(--page);border-bottom:1px solid var(--line);font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px}}#spec>summary::-webkit-details-marker{{display:none}}
#spec ol{{padding:6px 0 24px}}#spec .ln{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;width:24px}}#spec li{{border-left:3px solid transparent;padding-left:13px}}#spec li[data-sev=security]{{border-left-color:var(--security)}}#spec li[data-sev=blocker]{{border-left-color:var(--blocker)}}#spec li[data-sev=fix-later]{{border-left-color:var(--later)}}
.spec-close{{display:flex;align-items:center;position:fixed;top:6px;left:calc(min(88vw,380px) - 90px);z-index:52;min-height:44px;padding:0 14px;border:1px solid var(--line2);border-radius:6px;background:var(--sheet);color:var(--ink);text-decoration:none;font-size:13px}}
:root:not(:has(#spec:target,#spec :target)) .spec-close{{display:none}}
.spec-scrim{{position:fixed;inset:0;z-index:45;background:#000a}}:root:has(#spec:target,#spec :target) .spec-scrim{{display:block}}
.spec-toggle{{display:flex;align-items:center;gap:10px;position:fixed;left:12px;bottom:12px;z-index:30;max-width:calc(100vw - 24px);min-height:48px;padding:6px 14px;border:1px solid var(--line2);border-radius:6px;background:var(--sheet);color:var(--ink);text-decoration:none;font-size:13px;box-shadow:0 6px 20px #0004}}
:root:has(#spec:target,#spec :target) .spec-toggle{{display:none}}
.spec-toggle .ico{{flex:none;width:16px;height:13px;border:1.5px solid currentColor;border-left-width:5px;border-radius:2px}}
.spec-toggle .fn{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}.spec-toggle .meta{{display:flex;gap:8px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;color:var(--soft);white-space:nowrap}}
#findings{{padding-bottom:76px}}}}
@media(prefers-reduced-motion:reduce){{#spec{{transition:none}}}}
@media(max-width:760px){{#themes ul{{display:flex;flex-wrap:wrap;gap:6px}}#themes li{{position:relative;border:1px solid var(--line);border-radius:999px;padding:0 12px;min-height:44px;align-items:center}}
#themes .hint,#themes li a:not(:first-of-type){{display:none}}#themes li a:first-of-type{{position:absolute;inset:0;font-size:0}}#themes .theme{{font-weight:500;font-size:14px}}
}}
@media(max-width:600px){{.thread{{margin:8px 10px 12px}}.preview{{flex-basis:100%;order:3}}.finding{{padding:12px 12px 14px}}.file span:last-child{{display:none}}}}
.thread summary{{list-style:none;cursor:pointer;display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;padding:10px 14px;min-height:44px}}.thread summary::-webkit-details-marker{{display:none}}
.chev{{color:var(--soft);transition:transform .15s}}details[open]>summary .chev{{transform:rotate(90deg)}}details[open].thread{{border-color:var(--accent)}}
@media(prefers-reduced-motion:reduce){{.chev,#spec li{{transition:none}}}}
.stamp{{font-size:11px;font-weight:600;letter-spacing:.05em;border:1px solid;border-radius:3px;padding:1px 7px;text-transform:uppercase}}
.stamp.security{{color:var(--security)}}.stamp.blocker{{color:var(--blocker)}}.stamp.fix-later{{color:var(--later)}}
.preview{{flex:1 1 220px;color:var(--soft)}}.by{{font-size:13px;color:var(--soft)}}
.finding{{padding:12px 14px 14px 40px;border-top:1px solid var(--line)}}@media(max-width:600px){{.finding{{padding-left:14px}}}}
.finding p{{margin:4px 0 0;max-width:70ch}}.who{{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center;font-size:13px;color:var(--soft)}}
.level{{font-weight:600}}.level.security{{color:var(--security)}}.level.blocker{{color:var(--blocker)}}.level.fix-later{{color:var(--later)}}
.tag{{font-size:12px;border:1px solid var(--line2);border-radius:999px;padding:1px 9px;color:var(--ink)}}.finding p.card{{font-size:13px;color:var(--soft)}}
.ask{{font-weight:600}}.note{{font-size:13px;color:var(--soft);font-style:italic}}
.chips{{border:0;margin:10px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:6px;flex-basis:100%}}.chips legend{{font-size:13px;color:var(--soft);margin-bottom:6px;padding:0}}
.chip{{display:inline-flex;align-items:center;min-height:36px;padding:4px 12px;border:1px solid var(--line2);border-radius:999px;font-size:13px;cursor:pointer;background:var(--sheet)}}
input:checked+.chip{{background:var(--tab);color:var(--tab-ink);border-color:var(--tab)}}input:focus-visible+.chip{{outline:2px solid var(--accent);outline-offset:2px}}
.also{{margin:6px 14px 0 54px;font-size:13px;color:var(--soft)}}.also span{{font-size:12px}}@media(max-width:600px){{.also{{margin-left:14px}}}}
.example{{font-size:13px;color:var(--soft);margin-top:6px}}.example summary{{cursor:pointer;width:max-content}}.example p{{margin:4px 0 0}}
.decide .chips label.chip{{flex:0 0 auto;color:var(--ink)}}.decide .chips input:checked+label.chip{{background:var(--tab);color:var(--tab-ink);border-color:var(--tab)}}.ref{{display:inline-flex;align-items:center;gap:8px;font-size:13px;color:var(--soft)}}.ref input{{width:64px;min-height:36px;font:inherit;color:var(--ink);background:var(--sheet);border:1px solid var(--line2);border-radius:4px;padding:4px 8px}}
.thread .example>summary{{display:list-item;padding:0;min-height:0;font-size:12px;letter-spacing:.03em}}
.status{{margin-top:8px;font-size:13px}}.status b.accept{{color:var(--accent)}}.status b.reject{{color:var(--soft)}}
.decide{{margin-top:10px;display:flex;flex-wrap:wrap;gap:8px}}.decide label{{flex:1 1 100%;font-size:13px;color:var(--soft)}}
.decide textarea{{display:block;width:100%;min-height:44px;margin-top:4px;font:inherit;color:var(--ink);background:var(--sheet);border:1px solid var(--line2);border-radius:4px;padding:6px 8px}}
.decide button{{min-height:44px;padding:0 16px;font:inherit;border-radius:4px;border:1px solid var(--line2);background:var(--sheet);color:var(--ink);cursor:pointer}}
.decide button.accept{{background:var(--tab);color:var(--tab-ink);border-color:var(--tab)}}.error{{color:var(--security);font-size:13px;margin-top:6px}}
details.rejected{{margin-top:24px;color:var(--soft)}}
@media print{{.controls,.switch{{display:none}}.thread{{border:0}}}}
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


def finding_id(finding: dict) -> str:
    """Stable id for one finding, so a decision stays with it when the order changes."""
    return hashlib.sha256(json.dumps(finding, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def _shape(level: str) -> str:
    """The severity's shape, decorative: the word beside it carries the meaning."""
    return f'<span class="sev {level.lower()}" aria-hidden="true"><span class="shape"></span></span>'


SPEC_KEY = ('<p class="key">' + "".join(
    f'<span class="sev {s.lower()}"><span class="shape" aria-hidden="true"></span>{s}</span>'
    for s in SEVERITIES) + "</p>")


def _radio(name: str, value: str, label: str, checked: bool = False) -> str:
    return (f'<input type="radio" name="{name}" id="{value}"{" checked" if checked else ""} class="hide">'
            f'<label class="pill" for="{value}">{label}</label>')


def related_lines(lines: list[str]) -> dict[int, list[int]]:
    """Lines that share a word only some lines use (found by code, no AI). Words in more than a quarter of the lines (and more than two) say nothing."""
    words = [{w.rstrip("s") for w in re.findall(r"[a-z0-9]+", line.lower()) if len(w) > 2} for line in lines]
    common = {w for bag in words for w in bag if sum(w in other for other in words) > max(2, len(lines) / 4)}
    rare = [bag - common - STOP for bag in words]
    return {n: [m for m in range(1, len(lines) + 1) if m != n and rare[n - 1] & rare[m - 1]][:2]
            for n in range(1, len(lines) + 1)}


STOP = {"the", "and", "can", "for", "are", "with", "that", "thi", "from", "each", "who", "must", "will", "shall", "not"}


def build(spec: str, findings: list, cards: dict[str, str], missing: dict, decide: dict | None = None,
          title: str | None = None, examples: dict | None = None) -> str:
    """decide (slice 5): {"token": str, "decisions": {id: entry}, "errors": {id: message}} adds the forms."""
    lines = spec_lines(spec.rstrip())
    kept, rejected = sort_findings(spec, findings, set(cards))
    groups = by_line(kept)
    quotes = {number: [f["cited_line"] for f in found] for number, found in groups}
    notes = same_gap_notes(kept)
    related = related_lines(lines)
    examples = examples or {}
    decisions = (decide or {}).get("decisions", {})
    errors = (decide or {}).get("errors", {})

    by_card = {}
    for place, (f, _) in enumerate(kept, start=1):  # same numbers as the findings below
        by_card.setdefault(f["practice_id"], []).append(place)
    themes = ""
    if kept:
        items = "".join(
            f'<li><span class="theme">{text(card)}: {text(cards[card].split(":")[0])}</span> '
            f'<span class="count">{count(len(where), "finding")}</span> '
            + " ".join(f'<a href="#finding-{n}">#{n}</a>' for n in where)
            + f'<span class="hint">{text(cards[card].split(":", 1)[-1].strip())}</span></li>'
            for card, where in sorted(by_card.items(), key=lambda item: (-len(item[1]), item[0])))
        themes = f'<nav id="themes" aria-label="Themes"><h2>THEMES</h2><ul>{items}</ul></nav>'

    articles, place = [], 0
    for worst, (number, found) in enumerate(groups):
        levels = [s for s in SEVERITIES if any(f["severity"] == s for f in found)]
        rows = ""
        for f in found:
            place += 1
            fid, level = finding_id(f), f["severity"].lower()
            risk = f'<span>Risk: {text(f["risk"])}</span>' if f["risk"] != "None" else ""
            rows += (f'<div class="finding" id="finding-{place}"><div class="who"><span class="level {level}">{f["severity"]}</span>'
                     f'<span class="tag role-{f["role"].lower()}">{text(f["role"])}</span><span>#{place}</span>{risk}'
                     f'</div><p>{text(f["why"])}</p>'
                     f'<p class="card">{text(f["practice_id"])}: {text(cards[f["practice_id"]])}</p>'
                     f'<p class="ask">{text(f["fix_question"])}</p>'
                     + (f'<details class="example"><summary>Example from another topic</summary>'
                        f'<p>Unclear: {text(examples[f["practice_id"]][0])}</p><p>Clear: {text(examples[f["practice_id"]][1])}</p></details>'
                        if f["practice_id"] in examples else "")
                     + (f'<p class="note">{text(notes[place - 1])}</p>' if notes[place - 1] else "")
                     + (_decision(fid, decisions.get(fid), errors.get(fid), decide["token"]) if decide else "") + "</div>")
        context = "".join(
            f'<div class="{"cited" if n == number else "context"}"><span class="ln">{n}</span>'
            f'<span class="t">{highlight(lines[n - 1], quotes[number]) if n == number else text(lines[n - 1])}</span></div>'
            for n in range(max(1, number - 1), min(len(lines), number + 1) + 1))
        top = found[0]
        articles.append(
            f'<article class="group" id="group-{number}" data-has="{" ".join(s.lower() for s in levels)}" '
            f'style="--worst: {worst}; --spec: {number}"><div class="file"><a href="#line-{number}">Line {number}</a>'
            f'<span>{flagged_by(found)}</span></div>{context}'
            + (f'<p class="also">Also see: ' + " · ".join(f'<a href="#line-{m}">line {m}</a> {text(lines[m - 1])}' for m in related[number])
               + ' <span>(shared words, found by code)</span></p>' if related[number] else "")
            + f'<details class="thread"><summary><span class="chev" aria-hidden="true">›</span>'
            f'<span class="stamp {top["severity"].lower()}">{top["severity"]}</span>'
            f'<span class="preview">“{text(top["fix_question"])}”</span>'
            f'<span class="by">{count(len(found), "finding")}</span></summary>{rows}</details></article>')

    worst_at = {number: found[0]["severity"].lower() for number, found in groups}
    mix = {number: [(s.lower(), sum(f["severity"] == s for f in found)) for s in SEVERITIES
                    if any(f["severity"] == s for f in found)] for number, found in groups}
    spec_rows = "".join(
        f'<li id="line-{n}"{f" class=\"hit\" data-sev=\"{worst_at[n]}\"" if n in quotes else ""}>'
        f'<span class="ln">{n}</span><span class="dot"{f' role="img" aria-label="{worst_at[n].capitalize()}"' if n in quotes else ' aria-hidden="true"'}></span>'
        f'<span class="txt">{highlight(line, quotes.get(n, []))}</span>'
        + (f'<a class="cnt" href="#group-{n}"><span class="hide">{count(len(quotes[n]), "finding")}</span>'
           + "".join(f'<span class="sev {s}" aria-hidden="true"><span class="shape"></span>{k}</span>'
                     for s, k in mix[n]) + "</a>" if n in quotes else "") + "</li>"
        for n, line in enumerate(lines, start=1))

    here = ",".join(f":root:has(#group-{n} details[open]) #line-{n},:root:has(#group-{n}:hover) #line-{n},"
                    f":root:has(#group-{n}:focus-within) #line-{n}" for n, _ in groups)
    here_css = (f"{here}{{background:var(--tint)}}" + here.replace(f" #line-", " #line-").replace(",", " mark,") + " mark"
                + "{background:var(--mark);color:var(--mark-ink)}") if groups else ""
    warning = ""
    if missing:
        warning = ('<div class="warn" role="alert"><h2>Review not complete</h2>'
                   + "".join(f"<p>{text(role)} did not finish, so gaps may be missing. Reason: {text(why)}</p>"
                             for role, why in missing.items()) + "</div>")
    level_count = {s: sum(f["severity"] == s for f, _ in kept) for s in SEVERITIES}
    decided = sum(finding_id(f) in decisions for f, _ in kept)
    done = ""
    if decide:
        share = round(100 * decided / len(kept)) if kept else 0
        note = ""
        if kept and decided == len(kept):
            note = ("Every finding decided" if not missing
                    else "Every finding shown is decided, but the review is not complete")
        done = (f'<div class="stat progress"><span>Decided <b>{decided}</b> / {len(kept)}</span>'
                f'<span class="track" aria-hidden="true"><span style="width: {share}%"></span></span>'
                + (f'<span class="mean">{note}</span>' if note else "") + "</div>")
    body = "".join(articles) if articles else (
        "<p>The review finished and reported no findings.</p>" if not missing and not rejected else "<p>No findings to show.</p>")
    thrown = ""
    if rejected:
        thrown = (f'<details class="rejected"><summary>{count(len(rejected), "finding")} thrown out by the checks</summary><ul>'
                  + "".join(f'<li>{text(reason)}: {text(f.get("cited_line", "(no quote)") if isinstance(f, dict) else "(no quote)")}</li>'
                            for f, reason in rejected) + "</ul></details>")
    controls = ""
    if kept:
        controls = ('<div class="controls"><div role="group" aria-label="Order"><span class="label">ORDER</span>'
                    + _radio("order", "order-worst", "Highest severity first", True) + _radio("order", "order-spec", "Spec order")
                    + '</div><div role="group" aria-label="Show"><span class="label">SHOW</span>'
                    + _radio("only", "only-all", f"All {len(kept)}", True)
                    + "".join(_radio("only", f"only-{s.lower()}", f"{_shape(s)}{s} {level_count[s]}") for s in SEVERITIES if level_count[s])
                    + "</div></div>")
    toggle_sevs = "".join(f'<span class="sev {s.lower()}" aria-label="{level_count[s]} {s}"><span class="shape" aria-hidden="true"></span>{level_count[s]}</span>'
                          for s in SEVERITIES if level_count[s])
    csp = "default-src 'none'; style-src 'unsafe-inline'" + ("; form-action 'self'" if decide else "")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<title>Spec review</title><style>{STYLE}{here_css}</style></head><body>
<input type="checkbox" id="mode" class="hide" aria-label="Switch between light and dark">
<div class="wrap"><header class="bar"><div class="crumbs"><span class="brand">Spec Reviewer</span><span class="sep">/</span><span class="fname">{text(title or "spec")}</span></div>
<label for="mode" class="switch"><span class="to-dark">Dark mode</span><span class="to-light">Light mode</span></label></header>
{warning}<h1>{text(title or "Spec review")}</h1>
<p class="sub">{count(len(groups), "line")} flagged · {count(len(kept), "finding")} · You decide every one</p>
<div class="stats">{"".join(f'<div class="stat"><span class="n n-{s.lower()}">{level_count[s]}</span><span><b>{_shape(s)}{s}</b><span class="pri pri-{s.lower()}">Priority {PRIORITY[s][0]}</span><span class="mean">{MEANING[s][:1].upper()}{MEANING[s][1:]}. Answer {PRIORITY[s][1]}.</span></span></div>' for s in SEVERITIES)}{done}</div>
{controls}{themes}
<span id="reading" aria-hidden="true"></span><a class="spec-scrim" href="#reading" aria-hidden="true" tabindex="-1"></a>
<a class="spec-toggle" href="#spec"><span class="ico" aria-hidden="true"></span><span class="fn">{text(title or "spec")}</span><span class="meta"><span>{count(len(lines), "line")} · {len(groups)} flagged</span>{toggle_sevs}</span></a>
<div class="layout"><details id="spec" open><summary>YOUR SPEC · {count(len(lines), "line")}</summary><a class="spec-close" href="#reading">Close</a>{SPEC_KEY}<ol>{spec_rows}</ol></details>
<div id="findings">{body}</div></div>{thrown}</div></body></html>
"""


def load_examples(handbook: Path) -> dict[str, tuple[str, str]]:
    """Each active card's own Bad and Good example, written by a human about another topic."""
    from output_gate import load_card_ids
    found = {}
    for card_id in load_card_ids(handbook):
        body = (Path(handbook) / f"{card_id}.md").read_text(encoding="utf-8")
        bad, good = re.search(r"^- Bad: (.+)$", body, re.M), re.search(r"^- Good: (.+)$", body, re.M)
        if bad and good:
            found[card_id] = (bad[1], good[1])
    return found


def _when(stamp: str) -> str:
    try:
        return datetime.fromisoformat(stamp).strftime("%d %b, %H:%M UTC").lstrip("0")
    except ValueError:
        return stamp


def _decision(fid: str, entry: dict | None, error: str | None, token: str) -> str:
    status = ""
    if entry:
        word = "Accepted" if entry["decision"] == "accept" else "Rejected"
        status = (f'<p class="status"><b class="{entry["decision"]}">{word}</b>: {text(entry["reason"])}'
                  f' <span class="count">· {text(_when(entry["time"]))}</span></p>')
    return (status + (f'<p class="error" role="alert">{text(error)}</p>' if error else "")
            + f'<form class="decide" method="post" action="/decide#{fid}" id="{fid}">'
            f'<input type="hidden" name="token" value="{text(token)}"><input type="hidden" name="finding" value="{fid}">'
            f'<fieldset class="chips"><legend>Pick a reason, or write your own</legend>'
            + "".join(f'<input type="radio" name="preset" value="{key}" id="{fid}-{key}" class="hide">'
                      f'<label class="chip" for="{fid}-{key}">{text(TEMPLATES[key][0] if key in TEMPLATES else sentence)}</label>'
                      for key, sentence in REASONS.items())
            + f'<label class="ref">Number for “#…” or “line …”<input name="ref" inputmode="numeric" pattern="[0-9]*" maxlength="4"></label>'
            + '</fieldset>'
            f'<label>Your own words (at least 15 characters if no reason is picked)<textarea name="reason"></textarea></label>'
            f'<button class="accept" name="decision" value="accept">{"Change to accept" if entry else "Accept"}</button>'
            f'<button name="decision" value="reject">{"Change to reject" if entry else "Reject"}</button></form>')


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
    out.write_text(build(spec, findings, load_cards(ROOT / "docs" / "handbook"), missing, title=args.spec.name,
                         examples=load_examples(ROOT / "docs" / "handbook")),
                   encoding="utf-8")
    show_missing(missing)
    print(f"Report: {out}")
    if not args.no_open:
        webbrowser.open(out.resolve().as_uri())
    return 2 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
