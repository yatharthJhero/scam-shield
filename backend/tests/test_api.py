import logging
from datetime import timedelta

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from fastapi.testclient import TestClient
from sqlalchemy import select, text, update

from app.api import analysis as analysis_routes
from app.core.config import get_settings
from app.create_admin import save_admin
from app.db.models import AdminSession, Analysis, Base, Feedback, utc_now
from app.db.session import get_engine, new_session

V1 = "/api/v1"
SCAM = "Your KYC has expired. Account will be blocked today. Update: http://sbi-kyc-update.example/login"
ORIGIN = {"Origin": "http://localhost:3000"}
PASSWORD = "a long test password"


def analyze(client: TestClient, text_: str = SCAM, **extra: object):  # type: ignore[no-untyped-def]
    return client.post(f"{V1}/analyze", json={"text": text_, **extra})


def login(client: TestClient) -> dict[str, str]:
    save_admin("reviewer", PASSWORD)
    response = client.post(
        f"{V1}/admin/login", json={"username": "reviewer", "password": PASSWORD}, headers=ORIGIN
    )
    assert response.status_code == 200
    return {**ORIGIN, "X-CSRF-Token": response.cookies["ss_csrf"]}


# --- analysis ----------------------------------------------------------------------------
def test_analyze_response(client: TestClient) -> None:
    body = analyze(client).json()
    assert body["risk_level"] == "high" and body["scam_type"] == "bank_kyc"
    assert body["extracted"]["urls"][0]["registered_domain"] == "sbi-kyc-update.example"
    assert body["next_steps"] and body["limitations"] and body["engine_version"]
    reason = next(r for r in body["reasons"] if r["id"] == "kyc_problem")
    assert SCAM[reason["start"] : reason["end"]] == "KYC has expired"


def test_never_claims_a_message_is_safe(client: TestClient) -> None:
    for message in (SCAM, "Bro send 200 for lunch", "ok"):
        words = str(analyze(client, message).json()).lower()
        assert not any(w in words for w in (" safe ", "verified", "100% genuine"))


def test_hindi_explanations(client: TestClient) -> None:
    body = analyze(client, language="hi").json()
    for sentence in [
        body["summary"],
        body["limitations"],
        *body["next_steps"],
        *[r["title"] for r in body["reasons"]],
    ]:
        assert any("\u0900" <= c <= "\u097f" for c in sentence)


def test_qr_payment_link(client: TestClient) -> None:
    body = analyze(client, "upi://pay?pa=shop@okaxis&pn=Sharma%20Stores&am=250", input_type="qr").json()
    assert body["risk_level"] == "no_strong_signs"
    assert body["extracted"]["upi"][0]["payee_name"] == "Sharma Stores"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"text": 5},
        {"text": "x" * 5001},
        {"text": "hi", "language": "fr"},
        {"text": "hi", "surprise": 1},
        {"text": None},
    ],
)
def test_invalid_input_uses_one_error_format(client: TestClient, payload: dict[str, object]) -> None:
    response = client.post(f"{V1}/analyze", json=payload)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_input"
    assert "xxxx" not in response.text


def test_empty_text_is_a_calm_answer_not_an_error(client: TestClient) -> None:
    assert analyze(client, "").json()["risk_level"] == "not_enough_info"


def test_other_errors_share_the_format(client: TestClient) -> None:
    assert client.get(f"{V1}/nothing").json()["error"]["code"] == "not_found"
    assert client.get(f"{V1}/analyze").json()["error"]["code"] == "method_not_allowed"
    broken = client.post(f"{V1}/analyze", content=b"{", headers={"Content-Type": "application/json"})
    assert broken.status_code == 422 and "error" in broken.json()


def test_job_form_fields_change_the_result(client: TestClient) -> None:
    offer = {"text": "We are happy to offer you the role of data entry operator at our office."}
    plain = client.post(f"{V1}/analyze/job", json=offer).json()
    with_fee = client.post(
        f"{V1}/analyze/job", json={**offer, "company": "TCS", "email": "tcs.hr@gmail.com", "fee": 1500}
    ).json()
    assert plain["risk_level"] == "no_strong_signs"
    assert with_fee["risk_level"] == "high" and with_fee["scam_type"] == "job_internship"
    assert {"advance_fee", "free_email_company"} <= {r["id"] for r in with_fee["reasons"]}


# --- privacy -----------------------------------------------------------------------------
def test_message_text_is_not_stored(client: TestClient) -> None:
    analyze(client, "Send your OTP to purple-giraffe-42 now")
    with get_engine().connect() as connection:
        for table in Base.metadata.sorted_tables:
            assert "purple-giraffe" not in str(connection.execute(select(table)).all())


def test_errors_do_not_log_the_message(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    def explode(message: str, job: object = None) -> None:
        raise ValueError(f"could not handle {message}")

    monkeypatch.setattr(analysis_routes, "analyse", explode)
    with caplog.at_level(logging.DEBUG):
        response = analyze(client, "purple-giraffe-42 secret")
    assert response.status_code == 500 and response.json()["error"]["code"] == "server_error"
    assert "purple-giraffe" not in caplog.text + response.text
    assert "ValueError" in caplog.text


def test_checking_works_when_the_database_is_down(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from sqlalchemy.exc import OperationalError

    def fail(*_: object) -> None:
        raise OperationalError("insert", {}, Exception("down"))

    monkeypatch.setattr(analysis_routes, "save_analysis", fail)
    assert analyze(client).json()["risk_level"] == "high"


# --- limits and headers ------------------------------------------------------------------
def test_large_body_is_refused(client: TestClient) -> None:
    response = client.post(
        f"{V1}/analyze", content=b"x" * 40_000, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 413 and response.json()["error"]["code"] == "too_large"


def test_rate_limit(client: TestClient) -> None:
    codes = [analyze(client, "hello there friend").status_code for _ in range(31)]
    assert codes[:30] == [200] * 30 and codes[30] == 429


def test_forwarded_header_is_ignored_unless_trusted(client: TestClient) -> None:
    codes = {
        client.post(
            f"{V1}/analyze", json={"text": "hi"}, headers={"X-Forwarded-For": f"10.0.0.{i}"}
        ).status_code
        for i in range(31)
    }
    assert 429 in codes


def test_security_headers_and_cors(client: TestClient) -> None:
    ok = client.get(f"{V1}/health", headers=ORIGIN)
    assert ok.headers["x-content-type-options"] == "nosniff"
    assert "default-src 'none'" in ok.headers["content-security-policy"]
    assert ok.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert (
        "access-control-allow-origin"
        not in client.get(f"{V1}/health", headers={"Origin": "https://evil.example"}).headers
    )


# --- feedback and statistics ---------------------------------------------------------------
def test_feedback_is_redacted_and_given_once(client: TestClient) -> None:
    analysis_id = analyze(client).json()["analysis_id"]
    payload = {
        "analysis_id": analysis_id,
        "verdict": "incorrect",
        "consent": True,
        "message": "Call Ravi on 9876543210",
    }
    first = client.post(f"{V1}/feedback", json=payload)
    assert first.status_code == 201 and first.json()["stored_text"] == "Call Ravi on [phone]"
    assert client.post(f"{V1}/feedback", json=payload).status_code == 409


def test_feedback_message_needs_consent(client: TestClient) -> None:
    analysis_id = analyze(client).json()["analysis_id"]
    base = {"analysis_id": analysis_id, "verdict": "correct"}
    assert client.post(f"{V1}/feedback", json={**base, "message": "hello"}).status_code == 422
    assert client.post(f"{V1}/feedback", json=base).json()["stored_text"] is None


def test_feedback_for_unknown_analysis(client: TestClient) -> None:
    payload = {"analysis_id": "00000000-0000-4000-8000-000000000000", "verdict": "correct"}
    assert client.post(f"{V1}/feedback", json=payload).status_code == 404


def test_stats(client: TestClient) -> None:
    empty = client.get(f"{V1}/stats").json()
    assert empty["total_checks"] == 0 and empty["daily"] == []
    analyze(client)
    analyze(client, "Bro send 200 for lunch")
    body = client.get(f"{V1}/stats").json()
    assert body["by_risk_level"] == {"high": 1, "no_strong_signs": 1}
    assert body["by_scam_type"] == {"bank_kyc": 1}
    assert [(d["total"], d["warned"]) for d in body["daily"]] == [(2, 1)]


# --- admin ---------------------------------------------------------------------------------
def test_admin_needs_login(client: TestClient) -> None:
    assert client.get(f"{V1}/admin/feedback").status_code == 401
    assert client.get(f"{V1}/admin/me").status_code == 401


def test_wrong_password_and_unknown_user_look_the_same(client: TestClient) -> None:
    save_admin("reviewer", PASSWORD)
    answers = [
        client.post(f"{V1}/admin/login", json={"username": name, "password": "wrong"}, headers=ORIGIN)
        for name in ("reviewer", "nobody")
    ]
    assert [a.status_code for a in answers] == [401, 401]
    assert answers[0].json() == answers[1].json()


def test_login_rate_limit(client: TestClient) -> None:
    codes = [
        client.post(f"{V1}/admin/login", json={"username": "a", "password": "b"}).status_code
        for _ in range(6)
    ]
    assert codes[-1] == 429


def test_logins_are_also_limited_for_everyone_together(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(get_settings(), "trusted_proxy_hops", 1)
    codes = [
        client.post(
            f"{V1}/admin/login",
            json={"username": "a", "password": "b"},
            headers={"X-Forwarded-For": f"10.0.0.{n}"},
        ).status_code
        for n in range(21)
    ]
    assert codes == [401] * 20 + [429]


def test_stats_rate_limit(client: TestClient) -> None:
    assert [client.get(f"{V1}/stats").status_code for _ in range(31)][-1] == 429


def test_login_from_another_website_is_refused(client: TestClient) -> None:
    save_admin("reviewer", PASSWORD)
    response = client.post(
        f"{V1}/admin/login",
        json={"username": "reviewer", "password": PASSWORD},
        headers={"Origin": "https://evil.example"},
    )
    assert response.status_code == 403


def test_session_cookie_flags(client: TestClient) -> None:
    save_admin("reviewer", PASSWORD)
    response = client.post(
        f"{V1}/admin/login", json={"username": "reviewer", "password": PASSWORD}, headers=ORIGIN
    )
    session = next(c for c in response.headers.get_list("set-cookie") if c.startswith("ss_session"))
    assert "HttpOnly" in session and "samesite=strict" in session.lower()


def test_review_flow(client: TestClient) -> None:
    for verdict in ("correct", "incorrect"):
        analysis_id = analyze(client).json()["analysis_id"]
        client.post(f"{V1}/feedback", json={"analysis_id": analysis_id, "verdict": verdict})
    headers = login(client)
    page = client.get(f"{V1}/admin/feedback", params={"page_size": 1}).json()
    assert page["total"] == 2 and len(page["items"]) == 1
    assert page["items"][0]["created_at"].endswith("Z"), "without a zone, browsers show the wrong hour"
    wrong = client.get(f"{V1}/admin/feedback", params={"verdict": "incorrect"}).json()["items"]
    assert len(wrong) == 1

    url = f"{V1}/admin/feedback/{wrong[0]['id']}"
    assert client.patch(url, json={"status": "reviewed"}).status_code == 403  # no CSRF token
    assert (
        client.patch(
            url, json={"status": "reviewed"}, headers={**headers, "X-CSRF-Token": "guess"}
        ).status_code
        == 403
    )
    assert client.patch(url, json={"status": "reviewed"}, headers=headers).json()["status"] == "reviewed"
    assert client.get(f"{V1}/admin/feedback", params={"status": "new"}).json()["total"] == 1


def test_logout_ends_the_session_on_the_server(client: TestClient) -> None:
    headers = login(client)
    token = client.cookies["ss_session"]
    assert client.post(f"{V1}/admin/logout", headers=headers).status_code == 204
    client.cookies.set("ss_session", token)
    assert client.get(f"{V1}/admin/me").status_code == 401


def test_expired_session(client: TestClient) -> None:
    login(client)
    with new_session() as db:
        db.execute(update(AdminSession).values(expires_at=utc_now() - timedelta(minutes=1)))
        db.commit()
    assert client.get(f"{V1}/admin/me").status_code == 401


# --- database ------------------------------------------------------------------------------
def test_migrations_match_the_models(client: TestClient) -> None:
    with get_engine().connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), Base.metadata) == []


def test_database_refuses_text_without_consent(client: TestClient) -> None:
    from sqlalchemy.exc import IntegrityError

    analyze(client)
    with new_session() as db:
        analysis = db.scalars(select(Analysis)).one()
        db.add(Feedback(analysis_id=analysis.id, verdict="correct", redacted_text="oops"))
        with pytest.raises(IntegrityError):
            db.commit()


def test_health(client: TestClient) -> None:
    body = client.get(f"{V1}/health").json()
    assert body["status"] == "ok" and body["engine_version"]
    with get_engine().connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar() == 1
