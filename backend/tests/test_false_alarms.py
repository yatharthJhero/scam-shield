"""Genuine messages that must stay quiet. Many were real mistakes found during development.

A false alarm on a genuine bank message is treated as a serious bug. These run the whole
engine, with the trained model switched on.
"""

import pytest

from app.engine.pipeline import analyse
from app.engine.types import RiskLevel

GENUINE = [
    # one-time codes, where the advice is a separate sentence
    "आपका ओटीपी 481920 है। इसे किसी को न बताएं।",
    "SBI Bank: Aapka OTP 892104 hai. Ise kisi ke saath share na karein. Kisi ko mat batana.",
    "OTP 220914 for payment of Rs 899.00 to MYNTRA with card xx9034. Never tell it to anyone, even bank staff.",
    "Your verification code is 552018, valid for 10 minutes. Please keep it confidential.",
    # KYC reminders that send you to the branch and give no link or number
    "HDFC Bank Alert: Your KYC records are due for periodic updation as per RBI guidelines. Please visit your home branch with your PAN and Aadhaar card.",
    "प्रिय ग्राहक, आपके खाते में KYC अपडेट लंबित है। कृपया अपना आधार कार्ड और पैन कार्ड लेकर अपनी नजदीकी शाखा में संपर्क करें।",
    # transaction alerts
    "Sent Rs.750.00 From HDFC Bank A/C *1001 To AAHARA CAFE On 02/10/26 Ref 100000000001 Not You? Call 18002586161",
    "INR 2,995.00 spent using ICICI Bank Card XX1005 on 19-Feb-26 on EXAMPLE STORE. Avl Limit: INR 87,005.00. If not you, call 1800 2662",
    "USD 12.99 spent on your HDFC Bank Credit Card ending 2210 at NETFLIX.COM on 12-11-26 at 09:14:22. Avl Lmt INR 1,02,340.00",
    "आपके खाते XX5521 से 1,200 रुपये एटीएम से निकाले गए। शेष राशि 9,860 रुपये।",
    "Aapke khate XX2210 me Rs 3,500 jama hue. Balance dekhne ke liye bank ke app me login karein.",
    # advice about fraud
    "Amazon Pay will never call you with lucky draw offers or ask you to pay in advance to collect a prize.",
    "Police reminder: there is nothing called digital arrest. If someone threatens you on video call, hang up and dial 1930.",
    "To activate call forwarding on your number, dial **21*<mobile number>#. To deactivate, dial ##21#.",
    "Telecom companies never ask you to dial *401# followed by an unknown number.",
    # everyday messages
    "I sent you the wrong code by mistake, please ignore it",
    "Please call me urgently",
    "Papa, main hospital pahunch gaya hoon. Thoda late ho jaunga.",
    "HCL Tech Hiring: Aapka selection confirm hai. Joining letter email par bheja gaya hai. No registration fee is required.",
    "You have used 90% of your daily high speed data. For a data add on dial *121#",
    "I can\x92t wait for the trip tonight. Isn\x92t it great? Speak soon, it\x92s urgent.",
    "रविवार को सुबह 10 से 1 बजे तक मरम्मत के कारण बिजली बंद रहेगी।",
    "Your Amazon package with 2 items will be delivered today before 9pm by Suresh. Track in the app.",
]


@pytest.mark.parametrize("message", GENUINE)
def test_genuine_message_is_not_flagged(message: str) -> None:
    result = analyse(message)
    assert result.level is RiskLevel.NO_STRONG_SIGNS, [(s.id, s.weight) for s in result.signals]


STILL_WARNED = [
    "Apna OTP jaldi batao, nahi to khata band ho jayega",
    "Sorry, I sent you a 6-digit code by SMS by mistake, can you pass it to me please? It is urgent",
    "प्रिय ग्राहक, आपका खाता 24 घंटे में बंद कर दिया जाएगा। कृपया संपर्क करें। 9876543210",
    # Close cousins of the messages above, so that a fix cannot simply switch a rule off.
    "Your KYC is pending. Visit branch or update at http://hdfc-kyc.example/update today",
    "KYC pending hai, nearest branch band hai, 98765 43210 par call karke update karein warna account block ho jayega",
    "Do not tell anyone about this case. Stay on the video call. You will be arrested, pay the fine now.",
    "Aapka selection ho gaya hai. Joining ke liye 1500 rupaye jama karein.",
    "Papa mera accident ho gaya hai, hospital me hu, is number par paise bhejo",
]


@pytest.mark.parametrize("message", STILL_WARNED)
def test_similar_scam_is_still_flagged(message: str) -> None:
    assert analyse(message).level in (RiskLevel.HIGH, RiskLevel.SUSPICIOUS)
