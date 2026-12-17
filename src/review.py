"""Review a spec with three live agents, then check every finding.

Run:  python src/review.py spec.txt
Save the spec you want reviewed in a text file. Never use work or military data (NG5).
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from check_findings import ROOT, safe, show_missing, show_results
from live_review import ROLES, load_cards, run_all


def main(argv=None, command=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Review a spec with the PM, Tester and Security agents.")
    ap.add_argument("spec", type=Path)
    ap.add_argument("--runs", type=Path, default=ROOT / "runs" / "raw")
    args = ap.parse_args(argv)
    cards = load_cards(ROOT / "docs" / "handbook")
    try:
        spec = args.spec.read_text(encoding="utf-8-sig")
        if not spec.strip():
            raise ValueError("the spec is empty")
    except (OSError, ValueError) as error:
        print(f"REVIEW NOT COMPLETE: {safe(error)}")
        return 2

    print("PM, Tester and Security are reading the spec. This usually takes under a minute.\n", flush=True)
    findings, missing = run_all(spec, cards, command)
    if len(missing) == len(ROLES):
        show_missing(missing)
        return 2

    args.runs.mkdir(parents=True, exist_ok=True)
    saved = args.runs / f"review-{datetime.now():%Y%m%d-%H%M%S-%f}.json"
    saved.write_text(json.dumps({"findings": findings, "missing": missing}, indent=2), encoding="utf-8")
    if findings or missing:
        show_results(spec, findings, set(cards), args.runs / "rejected.jsonl", missing)
    else:
        print("The review finished and reported no findings.")
    print(f"Saved: {saved}")
    return 2 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
