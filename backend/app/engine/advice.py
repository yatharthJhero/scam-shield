"""Step 8: what to say to the person: a one-line summary, next steps and limitations."""

from app.engine.types import AnalysisResult, Bilingual, RiskLevel, ScamType

B = Bilingual

TYPE_NAMES: dict[ScamType, Bilingual] = {
    ScamType.UPI_PAYMENT: B("UPI payment scam", "UPI पेमेंट ठगी"),
    ScamType.BANK_KYC: B("bank or KYC scam", "बैंक या KYC ठगी"),
    ScamType.AUTHORITY_THREAT: B('false police or "digital arrest" scam', 'नकली पुलिस या "डिजिटल अरेस्ट" ठगी'),
    ScamType.COURIER: B("courier or parcel scam", "कूरियर या पार्सल ठगी"),
    ScamType.UTILITY_BILL: B("electricity or utility bill scam", "बिजली या बिल के नाम पर ठगी"),
    ScamType.FAMILY_EMERGENCY: B("false family emergency scam", "परिवार की झूठी मुसीबत वाली ठगी"),
    ScamType.JOB_INTERNSHIP: B("job or internship scam", "नौकरी या इंटर्नशिप ठगी"),
    ScamType.TASK_EARNING: B("online task or easy earning scam", "ऑनलाइन टास्क या आसान कमाई वाली ठगी"),
    ScamType.INVESTMENT: B("investment scam", "निवेश के नाम पर ठगी"),
    ScamType.LOTTERY_PRIZE: B("lottery or prize scam", "लॉटरी या इनाम ठगी"),
    ScamType.LOAN_APP: B("loan scam", "लोन ठगी"),
    ScamType.PHISHING_LINK: B("false website link", "नकली वेबसाइट का लिंक"),
    ScamType.MALICIOUS_APP: B("harmful app or screen-sharing scam", "खतरनाक ऐप या स्क्रीन शेयरिंग ठगी"),
    ScamType.REFUND_SUPPORT: B("false refund or customer care scam", "नकली रिफ़ंड या कस्टमर केयर ठगी"),
    ScamType.CALL_FORWARDING: B("call forwarding scam", "कॉल फ़ॉरवर्डिंग ठगी"),
    ScamType.OTHER: B("scam of another kind", "किसी और तरह की ठगी"),
}

_SUMMARY = {
    RiskLevel.HIGH: B(
        "This matches the pattern of a {type}. Do not act on it.",
        "यह {type} के तरीके से मेल खाता है। इस पर कोई कदम न उठाएँ।",
    ),
    RiskLevel.SUSPICIOUS: B(
        "This has some signs of a {type}. Check with the real organisation or person before you do anything.",
        "इसमें {type} के कुछ संकेत हैं। कुछ भी करने से पहले असली संस्था या व्यक्ति से पता करें।",
    ),
    RiskLevel.NO_STRONG_SIGNS: B(
        "We did not find strong warning signs. That does not prove the sender is honest.",
        "हमें ठगी के कोई मज़बूत संकेत नहीं मिले। इससे यह साबित नहीं होता कि भेजने वाला ईमानदार है।",
    ),
    RiskLevel.NOT_ENOUGH_INFO: B(
        "There is not enough text here to judge. Paste the full message if you can.",
        "जाँचने के लिए इतना टेक्स्ट काफ़ी नहीं है। हो सके तो पूरा संदेश डालें।",
    ),
}

LIMITATIONS = B(
    "This is an automatic check of the text only. It can miss new scams and can be wrong about honest messages. We do not open links or check who the sender is.",
    "यह सिर्फ़ टेक्स्ट की अपने-आप होने वाली जाँच है। यह नई ठगी को पहचानने से चूक सकती है और सही संदेश पर भी गलत हो सकती है। हम लिंक नहीं खोलते और भेजने वाले की पहचान नहीं जाँचते।",
)

_ALREADY_PAID = B(
    "If you have already paid or shared a code, call 1930 now and tell your bank. Acting early gives the best chance of stopping the money.",
    "अगर आप पैसे दे चुके हैं या कोई कोड बता चुके हैं, तो अभी 1930 पर फ़ोन करें और अपने बैंक को बताएँ। जल्दी करने से पैसा रुकने की संभावना सबसे ज़्यादा होती है।",
)
_REPORT = B(
    "Keep a screenshot, then report it at cybercrime.gov.in.",
    "स्क्रीनशॉट रखें, फिर cybercrime.gov.in पर शिकायत करें।",
)
_DO_NOT = B(
    "Do not reply, pay, open the link or share any code.",
    "जवाब न दें, पैसे न दें, लिंक न खोलें और कोई कोड न बताएँ।",
)
_VERIFY = B(
    "Contact the organisation or person using a number or app you already trust, not the one in this message.",
    "संस्था या व्यक्ति से उस नंबर या ऐप से संपर्क करें जिस पर आपको पहले से भरोसा है, इस संदेश में दिए नंबर से नहीं।",
)
_CLEAR_STEPS = (
    B(
        "If it asks for money, a code or an app install later, check it again.",
        "अगर बाद में पैसे, कोड या ऐप इंस्टॉल करने की बात आए, तो दोबारा जाँचें।",
    ),
    B(
        "If you did not expect this message, confirm it through the official app or number.",
        "अगर आपको इस संदेश की उम्मीद नहीं थी, तो आधिकारिक ऐप या नंबर से पक्का करें।",
    ),
)
_NO_INFO_STEPS = (
    B("Paste the whole message, including any link or number.", "पूरा संदेश डालें, लिंक या नंबर के साथ।"),
    B(
        "If someone is pressing you for money or a code, stop and talk to a person you trust first.",
        "अगर कोई पैसे या कोड के लिए दबाव बना रहा है, तो रुकें और पहले किसी भरोसेमंद व्यक्ति से बात करें।",
    ),
)

_TYPE_STEP: dict[ScamType, Bilingual] = {
    ScamType.UPI_PAYMENT: B(
        "Do not scan the code or enter your UPI PIN. You never need a PIN to receive money.",
        "कोड स्कैन न करें और UPI PIN न डालें। पैसे पाने के लिए PIN की कभी ज़रूरत नहीं होती।"),
    ScamType.BANK_KYC: B(
        "Open your bank's own app, or call the number printed on your card, to see if anything is really wrong.",
        "अपने बैंक का ऐप खोलें या कार्ड पर छपे नंबर पर फ़ोन करके देखें कि सच में कोई समस्या है या नहीं।"),
    ScamType.AUTHORITY_THREAT: B(
        "Disconnect the call. No officer can arrest you over video or settle a case by money transfer. Tell a family member now.",
        "कॉल काट दें। कोई अधिकारी वीडियो पर गिरफ़्तार नहीं कर सकता और न पैसे लेकर केस बंद कर सकता है। अभी घर में किसी को बताएँ।"),
    ScamType.COURIER: B(
        "Track the parcel in the app or website where you ordered, using your own order number.",
        "जहाँ से ऑर्डर किया था, उसी ऐप या वेबसाइट पर अपने ऑर्डर नंबर से पार्सल देखें।"),
    ScamType.UTILITY_BILL: B(
        "Check the bill in your electricity company's app, or call the number on your last printed bill.",
        "बिजली कंपनी के ऐप में बिल देखें या पिछले छपे बिल पर लिखे नंबर पर फ़ोन करें।"),
    ScamType.FAMILY_EMERGENCY: B(
        "Call the person on their old number, or ask another family member, before sending money.",
        "पैसे भेजने से पहले उस व्यक्ति के पुराने नंबर पर फ़ोन करें या घर के किसी और सदस्य से पूछें।"),
    ScamType.JOB_INTERNSHIP: B(
        "Do not pay any fee. Look for the opening on the company's own careers page and write to them there.",
        "कोई फ़ीस न दें। कंपनी की अपनी वेबसाइट के करियर पेज पर भर्ती देखें और वहीं से संपर्क करें।"),
    ScamType.TASK_EARNING: B(
        "Do not join the group or deposit money, even if they paid you a small amount first.",
        "ग्रुप में न जुड़ें और पैसे जमा न करें, चाहे उन्होंने पहले थोड़े पैसे दिए हों।"),
    ScamType.INVESTMENT: B(
        "Do not transfer money. Check on SEBI's website whether the adviser is registered.",
        "पैसे ट्रांसफर न करें। SEBI की वेबसाइट पर देखें कि सलाहकार पंजीकृत है या नहीं।"),
    ScamType.LOTTERY_PRIZE: B(
        "Do not pay a fee or tax to get a prize, and do not send your ID.",
        "इनाम पाने के लिए कोई फ़ीस या टैक्स न दें और अपना पहचान पत्र न भेजें।"),
    ScamType.LOAN_APP: B(
        "Do not pay before you get the loan. Do not give a loan app access to your contacts or photos.",
        "लोन मिलने से पहले पैसे न दें। लोन ऐप को अपने संपर्क या फ़ोटो देखने की अनुमति न दें।"),
    ScamType.PHISHING_LINK: B(
        "Do not open the link. If you need the service, type its address yourself or use its app.",
        "लिंक न खोलें। अगर सेवा चाहिए, तो उसका पता खुद टाइप करें या उसका ऐप इस्तेमाल करें।"),
    ScamType.MALICIOUS_APP: B(
        "Do not install the app. If you already did, turn off the internet, remove the app, and change your passwords from another phone.",
        "ऐप इंस्टॉल न करें। अगर कर चुके हैं, तो इंटरनेट बंद करें, ऐप हटाएँ और दूसरे फ़ोन से पासवर्ड बदलें।"),
    ScamType.REFUND_SUPPORT: B(
        "Check your real bank balance or order in the official app. Do not send anything back yourself.",
        "आधिकारिक ऐप में अपना असली बैलेंस या ऑर्डर देखें। खुद से कुछ वापस न भेजें।"),
    ScamType.CALL_FORWARDING: B(
        "Do not dial the code. If you already did, dial ##002# now to cancel all call forwarding, then tell your bank.",
        "यह कोड डायल न करें। अगर कर चुके हैं, तो अभी ##002# डायल करके हर तरह की कॉल फ़ॉरवर्डिंग बंद करें, फिर अपने बैंक को बताएँ।"),
}  # fmt: skip


def summary(result: AnalysisResult, lang: str) -> str:
    name = TYPE_NAMES[result.scam_type].get(lang) if result.scam_type else ""
    return _SUMMARY[result.level].get(lang).format(type=name)


def next_steps(result: AnalysisResult, lang: str) -> list[str]:
    if result.level is RiskLevel.NOT_ENOUGH_INFO:
        steps: tuple[Bilingual, ...] = _NO_INFO_STEPS
    elif result.level is RiskLevel.NO_STRONG_SIGNS:
        steps = _CLEAR_STEPS
    else:
        specific = _TYPE_STEP.get(result.scam_type) if result.scam_type else None
        first = (_DO_NOT,) if result.level is RiskLevel.HIGH else ()
        steps = (*first, *((specific,) if specific else ()), _VERIFY, _ALREADY_PAID)
        if result.level is RiskLevel.HIGH:
            steps = (*steps, _REPORT)
    return [step.get(lang) for step in steps]
