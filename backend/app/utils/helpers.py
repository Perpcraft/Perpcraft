import math
from datetime import datetime, timezone
from typing import Any, Optional


def utcnow() -> datetime:
    return datetime.now(tz=timezone.utc)


def utcnow_iso() -> str:
    return utcnow().isoformat()


def pct_change(old: float, new: float) -> float:
    if old == 0:
        return 0.0
    return (new - old) / abs(old) * 100.0


def format_usd(value: float, decimals: int = 2) -> str:
    prefix = "-$" if value < 0 else "$"
    return f"{prefix}{abs(value):,.{decimals}f}"


def format_pct(value: float, decimals: int = 2) -> str:
    sign = "+" if value >= 0 else ""
    return f"{sign}{value:.{decimals}f}%"


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def annualized_funding(rate_8h: float) -> float:
    """Convert 8-hour funding rate to annualized percentage."""
    periods_per_year = 3 * 365
    return ((1 + rate_8h) ** periods_per_year - 1) * 100


def safe_div(numerator: float, denominator: float, default: float = 0.0) -> float:
    if denominator == 0:
        return default
    return numerator / denominator


def trim_context(text: str, max_tokens: int = 4000, chars_per_token: float = 4.0) -> str:
    max_chars = int(max_tokens * chars_per_token)
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n...[truncated]"


def flatten_dict(d: dict, parent_key: str = "", sep: str = ".") -> dict:
    items: list = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)
