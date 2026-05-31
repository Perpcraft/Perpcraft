import uuid
from dataclasses import dataclass, field
from typing import Optional

from app.services.market_analyzer import MarketContext
from app.services.llm_reasoner import LLMReasoner
from app.utils.logger import get_logger
from app.utils.helpers import utcnow_iso

logger = get_logger(__name__)

AGENT_PERSONAS = {
    "whale": {
        "name": "Whale",
        "bias": "contrarian",
        "description": "Large position holder. Focuses on OI data, liquidation levels, and funding abuse. Always asks: who is on the other side?",
    },
    "retail": {
        "name": "Retail Degen",
        "bias": "momentum",
        "description": "Follows price action and CT alpha. High conviction, low patience. Chases breakouts, gets liquidated on retracements.",
    },
    "market_maker": {
        "name": "Market Maker",
        "bias": "neutral",
        "description": "Cares about basis, funding arbitrage, and spread. Thinks in terms of delta neutrality and carries.",
    },
    "quant": {
        "name": "Quant",
        "bias": "data",
        "description": "Pure data. Reads funding, OI imbalance, CVD, liquidation heatmaps. No narrative, only math.",
    },
}


@dataclass
class AgentOpinion:
    agent_id: str
    persona: str
    direction: str
    confidence: float
    reasoning: str
    timestamp: str = field(default_factory=utcnow_iso)


@dataclass
class AgentDebate:
    market_symbol: str
    opinions: list[AgentOpinion]
    consensus_direction: str
    consensus_confidence: float
    debate_summary: str


class PerpAgent:
    def __init__(self, persona_key: str, reasoner: Optional[LLMReasoner] = None):
        if persona_key not in AGENT_PERSONAS:
            raise ValueError(f"Unknown persona: {persona_key}")
        self.persona_key = persona_key
        self.persona = AGENT_PERSONAS[persona_key]
        self.id = str(uuid.uuid4())[:8]
        self._reasoner = reasoner or LLMReasoner()

    def form_opinion(self, context: MarketContext) -> AgentOpinion:
        logger.info(f"Agent [{self.persona['name']}] analyzing {context.symbol}")

        prompt = (
            f"You are playing the role of: {self.persona['name']}\n"
            f"Bias: {self.persona['bias']}\n"
            f"Perspective: {self.persona['description']}\n\n"
            f"Market data:\n{context.summary}\n\n"
            f"Regime: {context.regime.trend} / {context.regime.volatility} vol / "
            f"funding={context.regime.funding_bias} / OI={context.regime.oi_trend}\n\n"
            f"From YOUR persona's perspective, what is your read on this market?"
        )

        result = self._reasoner.reason(prompt)

        return AgentOpinion(
            agent_id=self.id,
            persona=self.persona["name"],
            direction=result.direction,
            confidence=result.confidence,
            reasoning=result.thesis or result.raw[:300],
        )


class AgentSimulator:
    def __init__(self, reasoner: Optional[LLMReasoner] = None):
        self._reasoner = reasoner or LLMReasoner()
        self._agents = {
            key: PerpAgent(key, self._reasoner)
            for key in AGENT_PERSONAS
        }

    def simulate(self, context: MarketContext) -> AgentDebate:
        logger.info(f"Running agent simulation for {context.symbol}")
        opinions: list[AgentOpinion] = []

        for agent in self._agents.values():
            try:
                opinion = agent.form_opinion(context)
                opinions.append(opinion)
                logger.info(
                    f"  [{opinion.persona}] → {opinion.direction} "
                    f"(conf={opinion.confidence:.2f})"
                )
            except Exception as e:
                logger.error(f"Agent {agent.persona['name']} failed: {e}")

        consensus_dir, consensus_conf = self._compute_consensus(opinions)
        summary = self._summarize_debate(opinions)

        return AgentDebate(
            market_symbol=context.symbol,
            opinions=opinions,
            consensus_direction=consensus_dir,
            consensus_confidence=consensus_conf,
            debate_summary=summary,
        )

    def _compute_consensus(self, opinions: list[AgentOpinion]) -> tuple[str, float]:
        if not opinions:
            return "NEUTRAL", 0.0

        scores = {"LONG": 0.0, "SHORT": 0.0, "NEUTRAL": 0.0}
        for op in opinions:
            d = op.direction.upper()
            if d in scores:
                scores[d] += op.confidence

        winner = max(scores, key=scores.__getitem__)
        total = sum(scores.values())
        confidence = scores[winner] / total if total > 0 else 0.0

        return winner, round(confidence, 3)

    def _summarize_debate(self, opinions: list[AgentOpinion]) -> str:
        if not opinions:
            return "No opinions generated."
        lines = []
        for op in opinions:
            lines.append(f"[{op.persona}] {op.direction} ({op.confidence:.0%}): {op.reasoning[:120]}")
        return "\n".join(lines)
