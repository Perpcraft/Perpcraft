from dataclasses import dataclass, field
from typing import Optional
from app.utils.helpers import utcnow_iso


@dataclass
class SignalRecord:
    id: str
    symbol: str
    direction: str
    confidence: float
    timeframe: str
    thesis: str
    risks: list[str]
    price: float
    regime: str
    funding_rate_8h: float
    oi_imbalance: float
    agent_consensus: str
    agent_confidence: float
    created_at: str = field(default_factory=utcnow_iso)
    resolved_at: Optional[str] = None
    outcome: Optional[str] = None  # "correct" | "incorrect" | "expired"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "symbol": self.symbol,
            "direction": self.direction,
            "confidence": self.confidence,
            "timeframe": self.timeframe,
            "thesis": self.thesis,
            "risks": self.risks,
            "price": self.price,
            "regime": self.regime,
            "funding_rate_8h": self.funding_rate_8h,
            "oi_imbalance": self.oi_imbalance,
            "agent_consensus": self.agent_consensus,
            "agent_confidence": self.agent_confidence,
            "created_at": self.created_at,
            "resolved_at": self.resolved_at,
            "outcome": self.outcome,
        }
