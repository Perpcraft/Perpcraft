# Contributing to Perpcraft

PRs are welcome. A few guidelines:

## Setup

```bash
git clone https://github.com/nujar00t/perpcraft.git
cd perpcraft
cp .env.example .env
# fill in LLM_API_KEY + SOLANA_RPC_URL at minimum
npm run setup
```

## Running tests

```bash
pytest tests/ -v
```

Tests are fully mocked — no real API keys required.

## Branch naming

- `feature/your-feature`
- `hotfix/bug-description`
- `chore/task-name`

## Commit style

Conventional Commits:

```
feat: add WIF-PERP support
fix: correct funding rate calculation
chore: bump httpx to 0.28
```

## What we're looking for

- New protocol integrations (Mango, Zeta)
- Better signal evaluation / backtesting
- WebSocket live data feeds
- Agent persona improvements
- Frontend charts (e.g. price + signal overlay)
