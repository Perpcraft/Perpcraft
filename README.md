# Perpcraft 🔥

<div align="center">

**The first autonomous AI agent for Solana perpetuals.**
*Craft your perps. Let the machine think.*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![CI](https://github.com/nujar00t/perpcraft/actions/workflows/ci.yml/badge.svg)](https://github.com/nujar00t/perpcraft/actions)
[![Solana](https://img.shields.io/badge/Solana-mainnet-9945FF.svg)](https://solana.com/)

</div>

---

## What is Perpcraft?

Perpcraft is an **open-source AI agent framework** that autonomously analyzes, signals, and reasons about Solana perpetual markets using large language models.

It's not a bot. It's not a degen calculator. It's a **multi-agent reasoning system** that treats on-chain data as a language — and lets LLMs speak it fluently.

> *"We didn't make a trading bot. We taught an LLM to understand liquidation cascades and it started writing better analysis than most paid newsletters."*

### Core Features

- **LLM Reasoner** — Claude / GPT-compatible reasoning layer that interprets market structure, funding rates, and open interest in natural language
- **Multi-Agent Simulation** — spawns parallel AI agents representing different market actors (whale, retail, MM) to simulate potential price scenarios
- **Solana Perp Intelligence** — live data ingestion from Jupiter, Drift Protocol, and Zeta Markets via RPC + WebSocket
- **Signal Engine** — generates structured long/short signals with confidence scores and narrative explanations
- **Web Dashboard** — real-time Vue3 UI with live agent feed, signal tracker, and position monitor

---

## Architecture

```
┌─────────────────────────────────────────────┐
│                  Perpcraft                   │
│                                             │
│  ┌──────────┐    ┌──────────┐    ┌────────┐ │
│  │  Solana  │───▶│  Market  │───▶│  LLM   │ │
│  │  Client  │    │ Analyzer │    │Reasoner│ │
│  └──────────┘    └──────────┘    └────┬───┘ │
│                                       │     │
│  ┌──────────────────────────────────┐ │     │
│  │        Multi-Agent Simulation    │◀┘     │
│  │  [Whale] [Retail] [MM] [Degen]   │       │
│  └──────────────┬───────────────────┘       │
│                 │                           │
│  ┌──────────────▼───────────────────┐       │
│  │         Signal Generator         │       │
│  │  confidence | direction | thesis │       │
│  └──────────────────────────────────┘       │
└─────────────────────────────────────────────┘
```

---

## Narrative

Solana perps are the most chaotic derivatives market in crypto. $10B+ daily volume. Sub-second liquidations. Funding rates that spike 300% in an hour.

Most people trade them with vibes and CT alpha.

**Perpcraft exists because that's not good enough.**

We built an agent that:
1. Reads on-chain data in real time (funding, OI, liquidations, CVD)
2. Feeds it into an LLM context window alongside historical regime patterns
3. Spawns role-based agents that debate the trade
4. Synthesizes a structured signal with a written thesis

The meme is real. The infrastructure is serious.

---

## Quickstart

### Docker (Recommended)

```bash
git clone https://github.com/nujar00t/perpcraft.git
cd perpcraft
cp .env.example .env
# fill in your API keys
docker compose up
```

Frontend: http://localhost:3000
Backend: http://localhost:5001

### Manual

```bash
# Backend
cd backend
pip install -e .
python run.py

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

---

## Configuration

Copy `.env.example` to `.env` and fill in:

```env
# LLM Provider (OpenAI-compatible)
LLM_API_KEY=your_key_here
LLM_BASE_URL=https://api.anthropic.com/v1
LLM_MODEL_NAME=claude-sonnet-4-6

# Solana
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
SOLANA_WS_URL=wss://api.mainnet-beta.solana.com

# CoinGecko (price data)
COINGECKO_API_KEY=your_key_here

# Optional: DeepInfra (cheaper inference)
DEEPINFRA_API_KEY=
DEEPINFRA_BASE_URL=https://api.deepinfra.com/v1/openai
```

---

## Project Structure

```
perpcraft/
├── backend/
│   ├── app/
│   │   ├── api/          # Flask API endpoints
│   │   ├── models/       # Data models
│   │   ├── services/     # Core business logic
│   │   └── utils/        # Shared utilities
│   ├── scripts/          # Agent runners & backtests
│   └── run.py
├── frontend/
│   └── src/
│       ├── components/   # Vue components
│       ├── views/        # Page views
│       └── api/          # API client
├── tests/                # pytest test suite
└── docker-compose.yml
```

---

## Supported Protocols

| Protocol | Data Type | Status |
|----------|-----------|--------|
| Drift Protocol | Perp markets, funding, OI | ✅ Live |
| Jupiter | Swap volume, price impact | ✅ Live |
| Zeta Markets | Options + perps | 🔄 Beta |
| Mango v4 | Perp books | 🔄 Beta |
| Pyth Network | Price oracles | ✅ Live |

---

## Contributing

PRs welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

**Bug reports**: [GitHub Issues](https://github.com/nujar00t/perpcraft/issues)

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">
<sub>Built on Solana. Powered by LLMs. Touched by degens.</sub>
</div>
