#!/usr/bin/env python3
"""
Minimal backtest scaffold for Perpcraft signals.

Loads signal history from a JSON file and computes basic win-rate statistics.

Usage:
    python scripts/backtest.py --file signals.json
"""
import json
import sys
import argparse
from dataclasses import dataclass
from typing import Optional

sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__file__), ".."))

from app.utils.helpers import format_pct


@dataclass
class BacktestResult:
    total: int
    correct: int
    incorrect: int
    expired: int
    win_rate: float
    avg_confidence: float


def run_backtest(signals: list[dict]) -> BacktestResult:
    resolved = [s for s in signals if s.get("outcome") in ("correct", "incorrect")]
    total = len(resolved)
    correct = sum(1 for s in resolved if s["outcome"] == "correct")
    incorrect = total - correct
    expired = sum(1 for s in signals if s.get("outcome") == "expired")
    win_rate = correct / total if total > 0 else 0.0
    avg_conf = sum(s.get("confidence", 0) for s in resolved) / total if total > 0 else 0.0

    return BacktestResult(
        total=total,
        correct=correct,
        incorrect=incorrect,
        expired=expired,
        win_rate=win_rate,
        avg_confidence=avg_conf,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="Path to signals JSON file")
    args = parser.parse_args()

    with open(args.file) as f:
        signals = json.load(f)

    result = run_backtest(signals)
    print(f"\nBacktest Results")
    print(f"  Total resolved: {result.total}")
    print(f"  Correct:        {result.correct}")
    print(f"  Incorrect:      {result.incorrect}")
    print(f"  Expired:        {result.expired}")
    print(f"  Win Rate:       {format_pct(result.win_rate * 100)}")
    print(f"  Avg Confidence: {format_pct(result.avg_confidence * 100)}")


if __name__ == "__main__":
    main()
