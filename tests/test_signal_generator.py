import sys
import os
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.services.solana_client import PerpMarketData
from app.services.market_analyzer import MarketContext, MarketRegime
from app.services.llm_reasoner import LLMResponse
from app.services.signal_generator import SignalGenerator, PerpSignal


def make_context():
    market = PerpMarketData(
        symbol="SOL-PERP",
        price=150.0,
        mark_price=150.03,
        index_price=150.0,
        funding_rate_8h=0.0002,
        open_interest_long=1e6,
        open_interest_short=9e5,
        volume_24h=1.5e6,
        price_change_24h_pct=3.5,
    )
    regime = MarketRegime(
        trend="bullish",
        volatility="medium",
        momentum=0.4,
        funding_bias="longs_paying",
        oi_trend="expanding",
        conviction=0.65,
    )
    return MarketContext(symbol="SOL-PERP", market=market, regime=regime, summary="SOL-PERP @ $150 ...")


def make_llm_response(direction="LONG", confidence=0.75):
    return LLMResponse(
        direction=direction,
        confidence=confidence,
        timeframe="4h",
        thesis="Bullish momentum with expanding OI and longs paying funding.",
        risks=["Funding could reverse", "Macro risk"],
        raw="raw",
    )


def test_generate_returns_signal():
    mock_analyzer = MagicMock()
    mock_analyzer.analyze.return_value = make_context()
    mock_reasoner = MagicMock()
    mock_reasoner.reason.return_value = make_llm_response()
    mock_simulator = MagicMock()
    mock_simulator.simulate.return_value = MagicMock(
        consensus_direction="LONG",
        consensus_confidence=0.7,
        debate_summary="agents agree",
    )

    gen = SignalGenerator(
        analyzer=mock_analyzer,
        simulator=mock_simulator,
        reasoner=mock_reasoner,
    )
    signal = gen.generate("SOL-PERP")

    assert isinstance(signal, PerpSignal)
    assert signal.direction == "LONG"
    assert signal.confidence == 0.75
    assert signal.symbol == "SOL-PERP"


def test_signal_to_dict():
    mock_analyzer = MagicMock()
    mock_analyzer.analyze.return_value = make_context()
    mock_reasoner = MagicMock()
    mock_reasoner.reason.return_value = make_llm_response()
    mock_simulator = MagicMock()
    mock_simulator.simulate.return_value = MagicMock(
        consensus_direction="LONG",
        consensus_confidence=0.7,
        debate_summary="debate",
    )

    gen = SignalGenerator(
        analyzer=mock_analyzer,
        simulator=mock_simulator,
        reasoner=mock_reasoner,
    )
    signal = gen.generate("SOL-PERP")
    d = signal.to_dict()

    assert "id" in d
    assert "direction" in d
    assert "confidence" in d
    assert "thesis" in d
    assert "created_at" in d


def test_skip_agents_mode():
    mock_analyzer = MagicMock()
    mock_analyzer.analyze.return_value = make_context()
    mock_reasoner = MagicMock()
    mock_reasoner.reason.return_value = make_llm_response()
    mock_simulator = MagicMock()

    gen = SignalGenerator(
        analyzer=mock_analyzer,
        simulator=mock_simulator,
        reasoner=mock_reasoner,
    )
    gen.generate("SOL-PERP", skip_agents=True)
    mock_simulator.simulate.assert_not_called()
