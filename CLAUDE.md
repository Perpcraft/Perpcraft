# Perpcraft

## Overview
Autonomous AI agent for Solana perpetual markets. LLM-powered signal generation with multi-agent debate simulation.

## Stack
- **Backend**: Python 3.11, Flask 3.0, httpx
- **Frontend**: Vue 3 + Vite, Pinia, Axios
- **AI**: Anthropic Claude (primary), DeepInfra (fallback)
- **Data**: Solana RPC, CoinGecko, Drift Protocol

## Project structure
```
backend/app/
  config.py          — env-driven configuration
  __init__.py        — Flask app factory
  api/               — REST endpoints (market, agent, signal)
  models/            — data classes (SignalRecord, Position)
  services/          — core logic
    solana_client.py — on-chain + price data
    market_analyzer.py — regime detection
    llm_reasoner.py  — LLM API wrapper
    perp_agent.py    — multi-agent simulation
    signal_generator.py — orchestrates full pipeline
  utils/             — logger, cache, rate_limiter, retry, helpers

frontend/src/
  views/Dashboard.vue — market grid + signal panel
  views/Signals.vue   — signal history
  views/Terminal.vue  — CLI-style agent terminal
  components/SignalCard.vue

tests/ — pytest, all mocked (no real API calls in tests)
```

## Dev commands
```bash
# Backend
cd backend && python run.py

# Frontend
cd frontend && npm run dev

# Both
npm run dev

# Tests
pytest tests/ -v
```

## API
- `GET /api/market/` — all markets
- `GET /api/market/<SYMBOL>` — single market with regime
- `POST /api/signal/generate` — `{symbol, skip_agents}`
- `POST /api/agent/simulate` — `{symbol}`
- `GET /api/signal/history` — `?limit=20&symbol=SOL-PERP`

## Key patterns
- All services accept injected dependencies (testable)
- Rate limiting via `RateLimiter` / `SlidingWindowLimiter`
- TTL caching for prices (15s) and market data (30s)
- Retry with exponential backoff on all external calls
- LLM supports Anthropic and OpenAI-compatible APIs
