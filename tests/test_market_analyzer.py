import sys
import os
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.services.solana_client import PerpMarketData
from app.services.market_analyzer import MarketAnalyzer, MarketRegime


def make_market(symbol="SOL-PERP", price=150.0, chg=2.0, funding=0.0002, oi_long=1e6, oi_short=9e5):
    return PerpMarketData(
        symbol=symbol,
        price=price,
        mark_price=price * 1.0002,
        index_price=price,
        funding_rate_8h=funding,
        open_interest_long=oi_long,
        open_interest_short=oi_short,
        volume_24h=price * 10000,
        price_change_24h_pct=chg,
    )


def test_analyze_returns_context():
    mock_client = MagicMock()
    mock_client.get_market_data.return_value = make_market()
    analyzer = MarketAnalyzer(mock_client)
    ctx = analyzer.analyze("SOL-PERP")
    assert ctx.symbol == "SOL-PERP"
    assert ctx.market.price == 150.0
    assert ctx.regime is not None
    assert len(ctx.summary) > 0


def test_regime_bullish():
    mock_client = MagicMock()
    mock_client.get_market_data.return_value = make_market(chg=8.0)
    analyzer = MarketAnalyzer(mock_client)
    ctx = analyzer.analyze("SOL-PERP")
    assert ctx.regime.trend == "bullish"


def test_regime_bearish():
    mock_client = MagicMock()
    mock_client.get_market_data.return_value = make_market(chg=-6.0)
    analyzer = MarketAnalyzer(mock_client)
    ctx = analyzer.analyze("SOL-PERP")
    assert ctx.regime.trend == "bearish"


def test_regime_ranging():
    mock_client = MagicMock()
    mock_client.get_market_data.return_value = make_market(chg=0.5)
    analyzer = MarketAnalyzer(mock_client)
    ctx = analyzer.analyze("SOL-PERP")
    assert ctx.regime.trend == "ranging"


def test_funding_bias_longs_paying():
    mock_client = MagicMock()
    mock_client.get_market_data.return_value = make_market(funding=0.001)
    analyzer = MarketAnalyzer(mock_client)
    ctx = analyzer.analyze("SOL-PERP")
    assert ctx.regime.funding_bias == "longs_paying"


def test_oi_imbalance():
    market = make_market(oi_long=1e6, oi_short=9e5)
    assert market.oi_imbalance > 0


def test_basis():
    market = make_market(price=100.0)
    assert abs(market.basis) < 1.0
