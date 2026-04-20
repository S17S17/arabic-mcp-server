"""Arabic text cleaning utilities — adapted from arabic-ai-toolkit."""

import re

_ARABIC_CHARS = re.compile(
    r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]+"
)
_WHITESPACE = re.compile(r"\s+")


def clean_arabic_text(text: str) -> str:
    """Clean Arabic text — remove tatweel, normalize whitespace."""
    text = text.replace("\u0640", "")
    text = _WHITESPACE.sub(" ", text)
    return text.strip()


def extract_arabic(text: str) -> str:
    """Extract Arabic text from mixed-language content."""
    matches = _ARABIC_CHARS.findall(text)
    return " ".join(matches) if matches else ""


def truncate_arabic(text: str, max_chars: int = 500) -> str:
    """Truncate Arabic text at word boundary."""
    if len(text) <= max_chars:
        return text
    truncated = text[:max_chars]
    last_space = truncated.rfind(" ")
    if last_space > max_chars * 0.5:
        truncated = truncated[:last_space]
    return truncated + "..."


def split_sentences(text: str) -> list:
    """Split Arabic text into sentences."""
    sentences = re.split(r"[.!?؟]\s*", text)
    return [s.strip() for s in sentences if s.strip()]
