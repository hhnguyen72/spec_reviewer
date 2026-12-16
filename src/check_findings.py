"""Slice 1: check a file of saved findings against a spec. Makes no Claude calls.

Run:  python src/check_findings.py spec.txt findings.json
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from output_gate import check_finding, load_card_ids

ROOT = Path(__file__).resolve().parents[1]


def safe(value) -> str:
    """Spec and finding text is untrusted (C2): drop control codes before printing."""
    return "".join(c if c.isprintable() else " " for c in str(value))


def read_inputs(spec_path: Path, findings_path: Path):
    spec = spec_path.read_text(encoding="utf-8-sig")
    if not spec.strip():
        raise ValueError("the spec is empty")
    data = json.loads(findings_path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        data = data.get("findings")
    if not isinstance(data, list):
        raise ValueError("the findings file has no list of findings")
    return spec, data


def show_results(spec: str, findings: list, cards: set, log_path: Path) -> None:
    """Prints every finding as kept or rejected, and logs each rejection."""
    kept, rejected = 0, []
    for number, finding in enumerate(findings, start=1):
        result = check_finding(finding, spec, cards)
        fields = finding if isinstance(finding, dict) else {}
        if result.kept:
            kept += 1
            print(f"KEPT      {number}  {safe(fields['role'])}, line {result.line_number}, {safe(fields['practice_id'])}")
            print(f"             Quote: {safe(fields['cited_line'])}")
            print(f"             Why:   {safe(fields['why'])}")
            print(f"             Ask:   {safe(fields['fix_question'])}")
        else:
            rejected.append({"time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                             "reason": result.reason, "finding": finding})
            print(f"REJECTED  {number}  {safe(result.reason)}")
            print(f"             Quote: {safe(fields.get('cited_line', '(none)'))}")

    if rejected:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8", newline="\n") as log:
            log.writelines(json.dumps(entry) + "\n" for entry in rejected)
    print(f"\n{kept} kept, {len(rejected)} rejected" + (f"   (log: {log_path})" if rejected else ""))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Check saved findings against a spec.")
    ap.add_argument("spec", type=Path)
    ap.add_argument("findings", type=Path)
    ap.add_argument("--log", type=Path, default=ROOT / "runs" / "raw" / "rejected.jsonl")
    args = ap.parse_args()

    try:
        spec, findings = read_inputs(args.spec, args.findings)
    except (OSError, ValueError) as error:
        # An unreadable result must never look like "no findings".
        print(f"REVIEW NOT COMPLETE: {safe(error)}")
        return 2

    show_results(spec, findings, load_card_ids(ROOT / "docs" / "handbook"), args.log)
    return 0


if __name__ == "__main__":
    sys.exit(main())
