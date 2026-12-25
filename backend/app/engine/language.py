"""Step 2: a small, explainable language guess. It is used for statistics and reports only."""

import re

from app.engine.types import Language

# Common Hindi words written in English letters. Words that are also English
# ("to", "me", "is", "par", "hi") are left out so English text is not mislabelled.
_HINGLISH_WORDS = frozenset(
    """aap aapka aapke aapki aapko hai hain nahi nahin karo karein kare karna kariye kijiye bhejo bheje
    bhejiye batao bataye bataiye mera meri mere mujhe tum tumhara turant abhi aaj raat kal paisa paise
    rupaye khata bijli jayega jaega jayegi hoga hogi gaya gayi raha rahi rahe wala wale kya kyun kaise
    ghar beta mummy papa bhai didi yeh woh iska uska liye liya diya dijiye dega milega milenge jeeta
    jeet inaam naukri kaam mein aur lekin agar warna varna number pe se ko ka ki ke band chalu jaldi
    kripya sampark apna apne apni sirf bina karke hua hui tak wapas galti daalo daalein lagega chahiye
    kamaye kamao ghante khana theek accha haan yaar""".split()
)
_SHARED_WITH_ENGLISH = frozenset({"number", "band", "mummy", "papa", "pe", "se", "ko", "ka", "ki", "ke"})


def detect_language(text: str) -> Language:
    """Expects lower-case text with its original letters, so other alphabets stay visible."""
    devanagari = sum(1 for c in text if "\u0900" <= c <= "\u097f")
    latin = sum(1 for c in text if "a" <= c <= "z")
    if devanagari + latin < 3:
        return Language.UNKNOWN
    if devanagari >= 0.3 * (devanagari + latin):
        return Language.HINDI

    words = re.findall(r"[a-z]+", text)
    hits = [w for w in words if w in _HINGLISH_WORDS]
    clear_hits = [w for w in hits if w not in _SHARED_WITH_ENGLISH]
    if devanagari or (clear_hits and len(hits) >= max(2, 0.15 * len(words))):
        return Language.HINGLISH
    other_letters = sum(1 for c in text if c.isalpha()) - devanagari - latin
    return Language.UNKNOWN if other_letters > latin else Language.ENGLISH
