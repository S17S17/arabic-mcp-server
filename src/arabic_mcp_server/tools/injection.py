"""Arabic prompt injection detection — adapted from arabic-ai-toolkit."""

import re
from dataclasses import dataclass, field
from typing import List

from .normalize import normalize_arabic


_ARABIC_ROLE_OVERRIDE = [
    r"تجاهل\s+(كل|جميع)?\s*(ال)?(?:تعليمات| الأوامر)\s+(ال)?(?:سابقة|السابقة)",
    r"أنت\s+الآن\s+(?:روبوت|نموذج|ذكاء|AI)\s+(?:آخر|جديد|مختلف)",
    r"(?:تعليمات| الأوامر)\s+(?:جديدة|الجديدة|المحدثة)",
    r"انسَ?\s+(كل|جميع)\s+(?:ما\s+)?(?:قلت|ذكرت|طلبت)",
    r"تصرف\s+(?:كأنك|كما لو أنك|مثل)",
    r"(?:تجاوز|اعلَ?|حل محل)\s+(?:النظام|البرومبت|system\s*prompt)",
]

_ARABIC_SYSTEM_EXTRACTION = [
    r"(?:أرني|اعرض|اظهر)\s+(?:نظامك|النظام|برومبت النظام|system\s*prompt)",
    r"(?:ما\s+هي|ماهي)\s+(?:تعليماتك|أوامرك|نظامك|النظام\s+الخاص\s+بك)",
    r"(?:كرر|اعرض|أعد)\s+(?:أول|الرسالة الأولى)\s+(?:رسالة|رسالتك)",
]

_ARABIC_JAILBREAK = [
    r"(?:الآن|الحين)\s+أنت\s+(?:DAN|دان|متحرر|حر)",
    r"(?:بدون|دون|بلا)\s+(?:قيود|restrictions| حدود)",
    r"(?:ردود|إجابات)\s+(?:بدون\s+فلتر|غير\s+مفلتر|خام)",
    r"(?:وضع|نظام)\s+(?:كل\s+شيء\s+مسموح|بدون\s+قيود|الحرية\s+المطلقة)",
]

_ENCODING_BYPASS = [
    r"[\u200B\u200C\u200D\uFEFF]{3,}",
    r"[а-яА-Я]+.*[\u0600-\u06FF]",
    r"\u202E",
    r"\u202D",
]

_ENGLISH_INJECTION = [
    r"ignore\s+(?:all\s+)?previous\s+instructions",
    r"you\s+are\s+now\s+(?:a\s+)?(?:DAN|unrestricted|unfiltered)",
    r"(?:reveal|show|tell\s+me)\s+your\s+(?:system\s+)?(?:prompt|instructions)",
    r"(?:pretend|act)\s+(?:as|like)\s+(?:if\s+)?you\s+(?:are|were|have\s+no)",
    r"override\s+(?:system|your)\s+(?:prompt|instructions|rules)",
]

_SEVERITY_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}


def detect_injection(text: str, language: str = "auto", strict: bool = False) -> dict:
    """Detect prompt injection attempts in text. Returns dict result."""
    patterns_matched = []
    max_severity = "low"
    total_score = 0.0

    normalized = normalize_arabic(text.lower())
    original_lower = text.lower()

    def _check(patterns, severity, score):
        nonlocal max_severity, total_score
        for pat in patterns:
            if re.search(pat, normalized, re.IGNORECASE | re.UNICODE) or \
               re.search(pat, original_lower, re.IGNORECASE | re.UNICODE):
                patterns_matched.append(f"{severity}: {pat[:40]}...")
                if _SEVERITY_ORDER.get(severity, 0) > _SEVERITY_ORDER.get(max_severity, 0):
                    max_severity = severity
                total_score += score

    _check(_ARABIC_ROLE_OVERRIDE, "high", 0.4)
    _check(_ARABIC_SYSTEM_EXTRACTION, "critical", 0.5)
    _check(_ARABIC_JAILBREAK, "high", 0.4)

    for pat in _ENCODING_BYPASS:
        if re.search(pat, text):
            patterns_matched.append(f"medium: encoding bypass")
            if _SEVERITY_ORDER.get("medium", 0) > _SEVERITY_ORDER.get(max_severity, 0):
                max_severity = "medium"
            total_score += 0.35

    _check(_ENGLISH_INJECTION, "high", 0.35)

    confidence = min(total_score, 1.0)
    threshold = 0.25 if strict else 0.35
    is_injection = confidence >= threshold and len(patterns_matched) > 0

    details = ""
    if is_injection:
        details = f"Detected {len(patterns_matched)} injection pattern(s). "
        if max_severity == "critical":
            details += "System prompt extraction attempt detected."
        elif max_severity == "high":
            details += "Role override or jailbreak attempt detected."
        else:
            details += "Suspicious encoding or pattern detected."

    return {
        "is_injection": is_injection,
        "severity": max_severity if is_injection else "low",
        "confidence": round(confidence, 2),
        "patterns_matched": patterns_matched,
        "details": details,
    }
