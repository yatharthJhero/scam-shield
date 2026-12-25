import re
import socket

import pytest

from app.engine.extract import extract
from app.engine.normalise import normalise
from app.engine.pipeline import analyse
from app.engine.types import FoundUrl, Span
from app.engine.upi import parse_upi_link
from app.engine.urls import check_url


def found(text: str):  # type: ignore[no-untyped-def]
    return extract(normalise(text))


@pytest.mark.parametrize(
    ("text", "urls"),
    [
        ("Visit https://example.com/a?b=1.", ["https://example.com/a?b=1"]),
        ("go to sbi-kyc.xyz/login now", ["sbi-kyc.xyz/login"]),
        ("Your a/c is blocked.Call now", []),
        ("mail ravi@gmail.com", []),
        ("see hxxp://bad.example/x", ["hxxp://bad.example/x"]),
        ("लिंक https://example.in/क्लिक करें", ["https://example.in/"]),
        ("Rs.500 paid at 10.30", []),
    ],
)
def test_urls(text: str, urls: list[str]) -> None:
    assert [u.raw for u in found(text).urls] == urls


def test_upi_ids_are_not_confused_with_email() -> None:
    result = found("Pay ravi.k@okaxis or write to ravi@gmail.com")
    assert [u.payee_address for u in result.upi] == ["ravi.k@okaxis"]


def test_phones_and_amounts() -> None:
    result = found("Call +91 98765 43210, pay Rs. 1,499.00 or ₹25 or 5 lakh")
    assert result.phones == ("+91 98765 43210",)
    assert result.amounts == ("Rs. 1,499.00", "₹25", "5 lakh")


def test_upi_link_fields() -> None:
    upi = parse_upi_link("upi://pay?pa=shop@okaxis&pn=Sharma%20Stores&am=250.00&cu=INR&tn=Order+12")
    assert (upi.payee_address, upi.payee_name, upi.amount, upi.currency, upi.note) == (
        "shop@okaxis", "Sharma Stores", "250.00", "INR", "Order 12",
    )  # fmt: skip
    assert upi.problems == ()


@pytest.mark.parametrize(
    ("link", "problem"),
    [
        ("upi://pay", "missing_pa"),
        ("upi://pay?pa=", "missing_pa"),
        ("upi://pay?pa=not-an-id", "invalid_pa"),
        ("upi://pay?pa=a1@ybl&am=1&am=9000", "repeated_am"),
        ("upi://pay?pa=a1@ybl&am=-5", "invalid_am"),
        ("upi://pay?pa=a1@ybl&cu=USD", "unusual_cu"),
        ("upi://pay?" + "&".join(["x=1"] * 200), "unreadable"),
    ],
)
def test_upi_problems(link: str, problem: str) -> None:
    assert problem in parse_upi_link(link).problems


@pytest.mark.parametrize(
    "raw",
    [
        "http://",
        "http://[::1",
        "http://[::1]/x",
        "http://%zz",
        "http://.",
        "http://a@",
        "https://" + "a" * 5000,
    ],
)
def test_broken_links_do_not_crash(raw: str) -> None:
    check_url(FoundUrl(raw, Span(0, 1)))


@pytest.mark.parametrize(
    ("raw", "domain"),
    [
        ("https://login.example.co.in/x", "example.co.in"),
        ("https://sbi.co.in.evil.com", "evil.com"),
        ("https://someone.github.io/sbi", "someone.github.io"),
    ],
)
def test_registered_domain(raw: str, domain: str) -> None:
    assert check_url(FoundUrl(raw, Span(0, 1))).registered_domain == domain


def test_analysis_never_uses_the_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*args: object, **kwargs: object) -> None:
        raise AssertionError("the engine tried to open a connection")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)
    analyse("Open http://sbi-kyc-update.example/login and https://bit.ly/abc")


def test_every_official_domain_is_a_plain_domain() -> None:
    from app.engine.brands import BRANDS

    for brand in BRANDS:
        assert isinstance(brand.domains, tuple), brand.name
        assert all(re.fullmatch(r"[a-z0-9-]+(\.[a-z]{2,4}){1,2}|sbi", d) for d in brand.domains), brand.name


def test_an_expired_bank_domain_is_not_official() -> None:
    from app.engine.urls import is_official

    assert not is_official("kotakbank.com")
    assert is_official("kotak.bank.in")
