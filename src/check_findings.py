"""Check a file of saved findings against a spec. Makes no Claude calls.

Run:  python src/check_findings.py spec.txt findings.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path

from output_gate import ROLES, SEVERITIES, check_finding, load_card_ids, spec_lines

ROOT = Path(__file__).resolve().parents[1]


def safe(value) -> str:
    """Spec and finding text is untrusted (C2): drop control codes before printing."""
    return "".join(c if c.isprintable() else " " for c in str(value))


def read_inputs(spec_path: Path, findings_path: Path):
    """Returns the spec, its findings, and {role: reason} for agents that did not finish."""
    spec = spec_path.read_text(encoding="utf-8-sig")
    if not spec.strip():
        raise ValueError("the spec is empty")
    data, missing = json.loads(findings_path.read_text(encoding="utf-8-sig")), {}
    if isinstance(data, dict):
        missing = data.get("missing") or {}
        data = data.get("findings")
    if not isinstance(data, list) or not isinstance(missing, dict):
        raise ValueError("the findings file has no list of findings")
    return spec, data, missing


def in_order(kept: list) -> list:
    """One group per spec line (R-09): the line with the worst finding first, then spec order.

    Inside a line: Security, then Blocker, then Fix-later. Never drops a finding (R-07).
    """
    worst = {}
    for finding, line in kept:
        rank = SEVERITIES.index(finding["severity"])
        worst[line] = min(rank, worst.get(line, rank))
    return sorted(kept, key=lambda item: (worst[item[1]], item[1], SEVERITIES.index(item[0]["severity"])))


def by_line(kept: list) -> list:
    """[(line number, its findings)], for findings already put in order."""
    return [(line, [finding for finding, _ in group]) for line, group in groupby(kept, key=lambda item: item[1])]


def flagged_by(findings: list) -> str:
    """An agent that flags the same line twice counts once."""
    roles = [role for role in ROLES if any(finding["role"] == role for finding in findings)]
    return f"Flagged by {len(roles)} agent{'' if len(roles) == 1 else 's'}: {', '.join(roles)}"


COMMON = set("also been could does done each even ever every from have here into just like line make many more most "
             "must need next nothing only other over says same should some spec such than that their them then there "
             "these they this those very what when where which while will with without would your".split())


def _key_words(finding: dict) -> set[str]:
    return set(re.findall(r"[a-z]{4,}", finding["why"].lower())) - COMMON


def same_gap_notes(kept: list) -> list:
    """Match rule Q4: one note or None per finding, in the order shown. A note never hides a finding.

    Flags the same spec line, or the same card with at least three key words in common.
    """
    notes = []
    for place, (finding, line) in enumerate(kept):
        note = None
        for number, (earlier, earlier_line) in enumerate(kept[:place], start=1):
            if line == earlier_line:
                note = f"Possibly the same gap as {number} (same line)"
            elif (finding["practice_id"] == earlier["practice_id"]
                  and len(_key_words(finding) & _key_words(earlier)) >= 3):
                note = f"Possibly the same gap as {number} (same card, similar words)"
            if note:
                break
        notes.append(note)
    return notes


def sort_findings(spec: str, findings: list, cards: set):
    """Returns (kept, rejected): kept is [(finding, line number)], rejected is [(finding, reason)]."""
    kept, rejected = [], []
    for finding in findings:
        result = check_finding(finding, spec, cards)
        if result.kept:
            kept.append((finding, result.line_number))
        else:
            rejected.append((finding, result.reason))
    return in_order(kept), rejected


def show_missing(missing: dict) -> None:
    for role, why in missing.items():
        print(f"REVIEW NOT COMPLETE: {safe(role)} did not finish ({safe(why)})")
    if missing:
        print()


def show_results(spec: str, findings: list, cards: set, log_path: Path, missing: dict | None = None) -> None:
    """Prints every finding as kept or rejected, and logs each rejection."""
    missing, lines = missing or {}, spec_lines(spec)
    kept, rejected = sort_findings(spec, findings, cards)
    show_missing(missing)
    notes, number = same_gap_notes(kept), 0
    for line_number, findings_here in by_line(kept):
        print(f"Line {line_number}: {safe(lines[line_number - 1]).strip()}")
        print(f"  {flagged_by(findings_here)}")
        for finding in findings_here:
            number += 1
            print(f"  {number}. [{finding['severity']}] {safe(finding['role'])} agent, {safe(finding['practice_id'])}"
                  + (f", risk: {finding['risk']}" if finding["risk"] != "None" else ""))
            print(f"     Why: {safe(finding['why'])}")
            print(f"     Ask: {safe(finding['fix_question'])}")
            if notes[number - 1]:
                print(f"     Note: {notes[number - 1]}")
        print()
    if rejected:
        print("REJECTED (not shown to you as findings)")
        for finding, reason in rejected:
            quote = finding.get("cited_line", "(none)") if isinstance(finding, dict) else "(none)"
            print(f"  {safe(reason)}: {safe(quote)}")
        log_path.parent.mkdir(parents=True, exist_ok=True)
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with log_path.open("a", encoding="utf-8", newline="\n") as log:
            log.writelines(json.dumps({"time": now, "reason": reason, "finding": finding}) + "\n"
                           for finding, reason in rejected)
        print()
    print(f"{len(kept)} kept, {len(rejected)} rejected"
          + (f", without {', '.join(safe(role) for role in missing)}" if missing else "")
          + (f"   (log: {log_path})" if rejected else ""))


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Check saved findings against a spec.")
    ap.add_argument("spec", type=Path)
    ap.add_argument("findings", type=Path)
    ap.add_argument("--log", type=Path, default=ROOT / "runs" / "raw" / "rejected.jsonl")
    args = ap.parse_args(argv)
    try:
        spec, findings, missing = read_inputs(args.spec, args.findings)
    except (OSError, ValueError) as error:
        # An unreadable result must never look like "no findings".
        print(f"REVIEW NOT COMPLETE: {safe(error)}")
        return 2
    show_results(spec, findings, load_card_ids(ROOT / "docs" / "handbook"), args.log, missing)
    return 2 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
