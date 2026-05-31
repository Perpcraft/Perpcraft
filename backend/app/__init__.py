import logging
import warnings

warnings.filterwarnings("ignore", category=DeprecationWarning)

from flask import Flask, jsonify
from flask_cors import CORS

from app.config import Config
from app.utils.logger import get_logger

logger = get_logger(__name__)


def create_app(config_class: type = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.json.ensure_ascii = False

    CORS(app, resources={r"/api/*": {"origins": "*"}})

    logging.getLogger("werkzeug").setLevel(logging.WARNING)

    from app.api.market import bp as market_bp
    from app.api.agent import bp as agent_bp
    from app.api.signal import bp as signal_bp

    app.register_blueprint(market_bp, url_prefix="/api/market")
    app.register_blueprint(agent_bp, url_prefix="/api/agent")
    app.register_blueprint(signal_bp, url_prefix="/api/signal")

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "service": "perpcraft"})

    @app.before_request
    def log_request():
        from flask import request
        logger.debug(f"→ {request.method} {request.path}")

    logger.info("Perpcraft backend initialized")
    return app
