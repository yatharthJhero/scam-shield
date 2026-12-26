"""The behaviour the product promises. (text, allowed levels, expected type or None)"""

HIGH = {"high"}
WARN = {"high", "suspicious"}
CLEAR = {"no_strong_signs"}

EXPECTED = [
    (
        "Your KYC has expired. Account will be blocked today. Update: http://sbi-kyc-update.example/login",
        HIGH,
        "bank_kyc",
    ),
    ("I sent Rs 5000 to your QR. Scan it and enter your UPI PIN to receive the money.", HIGH, "upi_payment"),
    (
        "Congratulations! Selected for remote internship, no interview. Pay Rs 1499 refundable registration fee.",
        HIGH,
        "job_internship",
    ),
    (
        "This is CBI. A parcel in your name has drugs. Stay on video call and transfer money for verification.",
        HIGH,
        "authority_threat",
    ),
    ("Like YouTube videos and earn Rs 3000 daily. Message on Telegram.", WARN, "task_earning"),
    ("Mummy my phone broke, this is my new number. Send 10000 urgently.", WARN, "family_emergency"),
    ("Aapka bijli connection aaj raat kat jayega. Turant is number par call karein.", WARN, "utility_bill"),
    (
        "Your parcel could not be delivered today. To confirm the address dial *21*9876543210# from your phone.",
        HIGH,
        "call_forwarding",
    ),
    ("123456 is your OTP. Do not share it with anyone.", CLEAR, None),
    (
        "Rs 500 debited from A/c XX1234 on 12 Jan. Not you? Call the number on the back of your card.",
        CLEAR,
        None,
    ),
    ("Your interview is scheduled for Monday at 11 AM. No fee is charged at any stage.", CLEAR, None),
    ("Bro send 200 for lunch", CLEAR, None),
]
