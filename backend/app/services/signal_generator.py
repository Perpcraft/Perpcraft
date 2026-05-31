import uuid
from dataclasses import dataclass, field
from typing import Optional

from app.config import Config
from app.services.market_analyzer import MarketAnalyzer, MarketContext
from app.services.perp_agent import AgentSimulator, AgentDebate
from app.services.llm_reasoner import LLMReasoner, LLMResponse
from app.utils.logger import get_logger
from app.utils.helpers import utcnow_iso

logger = get_logger(__name__)


@dataclass
class PerpSignal:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    symbol: str = ""
    direction: str = "NEUTRAL"
    confidence: float = 0.0
    timeframe: str = "4h"
    thesis: str = ""
    risks: list[str] = field(default_factory=list)
    agent_consensus: str = "NEUTRAL"
    agent_confidence: float = 0.0
    regime: str = ""
    funding_rate_8h: float = 0.0
    oi_imbalance: float = 0.0
    price: float = 0.0
    created_at: str = field(default_factory=utcnow_iso)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "symbol": self.symbol,
            "direction": self.direction,
            "confidence": self.confidence,
            "timeframe": self.timeframe,
            "thesis": self.thesis,
            "risks": self.risks,
            "agent_consensus": self.agent_consensus,
            "agent_confidence": self.agent_confidence,
            "regime": self.regime,
            "funding_rate_8h": self.funding_rate_8h,
            "oi_imbalance": self.oi_imbalance,
            "price": self.price,
            "created_at": self.created_at,
        }


class SignalGenerator:
    def __init__(
        self,
        analyzer: Optional[MarketAnalyzer] = None,
        simulator: Optional[AgentSimulator] = None,
        reasoner: Optional[LLMReasoner] = None,
        config: type = Config,
    ):
        self._reasoner = reasoner or LLMReasoner(config)
        self._analyzer = analyzer or MarketAnalyzer()
        self._simulator = simulator or AgentSimulator(self._reasoner)
        self._threshold = config.SIGNAL_CONFIDENCE_THRESHOLD

    def generate(self, symbol: str, skip_agents: bool = False) -> PerpSignal:
        logger.info(f"Generating signal for {symbol}")

        context = self._analyzer.analyze(symbol)
        logger.info(f"Market context: {context.summary}")

        debate: Optional[AgentDebate] = None
        if not skip_agents:
            debate = self._simulator.simulate(context)

        debate_text = debate.debate_summary if debate else None
        llm_result: LLMResponse = self._reasoner.reason(context.summary, debate_text)

        signal = PerpSignal(
            symbol=symbol,
            direction=llm_result.direction,
            confidence=llm_result.confidence,
            timeframe=llm_result.timeframe,
            thesis=llm_result.thesis,
            risks=llm_result.risks,
            agent_consensus=debate.consensus_direction if debate else "N/A",
            agent_confidence=debate.consensus_confidence if debate else 0.0,
            regime=f"{context.regime.trend}/{context.regime.volatility}",
            funding_rate_8h=context.market.funding_rate_8h,
            oi_imbalance=context.market.oi_imbalance,
            price=context.market.price,
        )

        logger.info(
            f"Signal [{symbol}]: {signal.direction} conf={signal.confidence:.2f} | {signal.thesis[:80]}"
        )
        return signal

    def generate_all(self, skip_agents: bool = False) -> list[PerpSignal]:
        signals = []
        for symbol in Config.SUPPORTED_MARKETS:
            try:
                sig = self.generate(symbol, skip_agents=skip_agents)
                if sig.confidence >= self._threshold:
                    signals.append(sig)
            except Exception as e:
                logger.error(f"Signal generation failed for {symbol}: {e}")
        return signals
