import time
from dataclasses import dataclass, field
from typing import Optional

import httpx

from app.config import Config
from app.utils.logger import get_logger
from app.utils.retry import retry
from app.utils.cache import price_cache, market_cache
from app.utils.rate_limiter import rpc_limiter, coingecko_limiter

logger = get_logger(__name__)

DRIFT_MARKET_IDS = {
    "SOL-PERP": 0,
    "BTC-PERP": 1,
    "ETH-PERP": 2,
    "APT-PERP": 3,
    "BNB-PERP": 4,
    "ARB-PERP": 5,
    "DOGE-PERP": 6,
    "MATIC-PERP": 7,
    "SUI-PERP": 8,
    "JTO-PERP": 9,
    "WIF-PERP": 18,
    "BONK-PERP": 16,
    "JUP-PERP": 26,
}

COINGECKO_IDS = {
    "SOL": "solana",
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "JTO": "jito-governance-token",
    "WIF": "dogwifcoin",
    "BONK": "bonk",
    "JUP": "jupiter-exchange-solana",
}


@dataclass
class PerpMarketData:
    symbol: str
    price: float
    mark_price: float
    index_price: float
    funding_rate_8h: float
    open_interest_long: float
    open_interest_short: float
    volume_24h: float
    price_change_24h_pct: float
    liquidations_1h: float = 0.0
    timestamp: float = field(default_factory=time.time)

    @property
    def oi_imbalance(self) -> float:
        total = self.open_interest_long + self.open_interest_short
        if total == 0:
            return 0.0
        return (self.open_interest_long - self.open_interest_short) / total

    @property
    def basis(self) -> float:
        if self.index_price == 0:
            return 0.0
        return (self.mark_price - self.index_price) / self.index_price * 100


class SolanaClient:
    def __init__(self, config: type = Config):
        self._rpc_url = config.HELIUS_RPC_URL or config.SOLANA_RPC_URL
        self._cg_base = config.COINGECKO_BASE_URL
        self._cg_key = config.COINGECKO_API_KEY
        self._http = httpx.Client(timeout=15.0)

    def close(self) -> None:
        self._http.close()

    @retry(max_attempts=3, delay=1.0, backoff=2.0)
    def get_price(self, symbol: str) -> Optional[float]:
        base = symbol.replace("-PERP", "")
        cache_key = f"price:{base}"
        cached = price_cache.get(cache_key)
        if cached is not None:
            return cached

        coingecko_id = COINGECKO_IDS.get(base)
        if not coingecko_id:
            return None

        coingecko_limiter.wait_and_acquire()
        headers = {}
        if self._cg_key:
            headers["x-cg-demo-api-key"] = self._cg_key

        resp = self._http.get(
            f"{self._cg_base}/simple/price",
            params={"ids": coingecko_id, "vs_currencies": "usd"},
            headers=headers,
        )
        resp.raise_for_status()
        price = resp.json().get(coingecko_id, {}).get("usd")
        if price is not None:
            price_cache.set(cache_key, float(price))
        return float(price) if price is not None else None

    @retry(max_attempts=3, delay=1.0, backoff=2.0)
    def get_market_data(self, symbol: str) -> Optional[PerpMarketData]:
        cache_key = f"market:{symbol}"
        cached = market_cache.get(cache_key)
        if cached is not None:
            return cached

        price = self.get_price(symbol) or 0.0

        # Stubbed Drift Protocol on-chain data — replace with actual SDK calls
        data = PerpMarketData(
            symbol=symbol,
            price=price,
            mark_price=price * 1.0003,
            index_price=price,
            funding_rate_8h=0.0001,
            open_interest_long=price * 100_000,
            open_interest_short=price * 95_000,
            volume_24h=price * 500_000,
            price_change_24h_pct=0.0,
        )
        market_cache.set(cache_key, data)
        return data

    def get_all_markets(self) -> dict[str, PerpMarketData]:
        result = {}
        for symbol in Config.SUPPORTED_MARKETS:
            try:
                md = self.get_market_data(symbol)
                if md:
                    result[symbol] = md
            except Exception as e:
                logger.warning(f"Failed to fetch {symbol}: {e}")
        return result

    @retry(max_attempts=2, delay=0.5)
    def get_rpc_slot(self) -> Optional[int]:
        rpc_limiter.acquire()
        resp = self._http.post(
            self._rpc_url,
            json={"jsonrpc": "2.0", "id": 1, "method": "getSlot"},
        )
        resp.raise_for_status()
        return resp.json().get("result")
