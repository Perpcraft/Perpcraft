from dataclasses import dataclass
from typing import Optional

from app.services.solana_client import SolanaClient, PerpMarketData
from app.utils.logger import get_logger
from app.utils.helpers import pct_change, annualized_funding, clamp

logger = get_logger(__name__)


@dataclass
class MarketRegime:
    trend: str          # "bullish" | "bearish" | "ranging"
    volatility: str     # "low" | "medium" | "high" | "extreme"
    momentum: float     # -1.0 to 1.0
    funding_bias: str   # "longs_paying" | "shorts_paying" | "neutral"
    oi_trend: str       # "expanding" | "contracting" | "neutral"
    conviction: float   # 0.0 to 1.0


@dataclass
class MarketContext:
    symbol: str
    market: PerpMarketData
    regime: MarketRegime
    summary: str


class MarketAnalyzer:
    def __init__(self, solana_client: Optional[SolanaClient] = None):
        self._client = solana_client or SolanaClient()

    def analyze(self, symbol: str) -> MarketContext:
        market = self._client.get_market_data(symbol)
        if not market:
            raise ValueError(f"No market data for {symbol}")

        regime = self._detect_regime(market)
        summary = self._build_summary(market, regime)

        return MarketContext(
            symbol=symbol,
            market=market,
            regime=regime,
            summary=summary,
        )

    def analyze_all(self) -> dict[str, MarketContext]:
        result = {}
        markets = self._client.get_all_markets()
        for symbol, market in markets.items():
            try:
                regime = self._detect_regime(market)
                summary = self._build_summary(market, regime)
                result[symbol] = MarketContext(
                    symbol=symbol, market=market, regime=regime, summary=summary
                )
            except Exception as e:
                logger.warning(f"Failed to analyze {symbol}: {e}")
        return result

    def _detect_regime(self, market: PerpMarketData) -> MarketRegime:
        # Trend via price change
        chg = market.price_change_24h_pct
        if chg > 3.0:
            trend = "bullish"
        elif chg < -3.0:
            trend = "bearish"
        else:
            trend = "ranging"

        # Volatility heuristic (abs % move)
        abs_chg = abs(chg)
        if abs_chg < 1.5:
            vol = "low"
        elif abs_chg < 4.0:
            vol = "medium"
        elif abs_chg < 8.0:
            vol = "high"
        else:
            vol = "extreme"

        # Momentum: combine price change and OI imbalance
        momentum = clamp(chg / 10.0 + market.oi_imbalance * 0.3, -1.0, 1.0)

        # Funding bias
        fr = market.funding_rate_8h
        if fr > 0.0003:
            funding_bias = "longs_paying"
        elif fr < -0.0003:
            funding_bias = "shorts_paying"
        else:
            funding_bias = "neutral"

        # OI trend (placeholder — needs historical data for real delta)
        oi_total = market.open_interest_long + market.open_interest_short
        oi_trend = "expanding" if oi_total > 0 else "neutral"

        conviction = min(abs(momentum) + abs(fr) * 1000, 1.0)

        return MarketRegime(
            trend=trend,
            volatility=vol,
            momentum=momentum,
            funding_bias=funding_bias,
            oi_trend=oi_trend,
            conviction=conviction,
        )

    def _build_summary(self, market: PerpMarketData, regime: MarketRegime) -> str:
        ann_funding = annualized_funding(market.funding_rate_8h)
        return (
            f"{market.symbol} @ ${market.price:,.2f} | "
            f"24h: {market.price_change_24h_pct:+.2f}% | "
            f"Regime: {regime.trend.upper()} / {regime.volatility} vol | "
            f"Funding: {market.funding_rate_8h * 100:.4f}% (8h) / {ann_funding:.1f}% ann | "
            f"OI Imbalance: {market.oi_imbalance * 100:+.1f}% | "
            f"Basis: {market.basis:+.4f}%"
        )
