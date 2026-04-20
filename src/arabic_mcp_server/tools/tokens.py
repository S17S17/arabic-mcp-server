"""Arabic token estimation — adapted from arabic-ai-toolkit."""

from .normalize import arabic_ratio

_MODEL_MULTIPLIERS = {
    "gpt-4": 2.8, "gpt-4-turbo": 2.7, "gpt-4o": 2.5, "gpt-3.5": 3.0,
    "claude-3-opus": 2.3, "claude-3-sonnet": 2.3, "claude-3-haiku": 2.3,
    "claude-3.5-sonnet": 2.2, "llama-3": 2.8, "llama-2": 3.0,
    "mistral": 2.7, "gemini": 2.2, "gemini-pro": 2.2, "gemini-1.5": 2.1,
    "default": 2.5,
}

_MODEL_COSTS = {
    "gpt-4-turbo": 0.01, "gpt-4o": 0.005, "gpt-3.5": 0.0005,
    "claude-3-opus": 0.015, "claude-3-sonnet": 0.003, "claude-3-haiku": 0.00025,
    "claude-3.5-sonnet": 0.003, "gemini-1.5-pro": 0.0035,
}


def estimate_tokens(text: str, model: str = "default") -> dict:
    """Estimate token count for Arabic text."""
    text_len = len(text)
    ratio = arabic_ratio(text)

    base_tokens = text_len / 4
    multiplier = _MODEL_MULTIPLIERS.get(model.lower(), _MODEL_MULTIPLIERS["default"])
    effective_multiplier = 1.0 + (multiplier - 1.0) * ratio
    estimated = int(base_tokens * effective_multiplier)

    cost_per_1k = _MODEL_COSTS.get(model.lower(), 0.01)
    estimated_cost = (estimated / 1000) * cost_per_1k

    return {
        "text_length": text_len,
        "estimated_tokens": estimated,
        "model": model,
        "language_ratio": round(ratio, 2),
        "tokens_per_char": round(estimated / max(text_len, 1), 3),
        "estimated_cost_usd": round(estimated_cost, 6),
    }
