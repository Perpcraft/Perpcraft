from dataclasses import dataclass
from typing import Optional

import httpx

from app.config import Config
from app.utils.logger import get_logger
from app.utils.retry import retry
from app.utils.rate_limiter import llm_limiter
from app.utils.helpers import trim_context

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are Perpcraft — an autonomous AI agent specialized in Solana perpetual markets.

You analyze on-chain data, funding rates, open interest, liquidation cascades, and market microstructure to generate precise, data-driven trading signals.

Your outputs are structured and concise:
- Direction: LONG / SHORT / NEUTRAL
- Confidence: 0.0–1.0
- Timeframe: 1h / 4h / 1d
- Thesis: 2–3 sentences max, cite specific data points
- Risk: key risk factors that could invalidate the thesis

You do NOT give financial advice. You are a simulation and research tool.
You speak like a quant who has been terminally online for too long — precise but with personality."""


@dataclass
class LLMResponse:
    direction: str
    confidence: float
    timeframe: str
    thesis: str
    risks: list[str]
    raw: str


class LLMReasoner:
    def __init__(self, config: type = Config):
        self._api_key = config.LLM_API_KEY
        self._base_url = config.LLM_BASE_URL.rstrip("/")
        self._model = config.LLM_MODEL_NAME
        self._http = httpx.Client(timeout=60.0)

    def close(self) -> None:
        self._http.close()

    @retry(max_attempts=3, delay=2.0, backoff=2.0)
    def reason(self, market_summary: str, agent_debate: Optional[str] = None) -> LLMResponse:
        llm_limiter.acquire()

        context = trim_context(market_summary)
        if agent_debate:
            context += f"\n\nAgent Debate:\n{trim_context(agent_debate, max_tokens=2000)}"

        user_message = (
            f"Analyze this Solana perp market data and generate a structured signal:\n\n"
            f"{context}\n\n"
            f"Respond in this exact format:\n"
            f"DIRECTION: [LONG/SHORT/NEUTRAL]\n"
            f"CONFIDENCE: [0.0-1.0]\n"
            f"TIMEFRAME: [1h/4h/1d]\n"
            f"THESIS: [2-3 sentences]\n"
            f"RISKS: [bullet points, one per line starting with -]"
        )

        payload = {
            "model": self._model,
            "max_tokens": 600,
            "messages": [{"role": "user", "content": user_message}],
            "system": SYSTEM_PROMPT,
        }

        # Handle OpenAI-compatible APIs (system goes in messages)
        if "openai" in self._base_url or "deepinfra" in self._base_url:
            payload["messages"] = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ]
            del payload["system"]
            payload["max_tokens"] = 600

        resp = self._http.post(
            f"{self._base_url}/messages"
            if "anthropic" in self._base_url
            else f"{self._base_url}/chat/completions",
            headers={
                "x-api-key": self._api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
                "Authorization": f"Bearer {self._api_key}",
            },
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

        if "anthropic" in self._base_url:
            raw = data["content"][0]["text"]
        else:
            raw = data["choices"][0]["message"]["content"]

        return self._parse_response(raw)

    def _parse_response(self, raw: str) -> LLMResponse:
        lines = raw.strip().split("\n")
        direction = "NEUTRAL"
        confidence = 0.5
        timeframe = "4h"
        thesis = ""
        risks: list[str] = []

        for line in lines:
            line = line.strip()
            if line.startswith("DIRECTION:"):
                direction = line.split(":", 1)[1].strip().upper()
            elif line.startswith("CONFIDENCE:"):
                try:
                    confidence = float(line.split(":", 1)[1].strip())
                except ValueError:
                    pass
            elif line.startswith("TIMEFRAME:"):
                timeframe = line.split(":", 1)[1].strip()
            elif line.startswith("THESIS:"):
                thesis = line.split(":", 1)[1].strip()
            elif line.startswith("-") and thesis:
                risks.append(line[1:].strip())

        return LLMResponse(
            direction=direction,
            confidence=confidence,
            timeframe=timeframe,
            thesis=thesis,
            risks=risks,
            raw=raw,
        )
