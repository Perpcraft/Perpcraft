#!/usr/bin/env python3
"""
Run the Perpcraft signal agent for one or all markets.

Usage:
    python scripts/run_agent.py                    # all markets, fast mode
    python scripts/run_agent.py SOL-PERP           # single market
    python scripts/run_agent.py SOL-PERP --agents  # include multi-agent debate
"""
import sys
import os
import argparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.config import Config
from app.services.signal_generator import SignalGenerator
from app.utils.logger import get_logger
from app.utils.helpers import format_usd, format_pct

logger = get_logger("run_agent")


def print_signal(signal) -> None:
    dir_color = {"LONG": "🟢", "SHORT": "🔴", "NEUTRAL": "⚪"}.get(signal.direction, "⚪")
    print(f"\n{'='*60}")
    print(f"{dir_color} {signal.symbol}  {signal.direction}  conf={signal.confidence:.0%}  [{signal.timeframe}]")
    print(f"   Price:   {format_usd(signal.price)}")
    print(f"   Regime:  {signal.regime}")
    print(f"   Funding: {signal.funding_rate_8h*100:.4f}% (8h)")
    print(f"   OI Imb:  {format_pct(signal.oi_imbalance*100)}")
    print(f"   Agents:  {signal.agent_consensus} ({signal.agent_confidence:.0%})")
    print(f"\n   Thesis: {signal.thesis}")
    if signal.risks:
        print(f"\n   Risks:")
        for r in signal.risks:
            print(f"     - {r}")
    print(f"{'='*60}")


def main():
    parser = argparse.ArgumentParser(description="Perpcraft signal agent")
    parser.add_argument("symbol", nargs="?", help="Market symbol (e.g. SOL-PERP)")
    parser.add_argument("--agents", action="store_true", help="Enable multi-agent debate")
    args = parser.parse_args()

    try:
        Config.validate()
    except ValueError as e:
        logger.error(str(e))
        sys.exit(1)

    gen = SignalGenerator()
    skip_agents = not args.agents

    if args.symbol:
        symbol = args.symbol.upper()
        if symbol not in Config.SUPPORTED_MARKETS:
            logger.error(f"Unsupported market: {symbol}. Supported: {Config.SUPPORTED_MARKETS}")
            sys.exit(1)
        signal = gen.generate(symbol, skip_agents=skip_agents)
        print_signal(signal)
    else:
        signals = gen.generate_all(skip_agents=skip_agents)
        logger.info(f"Generated {len(signals)} signals above threshold")
        for sig in signals:
            print_signal(sig)


if __name__ == "__main__":
    main()
