import pytest

from app.core.redact import redact

SECRETS = [
    ("Call me on 9876543210", "9876543210"),
    ("Call +91 98765 43210 now", "43210"),
    ("Call +91-98765-43210 now", "98765"),
    ("Call 98765 43210", "43210"),
    ("Call 987 654 3210", "654"),
    ("फोन करें ९८७६५४३२१०", "९८७६"),
    ("Call 0\u200b9876543210", "9876543210"),
    ("mail ravi.kumar+x@gmail.com today", "ravi.kumar"),
    ("pay ravi.k@okaxis now", "ravi.k"),
    ("pay 9876543210@ybl now", "9876543210"),
    ("A/c 123456789012 credited", "123456789012"),
    ("A/c XX1234 credited", "1234"),
    ("card 4111 1111 1111 1111 blocked", "1111"),
    ("Aadhaar 2345-6789-0123", "6789"),
    ("PAN ABCDE1234F pending", "ABCDE1234F"),
    ("IFSC HDFC0001234", "HDFC0001234"),
    ("482913 is your OTP", "482913"),
    ("OTP 4431", "4431"),
    ("Dear Ravi Kumar, your parcel", "Ravi"),
    ("प्रिय रमेश आपका पार्सल", "रमेश"),
    ("open http://a.example/user/ravi?id=99887766", "99887766"),
    ("open http://ravi:pass@a.example/x", "pass"),
    ("upi://pay?pa=ravi@ybl&pn=Ravi%20Kumar", "Ravi"),
]


@pytest.mark.parametrize(("message", "secret"), SECRETS)
def test_personal_detail_is_removed(message: str, secret: str) -> None:
    assert secret not in redact(message)


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("Pay Rs 1499 refundable fee", "Pay Rs 1499 refundable fee"),
        ("Pay Rs. 25,000 today", "Pay Rs. 25,000 today"),
        ("Dear Customer your KYC expired", "Dear Customer your KYC expired"),
        ("Update at http://sbi-kyc.example/login?u=1", "Update at [link sbi-kyc.example]"),
        ("आपका खाता बंद हो जाएगा", "आपका खाता बंद हो जाएगा"),
    ],
)
def test_useful_words_stay(message: str, expected: str) -> None:
    assert redact(message) == expected
