from flask import Blueprint, jsonify, request

from app.config import Config
from app.services.market_analyzer import MarketAnalyzer
from app.services.perp_agent import AgentSimulator, AGENT_PERSONAS
from app.utils.logger import get_logger

bp = Blueprint("agent", __name__)
logger = get_logger(__name__)

_analyzer = MarketAnalyzer()
_simulator = AgentSimulator()


@bp.get("/personas")
def list_personas():
    return jsonify({"personas": [
        {"key": k, "name": v["name"], "bias": v["bias"], "description": v["description"]}
        for k, v in AGENT_PERSONAS.items()
    ]})


@bp.post("/simulate")
def simulate():
    body = request.get_json(silent=True) or {}
    symbol = body.get("symbol", "SOL-PERP").upper()

    if symbol not in Config.SUPPORTED_MARKETS:
        return jsonify({"error": f"Unsupported market: {symbol}"}), 400

    try:
        context = _analyzer.analyze(symbol)
        debate = _simulator.simulate(context)
        return jsonify({
            "symbol": debate.market_symbol,
            "consensus_direction": debate.consensus_direction,
            "consensus_confidence": debate.consensus_confidence,
            "debate_summary": debate.debate_summary,
            "opinions": [
                {
                    "agent_id": op.agent_id,
                    "persona": op.persona,
                    "direction": op.direction,
                    "confidence": op.confidence,
                    "reasoning": op.reasoning,
                    "timestamp": op.timestamp,
                }
                for op in debate.opinions
            ],
        })
    except Exception as e:
        logger.error(f"Simulation error: {e}")
        return jsonify({"error": str(e)}), 500
