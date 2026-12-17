"""Checkpoint after slice 3: is v1 better than just asking Claude?

  1. python spikes/compare_plain.py            runs both, writes a sheet with sides A and B hidden
  2. Open the sheet and mark each gap you find useful with [x]
  3. python spikes/compare_plain.py --reveal   shows which side was which

Rough on purpose: one small invented spec, judged by Hung. Not the blind eval, not a
success claim, and its plain prompt does not decide the official baseline prompt.
To use your own invented spec, add its file name to step 1.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from check_findings import safe, sort_findings  # noqa: E402
from live_review import ROLES, ReviewNotComplete, ask, load_cards, run_all  # noqa: E402
from output_gate import find_line  # noqa: E402

PLAIN = ("You review software specs. Find the gaps in the spec on stdin. For each gap give the spec line it "
         "is about, why it is a gap, and one question to ask the author.")
TEXT = {"type": "string"}


def entries(findings):
    """Only what both sides have, so the format does not give a side away."""
    return [{"line": str(f.get("cited_line", "")), "why": str(f.get("why", "")),
             "ask": str(f.get("fix_question", ""))} for f in findings if isinstance(f, dict)]


def compare(spec, folder, command=None, shuffle=random.shuffle):
    cards = load_cards(ROOT / "docs" / "handbook")
    start = time.monotonic()
    findings, missing = run_all(spec, cards, command)
    ours_seconds, start = time.monotonic() - start, time.monotonic()
    if missing:
        raise ReviewNotComplete(f"{', '.join(missing)} did not finish ({next(iter(missing.values()))})")
    plain = ask(PLAIN, {"cited_line": TEXT, "why": TEXT, "fix_question": TEXT}, spec, command)
    kept, rejected = sort_findings(spec, findings, set(cards))
    sides = [{"name": "Spec Reviewer", "items": entries([f for f, _ in kept]), "seconds": round(ours_seconds),
              "note": f"{len(rejected)} more were thrown out by the gate"},
             {"name": "Plain Claude", "items": entries(plain), "seconds": round(time.monotonic() - start),
              "note": f"{sum(find_line(e['line'], spec) is None for e in entries(plain))} quotes are not exact"}]
    for side in sides:  # spec order, so the sorting does not give a side away either
        side["items"].sort(key=lambda e: find_line(e["line"], spec) or 9999)
    shuffle(sides)

    sheet = ["# Which side helps more?", "",
             "Put an x between the brackets for every gap you would act on: [x]",
             "Judge each one on its own. Don't mark the same gap twice within a side.", "",
             "## The spec", "", *(f"    {n}. {safe(line)}" for n, line in enumerate(spec.splitlines(), 1)), ""]
    for letter, side in zip("AB", sides):
        sheet += [f"## Side {letter}", ""]
        for n, e in enumerate(side["items"], 1):
            sheet += [f"- [ ] {letter}{n}. {safe(e['line'])}", f"      Why: {safe(e['why'])}", f"      Ask: {safe(e['ask'])}", ""]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "compare.md").write_text("\n".join(sheet), encoding="utf-8")
    (folder / "compare_key.json").write_text(json.dumps(dict(zip("AB", sides)), indent=2), encoding="utf-8")


def reveal(folder):
    sheet = (folder / "compare.md").read_text(encoding="utf-8")
    sides = json.loads((folder / "compare_key.json").read_text(encoding="utf-8"))
    marked = {letter: len(re.findall(rf"^- \[\s*[xX]\s*\] {letter}\d+\.", sheet, re.M)) for letter in sides}
    if not any(marked.values()):
        print("Nothing is marked yet. Mark the useful gaps in the sheet first, so you judge before you know.")
        return 1
    for letter, side in sides.items():
        print(f"Side {letter} was {side['name']}: {marked[letter]} useful of {len(side['items'])} listed, "
              f"{side['seconds']} seconds, {side['note']}")
    print("\nAlso ask: did one side find something important that the other missed?")
    print("Then decide: continue, change or stop.")
    return 0


def main(argv=None, command=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Compare v1 with plain Claude on one invented spec.")
    ap.add_argument("spec", type=Path, nargs="?", default=ROOT / "spikes" / "compare_spec.txt")
    ap.add_argument("--reveal", action="store_true")
    ap.add_argument("--folder", type=Path, default=ROOT / "runs" / "raw")
    args = ap.parse_args(argv)
    try:
        if args.reveal:
            return reveal(args.folder)
        if (args.folder / "compare.md").exists():
            print(f"A sheet already exists: {args.folder / 'compare.md'}\nMove or delete it first, so no marks are lost.")
            return 1
        print("4 live calls. This usually takes under a minute.", flush=True)
        compare(args.spec.read_text(encoding="utf-8-sig").strip(), args.folder, command)
    except (ReviewNotComplete, OSError, ValueError) as error:
        print(f"NOT COMPLETE: {safe(error)}")
        return 2
    print(f"Open and mark this sheet: {args.folder / 'compare.md'}\nDon't open compare_key.json yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
