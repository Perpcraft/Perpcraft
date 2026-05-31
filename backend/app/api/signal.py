from flask import Blueprint, jsonify, request

from app.config import Config
from app.services.signal_generator import SignalGenerator
from app.utils.logger import get_logger

bp = Blueprint("signal", __name__)
logger = get_logger(__name__)

_generator = SignalGenerator()

# In-memory signal history (replace with DB in prod)
_signal_history: list[dict] = []


@bp.post("/generate")
def generate_signal():
    body = request.get_json(silent=True) or {}
    symbol = body.get("symbol", "SOL-PERP").upper()
    skip_agents = body.get("skip_agents", False)

    if symbol not in Config.SUPPORTED_MARKETS:
        return jsonify({"error": f"Unsupported market: {symbol}"}), 400

    try:
        signal = _generator.generate(symbol, skip_agents=skip_agents)
        result = signal.to_dict()
        _signal_history.insert(0, result)
        if len(_signal_history) > 100:
            _signal_history.pop()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Signal generation error for {symbol}: {e}")
        return jsonify({"error": str(e)}), 500


@bp.post("/generate-all")
def generate_all():
    skip_agents = request.get_json(silent=True, force=True).get("skip_agents", True) if request.data else True
    try:
        signals = _generator.generate_all(skip_agents=skip_agents)
        results = [s.to_dict() for s in signals]
        for r in results:
            _signal_history.insert(0, r)
        if len(_signal_history) > 100:
            _signal_history[:] = _signal_history[:100]
        return jsonify({"signals": results, "count": len(results)})
    except Exception as e:
        logger.error(f"Bulk signal generation error: {e}")
        return jsonify({"error": str(e)}), 500


@bp.get("/history")
def signal_history():
    limit = min(int(request.args.get("limit", 20)), 100)
    symbol = request.args.get("symbol")
    data = _signal_history
    if symbol:
        data = [s for s in data if s["symbol"] == symbol.upper()]
    return jsonify({"signals": data[:limit], "total": len(data)})
