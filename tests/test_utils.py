import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.utils.helpers import (
    pct_change,
    format_usd,
    format_pct,
    clamp,
    annualized_funding,
    safe_div,
    trim_context,
)
from app.utils.cache import TTLCache
from app.utils.rate_limiter import RateLimiter, SlidingWindowLimiter


def test_pct_change_basic():
    assert abs(pct_change(100, 110) - 10.0) < 0.001


def test_pct_change_zero_old():
    assert pct_change(0, 100) == 0.0


def test_format_usd():
    assert format_usd(1234.56) == "$1,234.56"
    assert format_usd(-500) == "-$500.00"


def test_format_pct():
    assert format_pct(5.5) == "+5.50%"
    assert format_pct(-3.0) == "-3.00%"


def test_clamp():
    assert clamp(5.0, 0.0, 1.0) == 1.0
    assert clamp(-1.0, 0.0, 1.0) == 0.0
    assert clamp(0.5, 0.0, 1.0) == 0.5


def test_annualized_funding():
    # 0.01% per 8h → ~54.75% annualized approx
    result = annualized_funding(0.0001)
    assert result > 0


def test_safe_div():
    assert safe_div(10, 2) == 5.0
    assert safe_div(10, 0) == 0.0
    assert safe_div(10, 0, default=-1.0) == -1.0


def test_trim_context_short():
    text = "hello world"
    assert trim_context(text, max_tokens=100) == text


def test_trim_context_truncates():
    text = "x" * 10000
    result = trim_context(text, max_tokens=100)
    assert len(result) < len(text)
    assert "[truncated]" in result


def test_ttl_cache_set_get():
    cache = TTLCache(ttl=60)
    cache.set("key1", "value1")
    assert cache.get("key1") == "value1"


def test_ttl_cache_miss():
    cache = TTLCache(ttl=60)
    assert cache.get("nonexistent") is None


def test_ttl_cache_expire():
    import time
    cache = TTLCache(ttl=1)
    cache.set("k", "v", ttl=0.01)
    time.sleep(0.05)
    assert cache.get("k") is None


def test_ttl_cache_delete():
    cache = TTLCache(ttl=60)
    cache.set("k", "v")
    cache.delete("k")
    assert cache.get("k") is None


def test_rate_limiter_acquire():
    limiter = RateLimiter(calls_per_second=100.0, burst=5)
    assert limiter.acquire(timeout=1.0) is True


def test_sliding_window_limiter():
    limiter = SlidingWindowLimiter(max_calls=3, window_seconds=60.0)
    assert limiter.acquire() is True
    assert limiter.acquire() is True
    assert limiter.acquire() is True
    assert limiter.acquire() is False
