"""Slice 1: the output gate. Decides whether one AI finding may be shown to Hung.

Plain code, no AI. The rules are R-02 to R-05 in docs/02-spec.md.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

FIELDS = ("role", "severity", "risk", "cited_line", "why", "practice_id", "fix_question")
ROLES = ("PM", "Tester", "Security")
SEVERITIES = ("Security", "Blocker", "Fix-later")
RISKS = ("Confidentiality", "Integrity", "Availability", "None")


@dataclass(frozen=True)
class Result:
    kept: bool
    reason: str | None = None       # why it was rejected
    line_number: int | None = None  # where the quote is in the spec


def load_card_ids(handbook: Path) -> set[str]:
    """Active cards are the files named HB-<number>.md."""
    return {p.stem for p in Path(handbook).glob("HB-*.md") if re.fullmatch(r"HB-\d+", p.stem)}


def _one_space(text: str) -> str:
    return re.sub(" +", " ", text).strip(" ")


def spec_lines(spec: str) -> list[str]:
    return re.split(r"\r\n|\r|\n", spec)


def find_line(quote: str, spec: str) -> int | None:
    """R-03: the quote must sit inside one spec line. Only extra spaces are forgiven."""
    wanted = _one_space(quote)
    for number, line in enumerate(spec_lines(spec), start=1):
        if wanted in _one_space(line):
            return number
    return None


def check_finding(finding, spec: str, card_ids: set[str]) -> Result:
    """Checks one finding in order and stops at the first problem."""
    def reject(reason):
        return Result(False, reason)

    if not isinstance(finding, dict):
        return reject("not a finding")
    for field in FIELDS:  # R-02
        value = finding.get(field)
        if not isinstance(value, str) or (field != "why" and not value.strip()):
            return reject(f"missing field: {field}")
    if finding["role"] not in ROLES:
        return reject(f"unknown role: {finding['role']}")
    if finding["severity"] not in SEVERITIES:
        return reject(f"unknown severity: {finding['severity']}")
    if finding["risk"] not in RISKS:
        return reject(f"unknown risk: {finding['risk']}")
    if finding["severity"] == "Security" and finding["risk"] == "None":  # severity.md rule 2
        return reject("security finding names no risk (C, I or A)")

    line_number = find_line(finding["cited_line"], spec)  # R-03
    if line_number is None:
        return reject("citation not verbatim")
    if not finding["why"].strip():  # R-04
        return reject("no reason given")
    if finding["practice_id"] not in card_ids:
        return reject(f"no active handbook card: {finding['practice_id']}")
    if not finding["fix_question"].strip().endswith("?"):  # R-05, the edit guard
        return reject("fix is not a question")
    return Result(True, line_number=line_number)
