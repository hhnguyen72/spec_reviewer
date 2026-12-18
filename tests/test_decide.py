"""Slice 5: decide each finding with a reason (R-06, R-07). Local only, no Claude calls (R-14)."""
import http.client
import json
import threading
import urllib.parse

import pytest

import decide
from report import finding_id

SPEC = "Title line\nA booking is cancelled if the member is late.\nStaff can view all bookings."
CARDS = {"HB-01": "Make it measurable: replace judgment words.", "HB-05": "Name who can see it: say which role."}
F1 = {"role": "Tester", "severity": "Blocker", "risk": "None", "cited_line": "A booking is cancelled if the member is late.",
      "why": "Nobody can test late.", "practice_id": "HB-01", "fix_question": "How late is late?"}
F2 = {**F1, "role": "Security", "severity": "Security", "risk": "Confidentiality", "cited_line": "Staff can view all bookings.",
      "why": "Everyone sees everything.", "practice_id": "HB-05", "fix_question": "Who needs it?"}
GOOD = "Limits are needed for fairness."


@pytest.fixture
def helper(tmp_path):
    servers = []

    def start(missing=None, findings=(F1, F2)):
        server = decide.make_server(SPEC, list(findings), CARDS, missing or {}, tmp_path / "decisions.jsonl")
        threading.Thread(target=server.serve_forever, daemon=True).start()
        servers.append(server)
        return server
    yield start
    for server in servers:
        server.shutdown()
        server.server_close()


def call(server, method="GET", path="/", form=None, headers=None):
    host, port = server.server_address[:2]
    conn = http.client.HTTPConnection(host, port, timeout=5)
    body = urllib.parse.urlencode(form, doseq=True) if form is not None else None
    sent = {"Host": f"127.0.0.1:{port}", "Origin": f"http://127.0.0.1:{port}"} if method == "POST" else {"Host": f"127.0.0.1:{port}"}
    sent.update(headers or {})
    if body is not None:
        sent["Content-Type"] = "application/x-www-form-urlencoded"
    conn.request(method, path, body=body, headers=sent)
    response = conn.getresponse()
    return response.status, response.read().decode("utf-8")


def post(server, finding=F1, decision="accept", reason=GOOD, **changes):
    form = {"token": server.token, "finding": finding_id(finding), "decision": decision, "reason": reason, **changes}
    return call(server, "POST", "/decide", form)


def log_lines(tmp_path):
    path = tmp_path / "decisions.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def test_server_only_listens_on_this_computer(helper):
    assert helper().server_address[0] == "127.0.0.1"


def test_reason_shorter_than_15_characters_is_refused_and_nothing_is_saved(helper, tmp_path):
    server = helper()
    status, _ = post(server, reason="   too short    ")
    assert status == 303 and log_lines(tmp_path) == []
    page = call(server)[1]
    assert "at least 15 characters" in page and "Decided <b>0</b>" in page


def test_decision_is_saved_and_still_there_after_restart(helper, tmp_path):
    assert post(helper())[0] == 303
    [entry] = log_lines(tmp_path)
    assert entry["finding"] == finding_id(F1) and entry["decision"] == "accept" and entry["reason"] == GOOD
    assert entry["finding_text"]["why"] == F1["why"], "the log shows what was decided, not just an id"
    page = call(helper())[1]
    assert "Accepted" in page and GOOD in page and "Decided <b>1</b> / 2" in page


def test_a_changed_decision_keeps_both_in_the_log_and_shows_the_latest(helper, tmp_path):
    server = helper()
    post(server)
    post(server, decision="reject", reason="On second thought this is out of scope.")
    assert [e["decision"] for e in log_lines(tmp_path)] == ["accept", "reject"]
    page = call(server)[1]
    assert "Rejected" in page and "Accepted" not in page and "Decided <b>1</b> / 2" in page


def test_one_request_can_never_decide_two_findings(helper, tmp_path):
    server = helper()
    form = {"token": server.token, "finding": [finding_id(F1), finding_id(F2)], "decision": "accept", "reason": GOOD}
    assert call(server, "POST", "/decide", form)[0] == 400 and log_lines(tmp_path) == []


def test_page_offers_no_control_for_more_than_one_finding(helper):
    page = call(helper())[1]
    assert page.count('<form class="decide"') == 2 and page.count('name="finding"') == 2
    assert "accept all" not in page.lower() and "<script" not in page


@pytest.mark.parametrize("headers", [{"Origin": "http://evil.example"}, {"Sec-Fetch-Site": "cross-site"}, {"Host": "evil.example"}])
def test_a_request_from_another_website_is_refused(helper, tmp_path, headers):
    server = helper()
    form = {"token": server.token, "finding": finding_id(F1), "decision": "accept", "reason": GOOD}
    assert call(server, "POST", "/decide", form, headers)[0] == 403 and log_lines(tmp_path) == []


def test_a_request_without_the_page_token_is_refused(helper, tmp_path):
    assert post(helper(), token="guess")[0] == 403 and log_lines(tmp_path) == []


def test_an_unknown_finding_or_decision_is_refused(helper, tmp_path):
    server = helper()
    assert post(server, finding={"made": "up"})[0] == 400
    assert post(server, decision="accept-all")[0] == 400 and log_lines(tmp_path) == []


def test_every_finding_decided_is_said_only_when_it_is_true(helper):
    server = helper()
    post(server)
    assert "Every finding decided" not in call(server)[1]
    post(server, finding=F2, decision="reject", reason="Staff need this for their job.")
    assert "Every finding decided" in call(server)[1]


def test_a_review_with_a_missing_agent_is_never_called_complete(helper):
    server = helper(missing={"PM": "no answer"})
    post(server)
    post(server, finding=F2, decision="reject", reason="Staff need this for their job.")
    page = call(server)[1]
    assert "Review not complete" in page and "Every finding decided" not in page and "not complete" in page


def test_the_reason_is_shown_as_text_only(helper):
    server = helper()
    post(server, reason="<script>alert(1)</script> is not allowed")
    page = call(server)[1]
    assert "<script>alert" not in page and "&lt;script&gt;" in page


def test_page_may_send_forms_only_to_itself(helper):
    assert "form-action 'self'" in call(helper())[1]


def test_a_huge_request_is_refused(helper, tmp_path):
    server = helper()
    assert post(server, reason="x" * 200_000)[0] == 413 and log_lines(tmp_path) == []


# --- Reason chips (Hung, 18 Dec: option B in all versions)

def test_a_chip_alone_saves_its_full_sentence(helper, tmp_path):
    from report import REASONS
    assert post(helper(), reason="", preset="duplicate")[0] == 303
    assert log_lines(tmp_path)[0]["reason"] == REASONS["duplicate"]


def test_a_chip_and_your_own_words_are_saved_together(helper, tmp_path):
    from report import REASONS
    post(helper(), reason="see #4", preset="duplicate")
    assert log_lines(tmp_path)[0]["reason"] == REASONS["duplicate"] + " see #4"


def test_an_unknown_chip_or_two_chips_are_refused(helper, tmp_path):
    server = helper()
    assert post(server, preset="accept-all")[0] == 400
    form = {"token": server.token, "finding": finding_id(F1), "decision": "accept", "reason": "", "preset": ["real", "scope"]}
    assert call(server, "POST", "/decide", form)[0] == 400 and log_lines(tmp_path) == []


# --- Reason templates with a blank (Hung, 18 Dec)

def test_a_template_with_a_number_builds_a_full_sentence(helper, tmp_path):
    server = helper()
    post(server, reason="", preset="duplicate", ref="1")
    post(server, finding=F2, reason="", preset="covered", ref="2")
    reasons = [e["reason"] for e in log_lines(tmp_path)]
    assert reasons == ["Duplicate of finding #1.", "Already covered by line 2 of the spec."]


def test_a_number_that_does_not_exist_is_refused_and_nothing_is_saved(helper, tmp_path):
    server = helper()
    assert post(server, reason="", preset="duplicate", ref="99")[0] == 303
    assert post(server, reason="", preset="covered", ref="x")[0] == 303
    assert log_lines(tmp_path) == [] and "does not exist" in call(server)[1]


def test_a_finding_cannot_be_a_duplicate_of_itself(helper, tmp_path):
    server = helper()  # worst first: F2 (Security) is finding #1, F1 is finding #2
    post(server, reason="", preset="duplicate", ref="2")
    assert log_lines(tmp_path) == [] and "itself" in call(server)[1]
