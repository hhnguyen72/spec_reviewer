"""Slice 5: decide each finding with a reason (R-06, R-07).

Run:  python src/decide.py spec.txt runs/raw/review-....json
Starts a small helper on this computer only (127.0.0.1) and opens the report with
an Accept and a Reject button under every finding. Every decision needs a reason
of at least 15 characters and decides exactly one finding. Decisions are saved at
once, next to the review, and a changed decision keeps the old one in the log.
Press Ctrl+C to stop. Nothing is sent anywhere else.
"""
from __future__ import annotations

import argparse
import hmac
import json
import secrets
import sys
import threading
import urllib.parse
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from check_findings import ROOT, read_inputs, safe, show_missing, sort_findings
from live_review import load_cards
from output_gate import spec_lines
from report import REASONS, TEMPLATES, build, finding_id, load_examples

MIN_REASON = 15  # decided by Hung, 2026-12-17 (5a)
MAX_BODY = 20_000
DECISIONS = ("accept", "reject")


def latest(log_path: Path) -> dict:
    """{finding id: its newest decision}. The log keeps every older one (5c)."""
    found = {}
    if log_path.exists():
        for line in log_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                entry = json.loads(line)
                found[entry["finding"]] = entry
    return found


class Helper(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, spec, findings, cards, missing, log_path, title=None):
        super().__init__(("127.0.0.1", 0), _Handler)
        self.spec, self.cards, self.missing, self.log_path, self.title = spec, cards, missing, Path(log_path), title
        kept, _ = sort_findings(spec, findings, set(cards))
        self.findings = findings
        self.shown = {finding_id(f): f for f, _ in kept}  # only findings that passed the gate can be decided
        self.token = secrets.token_urlsafe(24)
        self.errors: dict[str, str] = {}
        self.examples = load_examples(ROOT / "docs" / "handbook")
        self.lock = threading.Lock()

    @property
    def origins(self) -> set[str]:
        port = self.server_address[1]
        return {f"127.0.0.1:{port}", f"localhost:{port}"}

    def page(self) -> str:
        with self.lock:
            errors, self.errors = self.errors, {}
            decisions = latest(self.log_path)
        return build(self.spec, self.findings, self.cards, self.missing,
                     decide={"token": self.token, "decisions": decisions, "errors": errors}, title=self.title,
                     examples=self.examples)

    def record(self, fid: str, decision: str, reason: str) -> None:
        entry = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "finding": fid,
                 "decision": decision, "reason": reason, "finding_text": self.shown[fid]}
        with self.lock:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8", newline="\n") as log:
                log.write(json.dumps(entry, ensure_ascii=False) + "\n")


def make_server(spec, findings, cards, missing, log_path, title=None) -> Helper:
    return Helper(spec, findings, cards, missing, log_path, title)


class _Handler(BaseHTTPRequestHandler):
    server: Helper

    def log_message(self, *args):  # keep the terminal quiet; decisions go to the log file
        pass

    def _send(self, status: int, body: str = "", location: str | None = None) -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        if location:
            self.send_header("Location", location)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(data)

    def _same_site(self) -> bool:
        """Only this page may decide: right host, no other website, the page's own token."""
        if self.headers.get("Host", "") not in self.server.origins:
            return False
        origin = self.headers.get("Origin")
        if origin is not None and urllib.parse.urlsplit(origin).netloc not in self.server.origins:
            return False
        return self.headers.get("Sec-Fetch-Site", "same-origin") in ("same-origin", "none")

    def do_GET(self):
        if self.headers.get("Host", "") not in self.server.origins:
            return self._send(403, "Refused")
        if urllib.parse.urlsplit(self.path).path != "/":
            return self._send(404, "Not found")
        self._send(200, self.server.page())

    def do_POST(self):
        if not self._same_site():
            return self._send(403, "Refused: this helper only takes decisions from its own page")
        if urllib.parse.urlsplit(self.path).path != "/decide":
            return self._send(404, "Not found")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self._send(400, "Bad request")
        if length > MAX_BODY:
            return self._send(413, "Too large")
        form = urllib.parse.parse_qs(self.rfile.read(length).decode("utf-8", "replace"), keep_blank_values=True)
        if any(len(form.get(key, [])) != 1 for key in ("token", "finding", "decision")) or \
                any(len(form.get(key, [])) > 1 for key in ("reason", "preset", "ref")):
            return self._send(400, "One finding at a time, with one decision and one reason")  # R-07
        if not hmac.compare_digest(form["token"][0], self.server.token):
            return self._send(403, "Refused: this helper only takes decisions from its own page")
        fid, decision = form["finding"][0], form["decision"][0]
        own = " ".join(form.get("reason", [""])[0].split())
        preset = form.get("preset", [None])[0]
        if fid not in self.server.shown or decision not in DECISIONS or (preset is not None and preset not in REASONS):
            return self._send(400, "Unknown finding, decision or reason")
        sentence, problem = REASONS.get(preset, ""), ""
        ref = form.get("ref", [""])[0].strip()
        if preset in TEMPLATES and ref:
            places = list(self.server.shown)
            limit = len(places) if preset == "duplicate" else len(spec_lines(self.server.spec.rstrip()))
            what = "finding #" if preset == "duplicate" else "line "
            if not ref.isdigit() or not 1 <= int(ref) <= limit:
                problem = f"Not saved: {what}{ref} does not exist."
            elif preset == "duplicate" and places[int(ref) - 1] == fid:
                problem = "Not saved: a finding can't be a duplicate of itself."
            else:
                sentence = TEMPLATES[preset][1].format(n=int(ref))
        if problem:
            with self.server.lock:
                self.server.errors[fid] = problem
            return self._send(303, location=f"/#{fid}")
        reason = " ".join(part for part in (sentence, own) if part)
        if len(reason) < MIN_REASON:
            with self.server.lock:
                self.server.errors[fid] = f"Not saved: write a reason of at least {MIN_REASON} characters."
        else:
            self.server.record(fid, decision, reason)
        self._send(303, location=f"/#{fid}")


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Decide each finding with a reason, on this computer only.")
    ap.add_argument("spec", type=Path)
    ap.add_argument("review", type=Path)
    ap.add_argument("--no-open", action="store_true")
    args = ap.parse_args(argv)
    try:
        spec, findings, missing = read_inputs(args.spec, args.review)
    except (OSError, ValueError) as error:
        print(f"REVIEW NOT COMPLETE: {safe(error)}")
        return 2
    log_path = args.review.with_name(args.review.stem + ".decisions.jsonl")
    server = make_server(spec, findings, load_cards(ROOT / "docs" / "handbook"), missing, log_path, args.spec.name)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    show_missing(missing)
    print(f"Decide here: {url}\nDecisions are saved to: {log_path}\nPress Ctrl+C when you are done.", flush=True)
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    done = latest(log_path)
    print(f"\nDecided {sum(fid in done for fid in server.shown)} of {len(server.shown)}.")
    return 2 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
