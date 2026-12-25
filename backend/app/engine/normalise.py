"""Step 1: turn messy text into a simple form the rules can match.

Scammers hide words with invisible characters ("O​TP") or letters from other alphabets
("ЅВІ" typed in Cyrillic). We undo that, but remember where every character came from so
the website can highlight the user's own text and not our cleaned copy.
"""

import unicodedata

from app.engine.types import NormalisedText

# Letters that look like Latin ones. Small on purpose: only common look-alikes.
_LOOKALIKES = str.maketrans(
    "авекмнорстухіѕјԁԛѡɡαβεικνορτυχоՏ",
    "abekmhopctyxisjdqwgabeikvoptuxos",
)
_NUKTA = "\u093c"
_CHANDRABINDU = "\u0901"
_ANUSVARA = "\u0902"
_LINE_BREAKS = "\n\r\u2028\u2029"


def fold(text: str) -> str:
    """Lower-case and simplify a short piece of text (also applied to the rule patterns)."""
    folded = unicodedata.normalize("NFKC", text).lower().translate(_LOOKALIKES)
    # Hindi is often typed without the nukta dot, and with ं in place of ँ.
    folded = unicodedata.normalize("NFKC", folded).replace(_NUKTA, "")
    return folded.replace(_CHANDRABINDU, _ANUSVARA)


def _fold_char(char: str) -> str:
    folded = fold(char)
    # Hindi digits ०-९ become 0-9 so that amounts and phone numbers match.
    return "".join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() else c for c in folded)


def normalise(original: str) -> NormalisedText:
    out: list[str] = []
    offsets: list[int] = []
    hidden = 0

    for index, char in enumerate(original):
        category = unicodedata.category(char)
        if char in _LINE_BREAKS:
            piece = "\n"
        elif char.isspace():
            piece = " "
        elif category in ("Cf", "Cc", "Cs", "Co", "Cn"):
            # Zero-width joiners are normal in Hindi and emoji, and control characters (Cc) come
            # from badly converted old text, so only count the others.
            after_latin = index > 0 and original[index - 1].isascii() and original[index - 1].isalpha()
            if category != "Cc" and (char not in "\u200c\u200d\ufeff" or after_latin):
                hidden += 1
            continue
        else:
            piece = _fold_char(char)

        if piece in (" ", "\n") and out and out[-1] in (" ", "\n"):
            if piece == "\n":  # a line break is stronger than a space
                out[-1] = "\n"
            continue
        for part in piece:
            out.append(part)
            offsets.append(index)

    return NormalisedText(original, "".join(out), tuple(offsets), hidden)
