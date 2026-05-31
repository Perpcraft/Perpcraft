from flask import Blueprint, jsonify, request

from app.config import Config
from app.services.solana_client import SolanaClient
from app.services.market_analyzer import MarketAnalyzer
from app.utils.logger import get_logger

bp = Blueprint("market", __name__)
logger = get_logger(__name__)

_client = SolanaClient()
_analyzer = MarketAnalyzer(_client)


@bp.get("/")
def list_markets():
    markets = _client.get_all_markets()
    return jsonify({
        "markets": [
            {
                "symbol": m.symbol,
                "price": m.price,
                "funding_rate_8h": m.funding_rate_8h,
                "oi_imbalance": m.oi_imbalance,
                "volume_24h": m.volume_24h,
            }
            for m in markets.values()
        ]
    })


@bp.get("/<symbol>")
def get_market(symbol: str):
    symbol = symbol.upper()
    if symbol not in Config.SUPPORTED_MARKETS:
        return jsonify({"error": f"Unsupported market: {symbol}"}), 400
    try:
        context = _analyzer.analyze(symbol)
        return jsonify({
            "symbol": context.symbol,
            "summary": context.summary,
            "price": context.market.price,
            "mark_price": context.market.mark_price,
            "index_price": context.market.index_price,
            "funding_rate_8h": context.market.funding_rate_8h,
            "open_interest_long": context.market.open_interest_long,
            "open_interest_short": context.market.open_interest_short,
            "oi_imbalance": context.market.oi_imbalance,
            "volume_24h": context.market.volume_24h,
            "basis": context.market.basis,
            "regime": {
                "trend": context.regime.trend,
                "volatility": context.regime.volatility,
                "momentum": context.regime.momentum,
                "funding_bias": context.regime.funding_bias,
                "oi_trend": context.regime.oi_trend,
                "conviction": context.regime.conviction,
            },
        })
    except Exception as e:
        logger.error(f"Market fetch error for {symbol}: {e}")
        return jsonify({"error": str(e)}), 500


@bp.get("/supported")
def supported_markets():
    return jsonify({"markets": Config.SUPPORTED_MARKETS})
