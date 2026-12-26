"""Every warning sign the engine knows, as data.

To add a rule: add a `Rule` to TEXT_RULES and at least two positive and two negative
examples to tests/rule_cases.py (a test fails if they are missing).

Patterns run on NORMALISED text (lower case, look-alike letters fixed). `~` in a pattern
means "up to 60 characters in the same sentence", which keeps the patterns readable and
stops words from two different sentences being joined by accident.
"""

from dataclasses import dataclass, field

from app.engine.types import Bilingual, RiskLevel, ScamType, Signal, Span

T = ScamType


@dataclass(frozen=True)
class Rule:
    id: str
    group: str
    weight: int
    title: Bilingual
    explanation: Bilingual
    types: tuple[ScamType, ...] = ()
    # language -> patterns. Empty for signs found by the URL and UPI checks.
    patterns: dict[str, tuple[str, ...]] = field(default_factory=dict)
    supporting: bool = False
    floor: RiskLevel | None = None
    # Skip a match that is negated ("never share your OTP").
    respects_negation: bool = True
    # Skip a match when this pattern is found in the same sentence.
    unless: str | None = None
    # Skip the whole rule when this pattern is found anywhere in the message.
    quiet_when: str | None = None

    @property
    def languages(self) -> tuple[str, ...]:
        return tuple(self.patterns)

    def to_signal(self, span: Span | None = None) -> Signal:
        return Signal(
            id=self.id, group=self.group, weight=self.weight, title=self.title, explanation=self.explanation,
            types=self.types, span=span, supporting=self.supporting, floor=self.floor,
        )  # fmt: skip


# --- building blocks -------------------------------------------------------------------
OTP = r"(?:o[\s.\-]?t[\s.\-]?p\b|one[ -]time (?:password|code)|verification code|ओटीपी)"
PIN = r"(?:(?:upi|atm|m|card|debit card)[ -]?pin\b|\bpin\b(?! ?code)|यूपीआई पिन|पिन(?! कोड))"
SECRET = (
    rf"(?:{OTP}|{PIN}|\bcvv\b|\bpassword|\bpasscode|card (?:number|details|no\b)|"
    r"(?:net ?banking|bank(?:ing)?|account) (?:password|login|credentials)|net ?banking details|कार्ड (?:नंबर|डिटेल)|सीवीवी|पासवर्ड)"
)
MONEY = r"(?:(?:rs\.? ?|inr ?|₹ ?)\d[\d,]*|\d[\d,]*(?:\.\d+)? ?(?:/-|rs\b|rupees|rupaye|lakhs?|k\b|रुपये|रुपए|लाख)|\b\d{3,7}\b)"
FEE_KIND = (
    r"(?:registration|processing|training|security|refundable|onboarding|joining|application|verification|"
    r"enrol?lment|documentation|courier|customs?|clearance|insurance|gst|activation|laptop|id card|"
    r"advance|token|file|release|handling|re-?delivery|stamp duty|certificate|internship|admission|interview)"
)
# "Please visit your branch with your documents" is how a genuine bank asks for KYC. It only
# counts when the message gives no link and no phone number of its own.
BRANCH_VISIT = (
    r"(?s)\A(?!.*(?:https?:|www\.|\bclick here|(?<!\d)[6-9](?:[\s-]?\d){9}))"
    r".*(?:\b(?:visit|nearest|home|nazdeeki|najdiki|nazdiki)\b.{0,40}\b(?:branch|store)\b|शाखा (?:में|जा)|नजदीकी.{0,30}(?:शाखा|स्टोर))"
)
# Codes that switch on call forwarding: *21*, *61*, *62*, *67* and *401*, also written "star 401 star".
# A short number after the code ("*21*100#") is an operator's own menu, not a phone number.
FORWARD_CODE = (
    r"(?:(?<![\d*])\*{1,2} ?(?:21|61|62|67|401) ?\*|\bstar ?(?:21|61|62|67|401) ?star\b)(?! ?\d{1,6}[#*])"
)
FULL_NUMBER = r"\+?\d(?:[ -]?\d){9,12}"
PAY = r"(?:\bpay\b|\bdeposit\b|\btransfer\b|\bsend\b|\bremit\b|\bsubmit\b)"

TEXT_RULES: tuple[Rule, ...] = (
    # ---------------------------------------------------------------- secrets
    Rule(
        id="ask_secret",
        group="secret",
        weight=60,
        floor=RiskLevel.HIGH,
        types=(T.BANK_KYC,),
        title=Bilingual("Asks for a secret code or card details", "गुप्त कोड या कार्ड की जानकारी माँगी गई है"),
        explanation=Bilingual(
            "It asks you to share an OTP, PIN, CVV, password or card details. These work like the key to your money. No bank, company or officer needs you to tell them.",
            "इसमें OTP, PIN, CVV, पासवर्ड या कार्ड की जानकारी बताने को कहा गया है। ये आपके पैसों की चाबी हैं। किसी बैंक, कंपनी या अधिकारी को इन्हें बताने की ज़रूरत नहीं होती।",
        ),
        patterns={
            "english": (
                rf"\b(?:share|send|tell|give|provide|forward|text|whatsapp|disclose|confirm)\b(?: me| us| him| her)?~{SECRET}",
                rf"\breply\b~(?:with|your)~{SECRET}",
                rf"\b(?:need|require|want)\b(?: your| the)~{{20}}{OTP}",
                rf"\bwhat(?:'s| is) (?:the|your) {OTP}",
                r"\bsent\b[^\n]{0,40}\b(?:code|otp)\b[^\n]{0,30}\b(?:mistake|error|accident|mistakenly|accidentally)\b[^\n]{0,80}\b(?:send|share|pass|transfer|forward|give|tell)\b",
            ),
            "hinglish": (
                rf"{SECRET}~{{25}}\b(?:bata\w*|bhej\w*|share kar\w*|send kar\w*|de do|dijiye|dedo|dena hoga|forward kar\w*)\b",
                rf"\b(?:bata\w*|bhej\w*)\b~{{20}}{SECRET}",
            ),
            "hindi": (
                rf"{SECRET}~{{25}}(?:बताएं|बताए|बताओ|बता दें|बताइए|बताइये|भेजें|भेजो|भेजिए|शेयर कर|साझा कर|दें\b|दीजिए|दे दो)",
            ),
        },
        # Drivers and delivery staff really do ask for a delivery OTP. Advice about fraudsters is not a request.
        unless=r"fraudster|report (?:scam|fraud|spam)|scammer|beware|savdhan|सावधान|धोखेबाज|(?:delivery|captain|driver|rider|ride|trip|pickup)(?!.*(?:cancel|refund|block|kyc))|customer care number",
    ),
    Rule(
        id="call_forwarding_code",
        group="secret",
        weight=60,
        floor=RiskLevel.HIGH,
        types=(T.CALL_FORWARDING,),
        title=Bilingual(
            "Asks you to dial a call forwarding code", "कॉल फ़ॉरवर्ड करने वाला कोड डायल करने को कहा गया है"
        ),
        explanation=Bilingual(
            "Codes such as *21* or *401* followed by a number send your calls to that number. The other person can then receive your bank's calls and the codes read out in them.",
            "*21* या *401* जैसे कोड के बाद नंबर लगाकर डायल करने से आपकी कॉल उस नंबर पर जाने लगती हैं। फिर बैंक की कॉल और उनमें बताए गए कोड सामने वाले को मिल सकते हैं।",
        ),
        patterns={
            "english": (
                rf"\b(?:dial|call|press|type|enter)\b~{{40}}{FORWARD_CODE}",
                rf"{FORWARD_CODE} ?{FULL_NUMBER}",
            ),
            "hinglish": (
                rf"{FORWARD_CODE}~{{40}}\b(?:dial|call|type|press|enter) (?:kar\w*|kijiye|kijiyega|kr\w*)\b",
            ),
            "hindi": (rf"{FORWARD_CODE}~{{40}}(?:डायल|कॉल|टाइप|दबाएं|दबाइए)",),
        },
        # Its own check for "do not dial": in "could not be delivered, dial ..." the "not" is about the parcel.
        respects_negation=False,
        unless=(
            r"fraudster|scammer|beware|savdhan|सावधान|धोखेबाज|forwarding (?:scam|fraud)"
            r"|\b(?:never|do not|don'?t|donot|not to|should not|shouldn'?t|must not|avoid|without)\b(?: ever| please)? (?:dial|call|press|typ|enter)"
            r"|\b(?:never|not|won'?t|no one|nobody)\b(?: \w+){0,2} asks?\b"
            r"|\b(?:dial|call|type|press|enter) (?:mat|na|nahin?)\b(?! toh?\b)|\b(?:mat|kabhi na|kabhi nahin?) (?:dial|call|type|press|enter)\b"
            r"|(?:डायल|कॉल|टाइप) (?:कभी )?(?:मत|न|नहीं)(?![\u0900-\u097f])(?! तो)|(?:मत|न) (?:डायल|कॉल|टाइप)"
        ),
        # An operator's help text says openly what the code does and leaves the number for you to fill in.
        quiet_when=rf"(?s)\A(?!.*{FORWARD_CODE} ?{FULL_NUMBER}).*(?:\bforward|\bdivert|फॉरवर्ड)",
    ),
    Rule(
        id="pin_to_receive",
        group="secret",
        weight=70,
        floor=RiskLevel.HIGH,
        types=(T.UPI_PAYMENT,),
        title=Bilingual(
            "Says to scan or enter a PIN to receive money", "पैसे पाने के लिए स्कैन करने या PIN डालने को कहा गया है"
        ),
        explanation=Bilingual(
            "Scanning a QR code and entering your UPI PIN always SENDS money. You never need to do either to receive money.",
            "QR कोड स्कैन करके UPI PIN डालने से पैसे हमेशा आपके खाते से जाते हैं। पैसे पाने के लिए इन दोनों की कभी ज़रूरत नहीं होती।",
        ),
        patterns={
            "english": (
                r"\b(?:scan|enter|type|put|use|approve|accept)\b~(?:\bqr\b|\bpin\b(?! ?code)|\bcode\b|payment request|collect request|\bit\b)~(?:to|and|for|you will|you'll)~{25}\b(?:receiv\w*|get (?:the |your |rs|₹|\d|money|refund|cash|paid)|claim|collect (?:the|your|money)|credited|refund)",
                r"\b(?:to|for) (?:receiv\w*|get|claim|collect|accept)\b~(?:money|payment|amount|refund|cashback|prize|rs|₹|\d{3})~(?:scan|enter)~(?:\bqr\b|\bpin\b|\bcode\b)",
            ),
            "hinglish": (
                r"(?:\bqr\b|\bpin\b|\bcode\b)~(?:scan|dal\w*|daal\w*|enter|laga\w*)~(?:paise|paisa|payment|amount|refund|rs|₹|\d{3}|money)~{25}(?:mil\w*|aa ?ja\w*|aayeg\w*|aaeng\w*|receive|prapt|credit)",
                r"(?:paise|paisa|payment|refund|amount)~{20}(?:paane|pane|lene|receive|prapt)~{20}(?:ke liye|karne)~(?:scan|\bqr\b|\bpin\b)",
            ),
            "hindi": (
                r"(?:पैसे|पैसा|रकम|राशि|रिफंड|भुगतान|रुपये)~{20}(?:पाने|प्राप्त|लेने)~(?:स्कैन|पिन|\bpin\b|\bqr\b|क्यूआर)",
                r"(?:स्कैन|पिन|\bpin\b|\bqr\b|क्यूआर)~(?:पैसे|पैसा|रकम|राशि|रिफंड|रुपये)~{25}(?:मिल|आ जा|प्राप्त|पाएं)",
            ),
        },
        unless=r"\b(?:never|only when you pay|sends? money|not needed|not required)\b|ज़रूरत नहीं|जरूरत नहीं|zaroorat nahi|zarurat nahi",
    ),
    Rule(
        id="enter_secret_online",
        group="secret",
        weight=22,
        types=(T.PHISHING_LINK, T.BANK_KYC),
        title=Bilingual("Asks you to type bank or ID details", "बैंक या पहचान की जानकारी भरने को कहा गया है"),
        explanation=Bilingual(
            "It asks you to enter or update bank, card, PAN or Aadhaar details. Do this only in your bank's own app or by typing its address yourself.",
            "इसमें बैंक, कार्ड, PAN या आधार की जानकारी भरने या अपडेट करने को कहा गया है। यह काम सिर्फ़ बैंक के अपने ऐप में या उसका पता खुद टाइप करके करें।",
        ),
        patterns={
            "english": (
                r"\b(?:enter|submit|fill|update|verify|confirm|link|upload|complete)\b~{25}\b(?:pan(?: ?card| no| number| details)?\b|aadh?aa?r|card (?:details|number)|bank (?:details|account)|net ?banking|account (?:details|information)|login details|billing (?:details|information)|payment (?:details|method|information))",
                # Friends and employers ask for this too, so it is not treated like an OTP.
                r"\b(?:share|send|give|provide)\b~{25}\b(?:bank|account) (?:details|information)\b",
            ),
            "hinglish": (
                r"\b(?:pan(?: ?card)?|aadh?aa?r|bank details|card details)\b~{25}\b(?:update|link|verify|submit) (?:kar\w*|kijiye)",
            ),
            "hindi": (r"(?:पैन|आधार|\bpan\b|\baadhaar\b|बैंक)~{25}(?:अपडेट|लिंक|सत्यापित|जमा) कर",),
        },
        quiet_when=BRANCH_VISIT,
        unless=r"report (?:scam|fraud|spam)",
    ),
    # ---------------------------------------------------------------- bank account
    Rule(
        id="kyc_problem",
        group="account_claim",
        weight=22,
        types=(T.BANK_KYC,),
        title=Bilingual("Claims your KYC or account has a problem", "KYC या खाते में समस्या बताई गई है"),
        explanation=Bilingual(
            '"KYC expired" messages are a common way to rush people into opening a false page. Check in your bank\'s own app or at the branch.',
            '"KYC खत्म हो गया" जैसे संदेश लोगों को जल्दी में नकली पेज खुलवाने का आम तरीका हैं। अपने बैंक के ऐप या शाखा में जाँच करें।',
        ),
        patterns={
            "english": (
                r"\bk[ .]?y[ .]?c\b~{35}\b(?:expir\w*|pending|incomplete|not (?:updated|completed|verified|done)|suspend\w*|update|block\w*|required|fail\w*|due|verif\w*)",
                r"\b(?:update|complete|verify|renew|submit|re-?do)\b~{25}\bk[ .]?y[ .]?c\b",
                r"\b(?:pan(?: ?card)?|aadh?aa?r|documents?)\b~{25}\b(?:expired|not (?:updated|linked)|has not been (?:updated|linked))",
            ),
            "hinglish": (
                r"\bkyc\b~{25}\b(?:khatam|khtm|nahi hua|pending|update kar\w*|poora kar\w*|karwa\w*|karva\w*|expire)",
            ),
            "hindi": (r"(?:केवाईसी|\bkyc\b)~{30}(?:समाप्त|खत्म|अपडेट|पूरा कर|अधूर|लंबित|एक्सपायर)",),
        },
        unless=r"successfully|has been (?:updated|completed|verified)|thank you for (?:completing|updating)|सफलतापूर्वक",
        quiet_when=BRANCH_VISIT,
    ),
    Rule(
        id="account_block_threat",
        group="threat",
        weight=22,
        types=(T.BANK_KYC,),
        title=Bilingual("Threatens to block your account, card or SIM", "खाता, कार्ड या SIM बंद करने की धमकी"),
        explanation=Bilingual(
            "It threatens to block something you depend on, so that you act before you check. You always have time to call the official number yourself.",
            "इसमें आपकी ज़रूरी सेवा बंद करने की धमकी है ताकि आप बिना जाँचे कदम उठा लें। आपके पास आधिकारिक नंबर पर खुद फ़ोन करने का समय हमेशा होता है।",
        ),
        patterns={
            "english": (
                r"\b(?:account|a/?c|card|sim(?: card)?|wallet|net ?banking|yono|number|service|profile|whatsapp|upi(?: id)?)\b~{40}\b(?:will|shall|would|going to|to|has|have|is|was|been|get|be)\b~{20}\b(?:block\w*|suspend\w*|deactivat\w*|clos(?:e|ed)|terminat\w*|frozen|freeze|restrict\w*|disabled?|on hold|locked|limited)\b",
                r"\b(?:avoid|prevent|stop)\b~{25}\b(?:block\w*|suspension|deactivation|closure|permanent)",
            ),
            "hinglish": (
                r"\b(?:account|khata|card|sim|number|a/c)\b~{30}\b(?:band|block|suspend|freeze)\b~{12}\b(?:ho ?ja\w*|hoga|kar diya|ho gaya|ho raha|kiya)",
            ),
            "hindi": (
                r"(?:खाता|खाते|अकाउंट|कार्ड|सिम|नंबर|\baccount\b)~{30}(?:बंद|ब्लॉक|निलंबित|फ्रीज)~{15}(?:जाएगा|जायेगा|जाएगी|होगा|दिया|रहा|गया)",
            ),
        },
        # "as requested by you" is how a bank confirms something the customer did.
        unless=r"as (?:per your|requested)|your request|on your request|if not (?:done by )?you|not you\b|successfully|to block (?:your |the )?card",
        quiet_when=BRANCH_VISIT,
    ),
    # ---------------------------------------------------------------- authority
    Rule(
        id="arrest_threat",
        group="threat",
        weight=28,
        types=(T.AUTHORITY_THREAT,),
        title=Bilingual("Threatens arrest or legal action", "गिरफ़्तारी या कानूनी कार्रवाई की धमकी"),
        explanation=Bilingual(
            "It uses fear of arrest or a court case. Real legal notices do not arrive as a message demanding quick action, and no officer can arrest you over a video call.",
            "इसमें गिरफ़्तारी या मुकदमे का डर दिखाया गया है। असली कानूनी नोटिस इस तरह तुरंत कार्रवाई माँगने वाले संदेश से नहीं आता, और कोई अधिकारी वीडियो कॉल पर गिरफ़्तार नहीं कर सकता।",
        ),
        patterns={
            "english": (
                r"\b(?:digital(?:ly)? arrest\w*|arrest warrant|(?:will|shall|can|may|to) be (?:arrested|jailed|prosecuted)|(?:avoid|face) (?:arrest|jail|legal)|non-?bailable|money laundering|legal (?:action|proceedings|notice)|(?:fir|case|complaint) (?:has been |is |was |will be )?(?:registered|filed|lodged)|court (?:summons|notice))",
                r"\b(?:parcel|package|courier|shipment|consignment)\b~\b(?:drugs?|narcotics?|mdma|illegal|fake passports?|contraband)\b",
                r"\b(?:drugs?|narcotics?|mdma|illegal items?|contraband)\b~\b(?:parcel|package|courier|shipment)\b",
            ),
            "hinglish": (
                r"\b(?:giraftar\w*|girftar\w*|arrest)\b~{20}\b(?:ho|kar|kiya|karenge|warrant|hoga|jaoge)",
                r"\b(?:kanooni|kanuni|legal) (?:karyawahi|karyavahi|karwai|action)|\b(?:jail|thane) (?:ja\w*|hogi)|\b(?:fir|case) (?:darj|register|ho gaya)",
            ),
            "hindi": (
                r"गिरफ्तार|डिजिटल अरेस्ट|कानूनी कार्रवाई|कानूनी कार्यवाही|जेल (?:जाना|हो|भेज)|वारंट|(?:एफआईआर|मुकदमा|केस) दर्ज|मनी लॉन्ड्रिंग",
            ),
        },
        unless=r"\bno such thing|nothing called|there is no digital arrest|does not exist|कोई प्रावधान नहीं|awareness",
    ),
    Rule(
        id="authority_claim",
        group="authority",
        weight=14,
        supporting=True,
        types=(T.AUTHORITY_THREAT,),
        title=Bilingual(
            "Claims to be from the police or a government office", "पुलिस या सरकारी दफ़्तर से होने का दावा"
        ),
        explanation=Bilingual(
            "The sender uses the name of an authority. Anyone can type that name, so call the office on a number you find yourself.",
            "भेजने वाला किसी सरकारी संस्था का नाम इस्तेमाल कर रहा है। यह नाम कोई भी लिख सकता है, इसलिए दफ़्तर का नंबर खुद ढूँढकर फ़ोन करें।",
        ),
        patterns={
            "english": (
                r"\b(?:cbi|police|customs (?:department|officer|office)|narcotics|ncb|enforcement directorate|\bed officer|income tax (?:department|officer)|cyber ?(?:crime|cell)|\brbi\b|reserve bank|\btrai\b|supreme court|high court|crime branch|telecom department|\bdot officer|government of india)\b",
            ),
            "hinglish": (
                r"\b(?:thana|sarkari (?:adhikari|daftar)|police (?:station|wale)|cbi (?:se|officer))\b",
            ),
            "hindi": (
                r"सीबीआई|पुलिस|कस्टम|आरबीआई|रिजर्व बैंक|साइबर (?:सेल|क्राइम)|आयकर विभाग|ट्राई\b|सरकारी अधिकारी",
            ),
        },
        respects_negation=False,
    ),
    Rule(
        id="stay_on_call",
        group="secrecy",
        weight=26,
        types=(T.AUTHORITY_THREAT,),
        title=Bilingual(
            "Wants you to stay on a call or keep it secret", "कॉल पर बने रहने या बात छिपाने को कहा गया है"
        ),
        explanation=Bilingual(
            "Keeping you on a call, or telling you not to talk to anyone, stops you from getting help. A genuine office has no reason to do this.",
            "कॉल पर रोके रखना या किसी को न बताने को कहना आपको मदद लेने से रोकता है। असली दफ़्तर को ऐसा करने की ज़रूरत नहीं होती।",
        ),
        patterns={
            "english": (
                r"\b(?:stay|remain|keep|continue)\b~{15}\b(?:on|in)\b~{12}\b(?:video ?call|call|skype|zoom|line|camera)\b",
                r"\b(?:do not|don't|dont|never) (?:disconnect|hang up|cut)\b~{20}\bcall\b",
                r"\b(?:do not|don't|dont|never) (?:tell|inform|discuss|talk|speak|mention|disclose)\b~{25}\b(?:any ?(?:one|body)|family|parents|friends|police|wife|husband|bank)\b",
                r"\bkeep (?:this|it) (?:a )?(?:secret|between us)\b",
                r"\bkeep (?:this|the) (?:matter|case|call|conversation|investigation)\b~{10}\b(?:confidential|secret|private)\b",
            ),
            "hinglish": (
                r"\b(?:kisi ko|ghar ?walo\w* ko|family ko|police ko)\b~{20}\b(?:mat|na|nahi) (?:bata\w*|bol\w*|kehna)",
                r"\b(?:call|video call)\b~{15}\b(?:mat kaat\w*|mat kat\w*|cut mat|disconnect mat|par bane rah\w*|pe rah\w*)",
            ),
            "hindi": (
                r"किसी को~{15}(?:मत|न|नहीं) बता|कॉल~{15}(?:मत काट|न काट|पर बने रह)|वीडियो कॉल पर (?:रह|बने)",
            ),
        },
        respects_negation=False,
        # "Do not disclose your OTP to anyone" is good advice, not secrecy.
        # The advice is often its own sentence: "OTP is 481920. Do not tell anyone."
        quiet_when=rf"{OTP}|{PIN}|\bcvv\b|password|\bcode\b",
    ),
    # ---------------------------------------------------------------- money requests
    Rule(
        id="advance_fee",
        group="money",
        weight=32,
        types=(T.JOB_INTERNSHIP, T.LOAN_APP, T.LOTTERY_PRIZE, T.COURIER),
        title=Bilingual("Asks you to pay a fee first", "पहले फ़ीस देने को कहा गया है"),
        explanation=Bilingual(
            'It asks for money before you get a job, loan, prize or parcel. "Refundable" is only a promise: once you pay, getting it back is very hard.',
            'नौकरी, लोन, इनाम या पार्सल देने से पहले पैसे माँगे गए हैं। "वापस मिल जाएगा" सिर्फ़ एक वादा है; एक बार देने के बाद पैसा वापस पाना बहुत मुश्किल होता है।',
        ),
        patterns={
            "english": (
                rf"{PAY}~{{45}}\b{FEE_KIND}\b~{{20}}\b(?:fees?|charges?|amount|deposit|payment|tax|duty|cost)\b",
                rf"{PAY}~{{25}}\b(?:fees?|charges?|deposit|duty)\b~{{35}}\b(?:to (?:confirm|get|receive|release|claim|start|book|secure|reschedule|avoid)|before|refundable|for (?:registration|training|processing|your (?:laptop|kit|offer|seat|slot)))",
                rf"\b{FEE_KIND} (?:fees?|charges?|deposit|payment|duty|tax)\b~{{30}}(?:{MONEY}|\b(?:required|must|mandatory|refundable|payable|to be paid|pending|unpaid|due)\b)",
                rf"{MONEY}~{{20}}\b(?:refundable|{FEE_KIND}) (?:\w+ )?(?:fees?|charges?|deposit|payment)\b",
                r"\bfees? of~{12}\d+~{25}\b(?:refundable|to (?:confirm|release|claim|start))",
            ),
            "hinglish": (
                r"\b(?:registration|processing|training|security|joining|file|advance|courier|gst)\b~{15}\b(?:fees?|charge\w*|amount|paise|rupaye|deposit)\b~{25}\b(?:jama|bhej\w*|dena hoga|de do|dijiye|pay kar\w*|bhar\w*|transfer kar\w*)",
                r"\bfees?\b~{20}\b(?:jama kar\w*|dena hoga|deni hogi|bhej\w*|bhar\w*)",
            ),
            "hindi": (
                r"(?:पंजीकरण|रजिस्ट्रेशन|प्रोसेसिंग|ट्रेनिंग|सिक्योरिटी|एडवांस|फाइल|जीएसटी|अग्रिम|कस्टम)~{20}(?:शुल्क|फीस|चार्ज|राशि|पैसे|रुपये)?~{25}(?:जमा कर|भेज|भुगतान कर|देना होगा|देनी होगी|दें\b)",
            ),
        },
        unless=r"\b(?:thank you for|received|payment of~ was successful)\b|convocation|semester|hostel|tuition|school fees",
    ),
    Rule(
        id="pay_to_verify",
        group="money",
        weight=36,
        types=(T.AUTHORITY_THREAT,),
        title=Bilingual(
            'Asks you to transfer money to "verify" or settle something',
            '"जाँच" या मामला निपटाने के लिए पैसे भेजने को कहा गया है',
        ),
        explanation=Bilingual(
            'No police force, court or bank checks your money by having you transfer it. This is the central step in "digital arrest" fraud.',
            'कोई पुलिस, अदालत या बैंक आपसे पैसे ट्रांसफर करवाकर जाँच नहीं करता। "डिजिटल अरेस्ट" ठगी में यही मुख्य कदम होता है।',
        ),
        patterns={
            "english": (
                rf"{PAY}~{{25}}\b(?:money|funds?|amount|balance|savings|{MONEY})~{{45}}\b(?:for|to|as)\b~{{15}}\b(?:verif\w*|inspection|clear\w*|settle\w*|investigat\w*|close the case|avoid (?:arrest|case)|safe (?:account|custody)|bail|penalty|fine)\b",
                rf"{PAY}~{{20}}\b(?:to|into)\b~{{15}}\b(?:safe|rbi|government|supervision|secret) account\b",
                rf"{PAY}~{{15}}\b(?:fine|penalty|bail)\b",
            ),
            "hinglish": (
                r"\b(?:verification|jaanch|janch|case (?:band|khatam)|jurmana|settlement)\b~{25}\b(?:ke liye)?~{25}\b(?:paise|paisa|amount|rupaye|rs)\b~{20}\b(?:bhej\w*|transfer|jama|do\b)",
            ),
            "hindi": (
                r"(?:जांच|जाँच|सत्यापन|वेरिफिकेशन|जुर्माना|केस बंद)~{25}(?:पैसे|राशि|रकम|रुपये|खाते)~{20}(?:भेज|ट्रांसफर|जमा)",
            ),
        },
        unless=r"e-?challan|traffic",
    ),
    Rule(
        id="wrong_transfer",
        group="money",
        weight=34,
        types=(T.UPI_PAYMENT, T.REFUND_SUPPORT),
        title=Bilingual("Says money was sent to you by mistake", "गलती से पैसे भेज देने का दावा"),
        explanation=Bilingual(
            "People claim a wrong transfer and show a false message as proof. Check your real balance in your bank app. If money did arrive, ask your bank to reverse it instead of sending it back yourself.",
            "लोग गलत ट्रांसफर का दावा करके नकली मैसेज दिखाते हैं। अपने बैंक ऐप में असली बैलेंस देखें। अगर पैसे सच में आए हों, तो खुद वापस भेजने के बजाय बैंक से वापसी करवाएँ।",
        ),
        patterns={
            "english": (
                r"\b(?:mistake\w*|accident\w*|wrong(?:ly)?|error)\b~\b(?:return|send (?:it |the money |them )?back|refund|give (?:it )?back|transfer (?:it )?back|pay (?:it |me )?back|revert)\b",
                r"\b(?:sent|transferr?ed|credited|paid)\b~{40}\b(?:by mistake|mistakenly|accidentally|wrongly|to (?:the )?wrong)\b[^\n]{0,60}\b(?:return|back|refund)\b",
            ),
            "hinglish": (r"\bgalti se\b[^\n]{0,80}\b(?:wapas|vapas|wapis|return|lauta\w*)",),
            "hindi": (r"(?:गलती से|गलत)[^\n]{0,80}(?:वापस|लौटा|रिटर्न)",),
        },
        unless=r"bank will never|do not return",
    ),
    Rule(
        id="send_money",
        group="money",
        weight=12,
        supporting=True,
        types=(),
        title=Bilingual("Asks you to send money", "पैसे भेजने को कहा गया है"),
        explanation=Bilingual(
            "On its own this can be normal. Together with the other signs here, confirm by voice with the real person before you pay.",
            "अकेले यह सामान्य हो सकता है। लेकिन यहाँ दूसरे संकेत भी हैं, इसलिए पैसे देने से पहले असली व्यक्ति से फ़ोन पर बात करके पक्का करें।",
        ),
        patterns={
            "english": (
                rf"{PAY}(?: me| us| him| her)?~{{20}}(?:{MONEY}|\bmoney\b|\bfunds\b|\bamount\b)",
                r"\bneed\b~{15}(?:money|cash|\d{4,6})",
            ),
            "hinglish": (
                rf"(?:{MONEY}|\bpaise\b|\bpaisa\b)~{{20}}\b(?:bhej\w*|transfer|daal\w*|dal do|chahiye|gpay|send) ?(?:kar\w*|do|de)?",
            ),
            "hindi": (r"(?:पैसे|रुपये|रुपए|रकम|राशि|\d{3,6})~{20}(?:भेज|ट्रांसफर|डाल दो|चाहिए|जमा कर)",),
        },
    ),
    # ---------------------------------------------------------------- people you know
    Rule(
        id="relative_new_number",
        group="impersonation",
        weight=28,
        types=(T.FAMILY_EMERGENCY,),
        title=Bilingual("Claims to be someone you know on a new number", "नए नंबर से जान-पहचान का होने का दावा"),
        explanation=Bilingual(
            'A "new number" stops you from recognising the sender. Call the old number, or ask something only that person would know.',
            '"नया नंबर" इसलिए बताया जाता है कि आप भेजने वाले को पहचान न सकें। पुराने नंबर पर फ़ोन करें या ऐसी बात पूछें जो सिर्फ़ वही व्यक्ति जानता हो।',
        ),
        patterns={
            "english": (
                r"\b(?:mum\w*|mom|dad|papa|mama|maa|uncle|aunty|bhaiya|didi|bro(?:ther)?|son|daughter|beta|sir)\b[^\n]{0,80}\b(?:new|temporary|different|another|friend'?s|someone'?s) (?:number|phone|sim)\b",
                r"\b(?:phone|mobile|cell)\b~{25}\b(?:broke\w*|broken|damaged|lost|stolen|smashed|fell|cracked|not working)\b[^\n]{0,50}\b(?:new|temporary|this is my|friend'?s|this) (?:number|phone)?\b",
                r"\b(?:son|daughter|brother|husband|father|friend)\b~{35}\b(?:accident|hospital|arrested|police custody|kidnap\w*)\b",
            ),
            "hinglish": (
                r"\b(?:mummy|papa|maa|bhai|didi|chacha|mama|beta|yaar)\b[^\n]{0,70}\b(?:naya number|new number|dusre (?:number|phone))",
                r"\b(?:phone|mobile)\b~{20}\b(?:toot|tut|kho|gum|kharab|chori)\b[^\n]{0,60}\b(?:number|phone|paise)",
                r"\b(?:beta|bete|bhai|papa|dost)\b~{30}\b(?:accident|hospital|thane)\b",
            ),
            "hindi": (
                r"(?:मम्मी|पापा|मां|भाई|दीदी|बेटा|चाचा)[^\n]{0,70}नया नंबर|फोन~{15}(?:टूट|खो|खराब|चोरी)[^\n]{0,50}नंबर|(?:बेटे|बेटा|भाई|पति)~{25}(?:एक्सीडेंट|दुर्घटना|अस्पताल|पुलिस)",
            ),
        },
        respects_negation=False,
        unless=r"\b(?:pahu?n?ch|poho?n?ch|pohoch)\w*|\breached\b",
    ),
    # ---------------------------------------------------------------- bills
    Rule(
        id="disconnection_threat",
        group="threat",
        weight=26,
        types=(T.UTILITY_BILL,),
        title=Bilingual(
            "Threatens to cut electricity, gas or another service", "बिजली, गैस या दूसरी सेवा काटने की धमकी"
        ),
        explanation=Bilingual(
            "Electricity offices send formal notices. They do not cut the supply tonight and ask you to call a mobile number. Check your bill in the official app or on your last printed bill.",
            "बिजली विभाग औपचारिक नोटिस भेजता है। वह आज रात ही बिजली काटने की बात कहकर मोबाइल नंबर पर फ़ोन करने को नहीं कहता। अपना बिल आधिकारिक ऐप या पिछले छपे बिल से जाँचें।",
        ),
        patterns={
            "english": (
                r"\b(?:electric\w*|power|gas|water|broadband|connection|supply)\b~{40}\b(?:disconnect\w*|dis-?connect\w*|cut(?: ?off)?|stopped|terminated)\b",
                r"\b(?:disconnect\w*|cut off)\b~{25}\b(?:electric\w*|power|gas|water|supply|connection)\b",
            ),
            "hinglish": (
                r"\b(?:bijli|bijlee|light|gas|pani|connection|meter)\b~{35}\b(?:kat\b|kaat\w*|kat ja\w*|cut|band)\b",
            ),
            "hindi": (r"(?:बिजली|गैस|पानी|कनेक्शन|मीटर)~{35}(?:कट |काट|कट जा|बंद)",),
        },
        # Planned outages are genuine public notices.
        unless=r"maintenance|scheduled|planned|restored|shutdown from|inconvenience|मरम्मत|रखरखाव",
    ),
    # ---------------------------------------------------------------- urgency
    Rule(
        id="urgency",
        group="urgency",
        weight=9,
        supporting=True,
        types=(),
        title=Bilingual("Pushes you to act quickly", "जल्दी करने का दबाव"),
        explanation=Bilingual(
            "Hurry leaves no time to check. Taking ten minutes to verify will not harm a genuine request.",
            "जल्दबाज़ी में जाँचने का समय नहीं मिलता। असली काम में दस मिनट रुककर जाँचने से कोई नुकसान नहीं होता।",
        ),
        patterns={
            "english": (
                r"\b(?:urgent\w*|immediate\w*|asap|right now|act (?:now|fast)|hurry|last (?:warning|chance|day|date)|final (?:notice|reminder|warning)|expires? (?:today|soon|in)|limited (?:time|seats|slots)|only \d+ (?:seats|slots)|as soon as possible)\b",
                r"\b(?:within|in|next) (?:the next )?\d+ ?(?:min\w*|hours?|hrs?)\b",
                r"\b(?:today|tonight|by (?:today|tonight|midnight))\b",
            ),
            "hinglish": (
                r"\b(?:turant|jaldi|abhi ke abhi|foran|aaj (?:hi|raat)|aakhri (?:mauka|din|chetavani)|\d+ (?:ghante|minute) (?:mein|me|ke andar))\b",
            ),
            "hindi": (
                r"तुरंत|तत्काल|जल्दी|अभी के अभी|आज (?:ही|रात)|आखिरी (?:मौका|चेतावनी|दिन)|अंतिम (?:चेतावनी|अवसर)|\d+ (?:घंटे|मिनट)",
            ),
        },
    ),
    # ---------------------------------------------------------------- apps
    Rule(
        id="remote_or_apk",
        group="app",
        weight=42,
        floor=RiskLevel.SUSPICIOUS,
        types=(T.MALICIOUS_APP,),
        title=Bilingual(
            "Asks you to install an app file or share your screen",
            "ऐप फ़ाइल इंस्टॉल करने या स्क्रीन शेयर करने को कहा गया है",
        ),
        explanation=Bilingual(
            "An APK file from a message can read your SMS and OTPs. A screen-sharing app lets the caller watch you type your PIN. Install apps only from the official app store.",
            "मैसेज से आई APK फ़ाइल आपके SMS और OTP पढ़ सकती है। स्क्रीन शेयर करने वाला ऐप सामने वाले को आपका PIN टाइप होते दिखा देता है। ऐप सिर्फ़ आधिकारिक ऐप स्टोर से लें।",
        ),
        patterns={
            "english": (
                r"\b(?:install|download|open|click|update)\b~\b(?:any ?desk|team ?viewer|quick ?support|rust ?desk|air ?droid|alpemix|ultraviewer|screen ?shar\w*|\.?apk)\b",
                r"\b(?:any ?desk|team ?viewer|quick ?support|rust ?desk)\b~{40}\b(?:code|id|install|download|app|9 digit)\b",
                r"\bshare your screen\b|(?<![\w-])[\w-]{1,60}\.apk\b|\bapk file\b",
            ),
            "hinglish": (
                r"\b(?:any ?desk|team ?viewer|quick ?support|apk|screen share)\b~{25}\b(?:kar\w*|download|install|daal\w*|kholo|khole\w*)\b",
            ),
            "hindi": (r"(?:एनीडेस्क|टीमव्यूअर|एपीके|\bapk\b|\banydesk\b|स्क्रीन शेयर)~{25}(?:डाउनलोड|इंस्टॉल|कर|खोल)",),
        },
    ),
    # ---------------------------------------------------------------- earning
    Rule(
        id="guaranteed_returns",
        group="returns",
        weight=36,
        types=(T.INVESTMENT,),
        title=Bilingual("Promises guaranteed or very high returns", "पक्के या बहुत ज़्यादा मुनाफ़े का वादा"),
        explanation=Bilingual(
            "No honest investment can guarantee high or fast profit. The profit shown in such apps is often just a number on a screen.",
            "कोई भी ईमानदार निवेश ज़्यादा या तेज़ मुनाफ़े की गारंटी नहीं दे सकता। ऐसे ऐप में दिखने वाला मुनाफ़ा अक्सर स्क्रीन पर लिखा एक अंक भर होता है।",
        ),
        patterns={
            "english": (
                r"\b(?:guarante\w*|assured|sure ?shot|risk[ -]?free|100 ?%|fixed)\b~{25}\b(?:returns?|profits?|income|earnings?|gains?)\b",
                r"\b(?:returns?|profits?)\b~{20}\b(?:guarante\w*|assured)\b",
                r"\b(?:double|triple|2x|3x|5x|10x)\b~{20}\b(?:money|investment|amount|capital|profit)\b",
                r"\b\d{1,4} ?%~{15}(?:returns?|profit|interest)?~{12}\b(?:daily|per day|weekly|per week|in \d+ days|every day)\b",
                r"\binvest\w*\b~{25}\d~{30}\b(?:get|earn|receive|become|return)\b~{20}\d",
            ),
            "hinglish": (
                r"\b(?:paisa|paise|investment|amount)\b~{15}\b(?:double|dugna|duguna|triple)\b",
                r"\b(?:pakka|guaranteed?|roz(?:ana)?|daily)\b~{15}\b(?:munafa|profit|return)\b",
            ),
            "hindi": (
                r"(?:गारंटी|पक्का|रोज|रोजाना|प्रतिदिन)~{20}(?:मुनाफा|रिटर्न|लाभ)|(?:पैसा|पैसे|रकम|निवेश)~{15}(?:दोगुना|डबल|दुगना)",
            ),
        },
        unless=r"fixed deposit|\bfd\b|per annum|\bdata\b|\bbattery\b|\bp\.?a\b",
    ),
    Rule(
        id="pay_for_tasks",
        group="returns",
        weight=32,
        types=(T.TASK_EARNING,),
        title=Bilingual(
            "Offers money for likes, reviews or simple tasks", "लाइक, रिव्यू या आसान काम के बदले पैसे का लालच"
        ),
        explanation=Bilingual(
            "These schemes pay a little at first to win your trust, then ask you to put in larger amounts that you cannot withdraw.",
            "ऐसी योजनाएँ भरोसा जीतने के लिए पहले थोड़े पैसे देती हैं, फिर बड़ी रकम जमा करवाती हैं जो वापस नहीं निकलती।",
        ),
        patterns={
            "english": (
                r"\b(?:lik(?:e|ing)|subscrib\w*|review\w*|rat(?:e|ing)|follow\w*|watch\w*)\b~{45}\b(?:earn|get paid|income|salary|paid|commission|make money)\b",
                r"\b(?:earn|get paid|paid|make money|income)\b~{45}\b(?:lik(?:e|es|ing) |subscrib\w*|reviews?\b|rating|simple tasks?|easy tasks?|online tasks?|watching)",
                r"\b(?:simple|easy|online|daily|prepaid|merchant)\b~{8}\btasks?\b~{35}\b(?:earn|income|paid|commission|salary|rs|₹)",
            ),
            "hinglish": (
                r"\b(?:like|subscribe|review|task|video)\b~{35}\b(?:kama\w*|paise mil\w*|paisa mil\w*)",
                r"\bghar baithe\b~{30}\b(?:kama\w*|earn|paise|income)",
            ),
            "hindi": (r"(?:लाइक|सब्सक्राइब|रिव्यू|टास्क|वीडियो)~{35}(?:कमा|पैसे मिल|पैसे पा)|घर बैठे~{30}(?:कमा|पैसे)",),
        },
    ),
    Rule(
        id="unrealistic_income",
        group="returns",
        weight=16,
        types=(T.TASK_EARNING, T.JOB_INTERNSHIP),
        title=Bilingual("Promises easy daily income", "रोज़ आसान कमाई का वादा"),
        explanation=Bilingual(
            "It promises a large daily or part-time income for little work and no clear employer.",
            "इसमें कम काम के बदले रोज़ बड़ी कमाई का वादा है और नौकरी देने वाला साफ़ नहीं बताया गया।",
        ),
        patterns={
            "english": (
                rf"\b(?:earn|income|salary|make|get|pay)\b~{{25}}{MONEY}~{{15}}\b(?:daily|per day|a day|/ ?day|every day|per hour|weekly|per week)\b",
                rf"\b(?:daily|part[ -]?time|weekly)\b~{{12}}\b(?:salary|income|earnings?|pay)\b~{{15}}{MONEY}",
                r"\bwork from home\b~{35}\b(?:earn|income|salary)\b",
            ),
            "hinglish": (
                r"\b(?:roz|rozana|daily|mahine)\b~{20}\d~{20}\b(?:kama\w*|earn|income|milega|milenge)",
            ),
            "hindi": (r"(?:रोज|रोजाना|प्रतिदिन|महीने)~{20}\d~{20}(?:कमा|मिल)",),
        },
    ),
    Rule(
        id="off_platform",
        group="contact",
        weight=10,
        supporting=True,
        types=(T.TASK_EARNING,),
        title=Bilingual("Moves the chat to WhatsApp or Telegram", "बातचीत WhatsApp या Telegram पर ले जाना"),
        explanation=Bilingual(
            "Moving to a private chat takes you away from places where the sender can be reported or checked.",
            "निजी चैट पर ले जाने से आप उस जगह से दूर हो जाते हैं जहाँ भेजने वाले की शिकायत या जाँच हो सकती है।",
        ),
        patterns={
            "english": (
                r"\b(?:message|contact|join|text|chat|dm|ping|add|reach|click|connect|reply|hr|manager)\b~{30}\b(?:whats ?app|telegram|wa\.me|t\.me)\b",
                r"\b(?:whats ?app|telegram)\b~{20}\b(?:me|us|group|channel|number|now|at|on|:|\+?\d)",
            ),
            "hinglish": (r"\b(?:whats ?app|telegram)\b~{15}\b(?:par|pe|karo|kare\w*|join)\b",),
            "hindi": (r"(?:व्हाट्सएप|व्हाट्सऐप|वाट्सएप|टेलीग्राम|\bwhatsapp\b|\btelegram\b)~{15}(?:पर|कर|जुड़)",),
        },
    ),
    Rule(
        id="call_this_number",
        group="contact",
        weight=8,
        supporting=True,
        types=(T.UTILITY_BILL, T.REFUND_SUPPORT),
        title=Bilingual("Gives you a number to call", "फ़ोन करने के लिए नंबर दिया गया है"),
        explanation=Bilingual(
            "The number in the message belongs to whoever sent it. Use the number on your card, your bill or the official website instead.",
            "मैसेज में दिया नंबर उसी का है जिसने मैसेज भेजा है। इसके बजाय अपने कार्ड, बिल या आधिकारिक वेबसाइट पर लिखा नंबर इस्तेमाल करें।",
        ),
        patterns={
            "english": (
                r"\b(?:call|contact|dial|speak)\b~{35}(?:(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}\b|\b(?:this number|electricity officer|our officer|helpline)\b)",
            ),
            "hinglish": (
                r"\b(?:is|iss|niche|neeche|diye gaye)\b~{12}\bnumber\b~{12}\b(?:par|pe|call|sampark)",
            ),
            "hindi": (
                r"(?:इस|दिए गए|नीचे)~{12}(?:नंबर|नम्बर)~{15}(?:पर|कॉल|संपर्क)",
                r"(?:संपर्क|सम्पर्क|कॉल|फोन) कर[^\n]{0,15}[6-9]\d{4}[ -]?\d{5}",
            ),
        },
        unless=r"back of (?:your|the) card|not you|not done by you|if not you",
    ),
    # ---------------------------------------------------------------- jobs
    Rule(
        id="no_interview_job",
        group="job",
        weight=20,
        types=(T.JOB_INTERNSHIP,),
        title=Bilingual("Offers a job without a real interview", "बिना असली इंटरव्यू के नौकरी"),
        explanation=Bilingual(
            "Genuine employers want to meet or test you first. An instant offer usually leads to a request for money or documents.",
            "असली कंपनी पहले आपसे मिलती है या टेस्ट लेती है। तुरंत मिली नौकरी के बाद अक्सर पैसे या कागज़ात माँगे जाते हैं।",
        ),
        patterns={
            "english": (
                r"\b(?:no|without(?: any)?|zero|skip(?: the)?) (?:interview|exam|test|experience or interview)\b",
                r"\b(?:direct|instant|immediate|spot) (?:joining|selection|hiring|offer letter)\b",
                r"\b(?:selected|shortlisted|hired)\b~{45}\b(?:internship|job|position|role|work from home)\b~{30}\b(?:without|no) ",
            ),
            "hinglish": (
                r"\b(?:bina|without) (?:kisi )?(?:interview|exam|test)\b|\bseedhi? (?:naukri|joining)\b",
            ),
            "hindi": (r"बिना (?:किसी )?(?:इंटरव्यू|परीक्षा|साक्षात्कार)|सीधी (?:नौकरी|भर्ती|जॉइनिंग)",),
        },
        respects_negation=False,
        quiet_when=r"\bwalk[ -]?in\b",
    ),
    Rule(
        id="job_offer",
        group="job",
        weight=6,
        supporting=True,
        types=(T.JOB_INTERNSHIP,),
        title=Bilingual(
            "Mentions a job or internship you may not have applied for",
            "ऐसी नौकरी या इंटर्नशिप की बात जिसके लिए शायद आवेदन नहीं किया",
        ),
        explanation=Bilingual(
            "Ask yourself whether you applied. Check the opening on the company's own careers page.",
            "सोचें कि क्या आपने आवेदन किया था। कंपनी की अपनी वेबसाइट के करियर पेज पर यह भर्ती देखें।",
        ),
        patterns={
            "english": (
                r"\b(?:selected|shortlisted|hiring|recruit\w*|vacanc\w*|offer letter|job (?:offer|opening|opportunity)|part[ -]?time job|internship)\b",
            ),
            "hinglish": (r"\b(?:naukri|job|bharti)\b~{25}\b(?:mil\w*|pakki|lag\w*|chahiye|select)",),
            "hindi": (r"नौकरी|भर्ती|इंटर्नशिप",),
        },
        respects_negation=False,
    ),
    Rule(
        id="free_email_company",
        group="job",
        weight=16,
        types=(T.JOB_INTERNSHIP,),
        title=Bilingual("Uses a free email address for a company", "कंपनी के नाम पर मुफ़्त ईमेल पता"),
        explanation=Bilingual(
            "Large companies write from their own domain. A Gmail, Outlook or Yahoo address can be created by anyone.",
            "बड़ी कंपनियाँ अपने डोमेन वाले ईमेल से लिखती हैं। Gmail, Outlook या Yahoo का पता कोई भी बना सकता है।",
        ),
        patterns={
            "english": (
                r"\b(?:hr|recruit\w*|career\w*|job\w*|hiring|offer|interview|resume|cv|tcs|infosys|wipro|amazon|google|microsoft|accenture|flipkart|reliance|tata)\b[^\n]{0,80}\b[\w.+-]{1,40}@(?:gmail|yahoo|outlook|hotmail|rediffmail|protonmail|ymail)\.",
                r"(?<![\w.+-])(?=[\w.+-]{2,60}@)[\w.+-]{0,40}?(?:hr|career|recruit|jobs|hiring)[\w.+-]{0,40}@(?:gmail|yahoo|outlook|hotmail|rediffmail|protonmail|ymail)\.",
            ),
            "hinglish": (
                r"\b(?:resume|naukri|job)\b[^\n]{0,60}@(?:gmail|yahoo|outlook|hotmail|rediffmail)\.[^\n]{0,20}\b(?:par|pe)\b",
            ),
            "hindi": (r"(?:नौकरी|बायोडाटा|भर्ती)[^\n]{0,60}@(?:gmail|yahoo|outlook|hotmail|rediffmail)\.",),
        },
        respects_negation=False,
    ),
    # ---------------------------------------------------------------- prizes, refunds, loans, parcels
    Rule(
        id="unexpected_prize",
        group="lure",
        weight=27,
        types=(T.LOTTERY_PRIZE,),
        title=Bilingual("Says you won something", "इनाम या लॉटरी जीतने की बात"),
        explanation=Bilingual(
            'You cannot win a draw you did not enter. The "prize" is there to make you pay a fee or give your details.',
            'जिस लॉटरी में आपने हिस्सा नहीं लिया, उसे आप जीत नहीं सकते। यह "इनाम" आपसे फ़ीस या जानकारी लेने के लिए होता है।',
        ),
        patterns={
            "english": (
                r"\b(?:you(?:'ve| have|r (?:number|mobile|sim|whatsapp))?|u) ~{20}\b(?:won|win|selected (?:for|in|as)~{15}(?:prize|lottery|draw|winner|reward)|been chosen)\b~{45}(?:prize|lottery|lakh|crore|rs|₹|£|\$|car|iphone|cash|reward|gift|draw|voucher|award)",
                r"\b(?:lucky (?:draw|winner)|lottery|jackpot|kbc)\b~{40}\b(?:won|winner|win|prize|claim|selected|lakhs?|crores?)\b",
                r"\b(?:claim|collect|redeem)\b~{20}\b(?:prize|reward|gift|winnings|cash ?back|free gift|award)\b",
                r"\b(?:been|were|was) (?:awarded?|picked|chosen as)\b~{30}(?:prize|draw|winner|giveaway|£|\$|₹|\brs\b|lakh)",
                r"\b(?:first|second|third|1st|2nd|3rd) (?:place|prize) in (?:our|the) (?:lucky )?draw\b",
            ),
            "hinglish": (
                r"\b(?:lottery|inaam|inam|lucky draw|kbc|prize)\b~{35}\b(?:jeet\w*|jita|lagi|laga|mila|nikla|nikli)\b",
                r"\b(?:aapne|apne|aap)\b~{25}\b(?:jeet\w*|jita)\b~{25}(?:lakh|crore|rs|inaam|prize|\d)",
            ),
            "hindi": (
                r"(?:लॉटरी|इनाम|लकी ड्रॉ|केबीसी|पुरस्कार)~{35}(?:जीत|लगी|लगा|निकल|मिल)|जीत[^\n]{0,30}(?:इनाम|लॉटरी|लाख|करोड)",
            ),
        },
        unless=r"lost the (?:match|game)|won the (?:match|toss|game|series)",
    ),
    Rule(
        id="unexpected_refund",
        group="lure",
        weight=20,
        types=(T.REFUND_SUPPORT,),
        title=Bilingual(
            "Offers a refund or cashback you must act to get", "रिफ़ंड या कैशबैक पाने के लिए कुछ करने को कहा गया है"
        ),
        explanation=Bilingual(
            "Real refunds go back to the way you paid, without any link, form or call. Check the order in the shop's own app.",
            "असली रिफ़ंड बिना किसी लिंक, फ़ॉर्म या कॉल के उसी तरीके से वापस आता है जिससे आपने भुगतान किया था। दुकान के अपने ऐप में ऑर्डर देखें।",
        ),
        patterns={
            "english": (
                r"\b(?:refund|cash ?back|tax return|subsidy)\b~{45}\b(?:click|claim|link|call|verify|scan|fill|visit|submit|apply)\b",
                r"\b(?:click|claim|call|verify|visit|fill)\b~{40}\b(?:refund|cash ?back|subsidy)\b",
                r"\b(?:eligible|entitled|approved)\b~{15}\b(?:for|to)\b~{20}\brefund\b",
            ),
            "hinglish": (
                r"\b(?:refund|cashback|subsidy)\b~{35}\b(?:ke liye|paane|lene|milega)\b~{30}\b(?:click|link|call|scan|form)?",
            ),
            "hindi": (r"(?:रिफंड|कैशबैक|सब्सिडी)~{35}(?:क्लिक|लिंक|कॉल|पाने|के लिए)",),
        },
    ),
    Rule(
        id="easy_loan",
        group="lure",
        weight=24,
        types=(T.LOAN_APP,),
        title=Bilingual("Offers an instant loan with no checks", "बिना जाँच के तुरंत लोन का लालच"),
        explanation=Bilingual(
            'Lenders regulated by RBI must check your details. "Instant, no documents" loans often ask for a fee first, or misuse your contacts and photos later.',
            'RBI के नियमों वाले लोन में आपकी जानकारी जाँचना ज़रूरी है। "तुरंत, बिना कागज़" वाले लोन अक्सर पहले फ़ीस माँगते हैं या बाद में आपके संपर्क और फ़ोटो का गलत इस्तेमाल करते हैं।',
        ),
        patterns={
            "english": (
                r"\bloans?\b~{45}\b(?:no (?:documents?|cibil|credit check|income proof|paperwork|verification)|without (?:any )?(?:documents?|cibil|verification)|instant(?:ly)? (?:approv\w*|disburs\w*)|in \d+ min\w*)",
                r"\b(?:instant|no document|zero document|low cibil)\b~{15}\bloans?\b",
                r"\bloan\b~{25}\b(?:approved|sanctioned)\b~{45}\b(?:click|pay|fee|link|call|download|app)\b",
            ),
            "hinglish": (
                r"\b(?:bina (?:document|cibil|kagaz)\w*|turant|instant)\b~{25}\bloan\b|\bloan\b~{25}\b(?:bina (?:document|cibil|kagaz)|turant|\d+ minute)",
            ),
            "hindi": (
                r"(?:बिना (?:दस्तावेज|कागज|सिबिल)|तुरंत|\d+ मिनट)~{25}(?:लोन|ऋण)|(?:लोन|ऋण)~{25}(?:बिना (?:दस्तावेज|कागज|सिबिल)|तुरंत|\d+ मिनट)",
            ),
        },
        respects_negation=False,
    ),
    Rule(
        id="loan_harassment",
        group="threat",
        weight=34,
        types=(T.LOAN_APP,),
        title=Bilingual("Threatens to shame you over a loan", "लोन के नाम पर बदनाम करने की धमकी"),
        explanation=Bilingual(
            "Threatening to send photos or messages to your contacts is illegal harassment, even if you did take a loan. Save proof and report it.",
            "आपके संपर्कों को फ़ोटो या मैसेज भेजने की धमकी गैरकानूनी उत्पीड़न है, चाहे आपने लोन लिया ही हो। सबूत रखें और शिकायत करें।",
        ),
        patterns={
            "english": (
                r"\b(?:send|share|leak|upload|post|forward|viral)\b~{25}\b(?:photos?|pics?|pictures|videos?|nude\w*|images)\b~{35}\b(?:contacts?|family|friends|relatives|everyone|social media|online)\b",
            ),
            "hinglish": (
                r"\b(?:photo|video|pic)\w*\b~{25}\b(?:viral|sab ko|sabko|contacts? ko|rishtedar\w*)\b",
            ),
            "hindi": (r"(?:फोटो|वीडियो|तस्वीर)~{25}(?:वायरल|सबको|रिश्तेदार|सब को)",),
        },
        unless=r"\b(?:party|wedding|trip|birthday|shaadi|function)\b|शादी",
    ),
    Rule(
        id="parcel_problem",
        group="lure",
        weight=20,
        types=(T.COURIER,),
        title=Bilingual(
            "Says a parcel is stuck and you must act", "पार्सल रुकने की बात कहकर कुछ करने को कहा गया है"
        ),
        explanation=Bilingual(
            "Delivery problems are a common excuse to make you open a link or pay a small fee. Track the parcel with the number in your order, on the courier's own site.",
            "डिलीवरी की समस्या बताकर लिंक खुलवाना या छोटी फ़ीस लेना आम तरीका है। अपने ऑर्डर वाले नंबर से कूरियर की अपनी साइट पर पार्सल देखें।",
        ),
        patterns={
            "english": (
                r"\b(?:parcel|package|courier|shipment|consignment|delivery|order)\b~{45}\b(?:held|on hold|stuck|failed|unable|could ?n[o']?t|cannot be delivered|incomplete address|wrong address|undeliver\w*|suspended|pending|detained|returned|customs)\b[^\n]{0,80}\b(?:click|link|pay|update|confirm|reschedule|fee|visit|http|call|<url>)",
            ),
            "hinglish": (
                r"\b(?:parcel|courier|delivery|package)\b~{35}\b(?:ruk\w*|ruka|atka|atak|fail|galat address|customs)\b[^\n]{0,60}\b(?:link|click|call|pay|fees?|bhej\w*|update)",
            ),
            "hindi": (
                r"(?:पार्सल|कूरियर|डिलीवरी|पैकेज)~{35}(?:रुक|अटक|विफल|गलत पता|कस्टम)[^\n]{0,60}(?:लिंक|क्लिक|कॉल|शुल्क|भुगतान|फीस|अपडेट)",
            ),
        },
        respects_negation=False,
    ),
    Rule(
        id="support_number",
        group="lure",
        weight=20,
        types=(T.REFUND_SUPPORT,),
        title=Bilingual("Poses as customer care", "कस्टमर केयर होने का दिखावा"),
        explanation=Bilingual(
            "False customer care numbers are widely shared. Take the number only from the company's own app or website.",
            "नकली कस्टमर केयर नंबर बहुत फैलाए जाते हैं। नंबर सिर्फ़ कंपनी के अपने ऐप या वेबसाइट से लें।",
        ),
        patterns={
            "english": (
                r"\b(?:customer (?:care|support|service)|support team|technical support|help ?desk|toll free)\b~{45}(?:\+?91[ -]?)?\b[6-9]\d{4}[ -]?\d{5}\b",
                r"\bi am (?:calling |speaking )?from\b~{25}\b(?:customer (?:care|support)|support team|refund department|bank)\b",
            ),
            "hinglish": (
                r"\bcustomer care\b~{15}\b(?:se bol|se baat|number)\b~{25}(?:\d{10}|raha|rahi|call)",
                r"\b(?:bank|company|paytm|phonepe) se bol (?:raha|rahi)\b",
            ),
            "hindi": (r"(?:कस्टमर केयर|ग्राहक सेवा)~{25}(?:से बोल|\d{10})|(?:बैंक|कंपनी) से बोल (?:रहा|रही)",),
        },
    ),
    Rule(
        id="click_link",
        group="contact",
        weight=9,
        supporting=True,
        types=(T.PHISHING_LINK,),
        title=Bilingual("Pushes you to open a link", "लिंक खोलने पर ज़ोर"),
        explanation=Bilingual(
            "Links in messages can lead to copies of real websites. Open the official app or type the address yourself.",
            "मैसेज के लिंक असली वेबसाइट की नकल पर ले जा सकते हैं। आधिकारिक ऐप खोलें या पता खुद टाइप करें।",
        ),
        patterns={
            "english": (
                r"\b(?:click|tap|visit|open|follow|press|log ?in|login)\b~{25}\b(?:here|link|below|url|http|www|now)",
                r"\b(?:via|using|through|at|on) (?:the |this |below )?link\b",
                r"\b(?:update|verify|confirm|pay|track|claim|login|details)\b ?[:\-]? ?(?:https?://|www\.|<url>)",
            ),
            "hinglish": (r"\blink\b~{15}\b(?:par|pe|click|kholo|khole\w*|open)\b",),
            "hindi": (r"(?:लिंक|\blink\b)~{15}(?:क्लिक|खोल|पर|दबा)",),
        },
    ),
)

# ------------------------------------------------------------------ signs found by the URL checks
URL_BRAND_MISMATCH = Rule(
    "url_brand_mismatch",
    "url",
    40,
    Bilingual("Uses a known name on a different website", "जाने-माने नाम का इस्तेमाल, पर वेबसाइट अलग है"),
    Bilingual(
        'The link contains a well-known name, but the website does not belong to that organisation. Look at the last part of the address, just before the first single "/".',
        'लिंक में एक जाना-माना नाम है, लेकिन वेबसाइट उस संस्था की नहीं है। पते में पहले अकेले "/" से ठीक पहले वाला हिस्सा देखें।',
    ),
    (T.PHISHING_LINK, T.BANK_KYC),
)
URL_LOOKALIKE = Rule(
    "url_lookalike",
    "url",
    42,
    Bilingual("The website name imitates a known one", "वेबसाइट का नाम किसी जाने-माने नाम की नकल है"),
    Bilingual(
        "The spelling is very close to a well-known name but not the same, such as a zero in place of the letter O.",
        "वर्तनी एक जाने-माने नाम से बहुत मिलती है, पर वही नहीं है; जैसे अक्षर O की जगह शून्य।",
    ),
    (T.PHISHING_LINK,),
)
URL_IP = Rule(
    "url_ip_address",
    "url",
    32,
    Bilingual("The link uses numbers instead of a website name", "लिंक में वेबसाइट के नाम की जगह अंक हैं"),
    Bilingual(
        "Genuine organisations use a named website. A bare number hides who runs it.",
        "असली संस्थाएँ नाम वाली वेबसाइट इस्तेमाल करती हैं। सिर्फ़ अंक यह छिपाते हैं कि इसे कौन चला रहा है।",
    ),
    (T.PHISHING_LINK,),
)
URL_PUNYCODE = Rule(
    "url_punycode",
    "url",
    28,
    Bilingual(
        "The link uses special letters that can imitate others", "लिंक में ऐसे अक्षर हैं जो दूसरे अक्षरों जैसे दिखते हैं"
    ),
    Bilingual(
        "Letters from other alphabets can look the same as English ones, so the address may not be what it seems.",
        "दूसरी लिपियों के अक्षर अंग्रेज़ी जैसे दिख सकते हैं, इसलिए पता वैसा नहीं हो सकता जैसा दिखता है।",
    ),
    (T.PHISHING_LINK,),
)
URL_AT_TRICK = Rule(
    "url_at_trick",
    "url",
    38,
    Bilingual("The real website is hidden after an @ sign", "असली वेबसाइट @ के बाद छिपी है"),
    Bilingual(
        "Everything before the @ in a link is ignored by the browser. The real destination is the part after it.",
        "लिंक में @ से पहले का हिस्सा ब्राउज़र नहीं मानता। असली जगह उसके बाद वाला हिस्सा है।",
    ),
    (T.PHISHING_LINK,),
)
URL_MANY_SUBDOMAINS = Rule(
    "url_many_subdomains",
    "url",
    14,
    Bilingual("The website address is unusually long", "वेबसाइट का पता असामान्य रूप से लंबा है"),
    Bilingual(
        "Long chains of names can push the real website out of view on a phone.",
        "नामों की लंबी कड़ी फ़ोन पर असली वेबसाइट को नज़र से छिपा सकती है।",
    ),
    (T.PHISHING_LINK,),
)
URL_SHORTENER = Rule(
    "url_shortener",
    "url_minor",
    8,
    Bilingual("Short link: destination hidden", "छोटा लिंक: असली जगह छिपी है"),
    Bilingual(
        "A short link does not show where it goes. This is not proof of a scam, because honest companies use them too.",
        "छोटे लिंक से पता नहीं चलता कि वह कहाँ ले जाएगा। यह ठगी का सबूत नहीं है, क्योंकि असली कंपनियाँ भी इन्हें इस्तेमाल करती हैं।",
    ),
    (T.PHISHING_LINK,),
    supporting=True,
)
URL_APK = Rule(
    "url_apk",
    "app",
    45,
    Bilingual("The link downloads an app file (APK)", "लिंक से ऐप फ़ाइल (APK) डाउनलोड होती है"),
    Bilingual(
        "Apps installed from a link skip the safety checks of the app store and can read your messages and OTPs.",
        "लिंक से इंस्टॉल किए ऐप, ऐप स्टोर की सुरक्षा जाँच से नहीं गुज़रते और आपके मैसेज व OTP पढ़ सकते हैं।",
    ),
    (T.MALICIOUS_APP,),
    floor=RiskLevel.SUSPICIOUS,
)
URL_SENSITIVE_WORDS = Rule(
    "url_sensitive_words",
    "url_minor",
    16,
    Bilingual("An unknown website with login or KYC words", "लॉगिन या KYC शब्दों वाली अनजान वेबसाइट"),
    Bilingual(
        "The address uses words such as login, KYC, verify or reward, but it is not a site we recognise as official.",
        "पते में लॉगिन, KYC, वेरिफ़ाई या रिवॉर्ड जैसे शब्द हैं, लेकिन इसे हम आधिकारिक साइट के रूप में नहीं पहचानते।",
    ),
    (T.PHISHING_LINK,),
)
# ------------------------------------------------------------------ signs found by the UPI checks
UPI_LURE_NOTE = Rule(
    "upi_lure_note",
    "secret",
    38,
    Bilingual("The payment code promises you money", "पेमेंट कोड में आपको पैसे मिलने की बात है"),
    Bilingual(
        "The name or note mentions a refund, prize or verification, but this code can only take money FROM you.",
        "नाम या नोट में रिफ़ंड, इनाम या वेरिफ़िकेशन लिखा है, लेकिन इस कोड से पैसे सिर्फ़ आपके खाते से जा सकते हैं।",
    ),
    (T.UPI_PAYMENT,),
    floor=RiskLevel.SUSPICIOUS,
)
UPI_MALFORMED = Rule(
    "upi_malformed",
    "upi",
    26,
    Bilingual("The payment code is broken or unusual", "पेमेंट कोड अधूरा या असामान्य है"),
    Bilingual(
        "Some payment details are missing, repeated or invalid, so different apps may show different things. Do not pay with it.",
        "भुगतान की कुछ जानकारी गायब, दोहराई हुई या गलत है, इसलिए अलग-अलग ऐप अलग चीज़ दिखा सकते हैं। इससे भुगतान न करें।",
    ),
    (T.UPI_PAYMENT,),
)
HIDDEN_CHARACTERS = Rule(
    "hidden_characters",
    "disguise",
    18,
    Bilingual("Contains hidden characters", "इसमें छिपे हुए अक्षर हैं"),
    Bilingual(
        "Invisible characters are placed inside the text. This is sometimes done to get past spam filters.",
        "टेक्स्ट के बीच अदृश्य अक्षर डाले गए हैं। ऐसा कभी-कभी स्पैम फ़िल्टर से बचने के लिए किया जाता है।",
    ),
    (T.OTHER,),
)
# ------------------------------------------------------------------ combinations
COMBO_AUTHORITY = Rule(
    "combo_authority_pressure",
    "combo",
    25,
    Bilingual("Authority, fear and money used together", "अधिकार, डर और पैसे का एक साथ इस्तेमाल"),
    Bilingual(
        'An official name, a threat and a demand for money or secrecy in one message is the pattern of "digital arrest" fraud.',
        'एक ही संदेश में सरकारी नाम, धमकी और पैसे या चुप्पी की माँग, "डिजिटल अरेस्ट" ठगी का तरीका है।',
    ),
    (T.AUTHORITY_THREAT,),
)
COMBO_JOB_FEE = Rule(
    "combo_job_fee",
    "combo",
    25,
    Bilingual("A job offer that costs money", "नौकरी के बदले पैसे की माँग"),
    Bilingual(
        "Genuine employers pay you. They do not charge you to join, train or receive a laptop.",
        "असली कंपनी आपको पैसे देती है। वह नौकरी, ट्रेनिंग या लैपटॉप के लिए आपसे पैसे नहीं लेती।",
    ),
    (T.JOB_INTERNSHIP,),
)
COMBO_LURE_FEE = Rule(
    "combo_lure_fee",
    "combo",
    18,
    Bilingual("Promises money, but you pay first", "पैसे का वादा, पर पहले आपको देना है"),
    Bilingual(
        "Being asked to pay in order to receive a prize, loan, refund or parcel is a classic advance-fee pattern.",
        "इनाम, लोन, रिफ़ंड या पार्सल पाने के लिए पहले पैसे देना ठगी का पुराना तरीका है।",
    ),
    (),
)
COMBO_BANK_LINK = Rule(
    "combo_account_link",
    "combo",
    16,
    Bilingual("A warning that comes with its own link or number", "चेतावनी के साथ अपना ही लिंक या नंबर"),
    Bilingual(
        "It worries you about an account or service, then offers its own link or number to fix it. Use the official app, or the number on your card or bill.",
        "यह खाते या सेवा को लेकर डराता है और फिर उसे ठीक करने के लिए अपना ही लिंक या नंबर देता है। इसके बजाय आधिकारिक ऐप, या कार्ड या बिल पर लिखा नंबर इस्तेमाल करें।",
    ),
    (T.BANK_KYC,),
)

ALL_RULES: tuple[Rule, ...] = (
    *TEXT_RULES, URL_BRAND_MISMATCH, URL_LOOKALIKE, URL_IP, URL_PUNYCODE, URL_AT_TRICK, URL_MANY_SUBDOMAINS,
    URL_SHORTENER, URL_APK, URL_SENSITIVE_WORDS, UPI_LURE_NOTE, UPI_MALFORMED, HIDDEN_CHARACTERS,
    COMBO_AUTHORITY, COMBO_JOB_FEE, COMBO_LURE_FEE, COMBO_BANK_LINK,
)  # fmt: skip
