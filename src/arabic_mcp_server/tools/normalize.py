"""Arabic text normalization — adapted from arabic-ai-toolkit."""

import re
import unicodedata

_DIACRITICS = re.compile(
    "["
    "\u0610-\u061A"
    "\u064B-\u065F"
    "\u0670"
    "\u06D6-\u06DC"
    "\u06DF-\u06E4"
    "\u06E7-\u06E8"
    "\u06EA-\u06ED"
    "]"
)
_ALEF_HAMZA_ABOVE = "\u0623"
_ALEF_HAMZA_BELOW = "\u0625"
_ALEF_MADDA = "\u0622"
_ALEF_BARE = "\u0627"
_TAA_MARBUTA = "\u0629"
_HAA = "\u0647"
_TATWEEL = "\u0640"
_ARABIC_LETTERS = r"[\u0621-\u063A\u0641-\u064A]"


def normalize_arabic(
    text: str,
    remove_diacritics: bool = True,
    normalize_alef: bool = True,
    normalize_taa: bool = False,
    remove_tatweel: bool = True,
) -> str:
    """Full Arabic text normalization pipeline."""
    text = unicodedata.normalize("NFC", text)

    if remove_diacritics:
        text = _DIACRITICS.sub("", text)
    if normalize_alef:
        text = text.replace(_ALEF_HAMZA_ABOVE, _ALEF_BARE)
        text = text.replace(_ALEF_HAMZA_BELOW, _ALEF_BARE)
        text = text.replace(_ALEF_MADDA, _ALEF_BARE)
    if normalize_taa:
        text = text.replace(_TAA_MARBUTA, _HAA)
    if remove_tatweel:
        text = text.replace(_TATWEEL, "")

    return text


def arabic_ratio(text: str) -> float:
    """Calculate ratio of Arabic characters in text."""
    if not text:
        return 0.0
    arabic_count = len(re.findall(_ARABIC_LETTERS, text))
    letter_count = len(re.findall(r"\w", text))
    if letter_count == 0:
        return 0.0
    return arabic_count / letter_count
