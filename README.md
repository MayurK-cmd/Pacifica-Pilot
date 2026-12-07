# PacificaPilot

**AI trading agent for Pacifica Perpetual Futures** — persistent memory,
multi-provider AI, natural language trading, and live CoinGecko market
context in every decision.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-green.svg)](https://python.org)
[![Data by CoinGecko API](https://img.shields.io/badge/Data%20by-CoinGecko%20API-F6834B?logo=coingecko&logoColor=white)](https://www.coingecko.com)
[![YouTube](https://img.shields.io/badge/Watch-Demo-red?logo=youtube)](https://youtu.be/XSp-tUbp6i8)

```
pip install pacificapilot
pacifica init
pacifica start
```

![CLI Screenshot](images/TUI.png)

## Quick Start

```bash
pip install pacificapilot

# Setup wizard
pacifica init
# -> Pacifica keys -> AI provider -> Trading config -> Supermemory -> Telegram

# Launch TUI
pacifica start
```

Type `/help` for commands, or just chat naturally.
`/start` boots the Loop Agent, `/stop` stops it.
`/config` to view/edit settings, `/apikey` for keys, `/remote` for Telegram pairing.

### Keyboard Shortcuts

```
Ctrl+P  Command palette     Ctrl+M  Switch AI provider
Ctrl+S  Settings toggles    Ctrl+L  Clear chat
Ctrl+R  Refresh sidebar     Ctrl+D  Toggle dry run
Ctrl+K  API key management  Ctrl+T  Mode switch
Ctrl+Q  Quit
```

## Architecture

![Architecture Diagram](images/architecture.png)

```
Chat Agent (tool loop) <-> Trading Core <-> Pacifica API
     |                        |
Loop Agent (autonomous)    Supermemory
     |
Textual TUI (3-panel)
```

## Features

- **Persistent memory** -- Trades, patterns, and preferences stored in Supermemory across sessions
- **Agentic chat** -- Multi-turn tool loop: gathers data, reasons, then responds
- **Autonomous loop agent** -- 24/7 AI-driven market monitoring and trading
- **Live technical analysis** -- RSI, MACD, Bollinger Bands, funding, volume, market regime
- **CoinGecko market context** -- 7d/30d change, market-cap rank, ATH distance, global regime and trending status are appended to the AI decision prompt every cycle
- **Community sentiment** -- CoinGecko community vote split + trending-search status feed the agent's reasoning
- **13 trading tools** -- place/close orders, cancel orders, native TP/SL, market analysis, performance metrics, regime detection
- **Analytics commands** -- `/performance`, `/analytics`, `/portfolio`, `/backtest`, `/history` for stats without asking the AI
- **Telegram remote** -- pair once with `/remote`, then monitor positions and chat with the agent from your phone
- **Multi-provider AI** -- Anthropic, OpenAI, Google Gemini, OpenRouter (BYOK)
- **Textual TUI** -- 3-panel layout with slash autocomplete, live sidebar, keyboard shortcuts
- **Non-custodial** -- Your keys, your machine. Nothing leaves.

### Supported Providers

| Provider | Models |
|----------|--------|
| Anthropic | Claude Sonnet 4, Haiku 3.5 |
| OpenAI | GPT-4o, GPT-4o-mini |
| Google | Gemini 2.0 Flash, Pro |
| OpenRouter | Any model (e.g. meta-llama, deepseek, mistral) |

## Data Providers

**Pacifica is the source of truth for execution** — mark price, funding,
open interest, positions and orders always come from the exchange.

**CoinGecko** supplies fallback data and decision context:

| Use | Endpoint |
|-----|----------|
| Fallback spot price when Pacifica is unreachable | `/simple/price` |
| Fallback candles for RSI / MACD / Bollinger | `/coins/{id}/market_chart` |
| Backtest history | `/coins/{id}/ohlc/range`, `/market_chart/range` |
| Community sentiment + trending flag in the prompt | `/coins/{id}`, `/search/trending` |
| 7d/30d change, market-cap rank, ATH distance | `/coins/markets` |
| Global regime + BTC/ETH dominance | `/global` |

A single client (`pacificapilot/core/coingecko.py`) handles all of it with a
TTL cache, fail-soft degradation (the loop keeps running with stale/partial
data) and fail-fast on HTTP 429. The free tier allows 100 calls/min (errors
count) — the cache keeps the loop well inside budget, and keyless access also
works. Set `COINGECKO_API_KEY` (plus `COINGECKO_PRO=true` for the Pro base
URL) in `~/.pacificapilot/secrets.env` — never in the repo.

**Attribution: Data by CoinGecko API.**

## Solana Usage

- **Pacifica perps on Solana** — every order (market/limit, native TP/SL)
  settles on the Solana-backed Pacifica DEX; the agent signs locally with
  `solders` keys that never leave the machine.
- **On-chain decision memos** — each AI decision hash is written to the
  Solana Memo program (devnet by default) for an auditable trail.
- **Wallet reads** — the web dashboard reads SOL balances via Solana RPC
  (read-only; the browser never signs).

## Web Dashboard

A read-only companion app in [`web/`](web/README.md): market strip, asset
detail with Pacifica Score, portfolio, and an intelligence chat with a daily
digest.

```bash
cd web
cp server/.env.example server/.env   # keys stay in the gateway, all optional
npm install
npm run dev:all                       # gateway :8001 + UI :5174
```

The browser never holds secrets — API keys live only in the local gateway,
and there is intentionally no way to trade from the UI. Panels that show
CoinGecko data are labeled "Data by CoinGecko API".

## Supermemory

Every AI decision, market pattern, user preference, and daily summary is stored in Supermemory -- a persistent, searchable memory layer that survives restarts.

```
decisions    -> "LONG BTC, confidence 75%, RSI 35"
patterns     -> "Funding spike on ETH: 0.003"
preferences  -> "Never trade BONK" -- said once, remembered forever
performance  -> "Daily: 3 trades, +$12.50, 67% win rate"
```

**Two modes:**

- **Cloud** -- `https://app.supermemory.ai` (default, cross-platform)
- **Local** -- `npx supermemory local` (offline, zero data leaves your machine)

> **Windows users:** Local mode only works on Linux and macOS.
> Install [WSL](https://learn.microsoft.com/en-us/windows/wsl/install), then inside WSL run `npx supermemory local`.
> Copy the API key from the terminal output and paste it back in the setup wizard.

## Tools

`place_order` · `close_position` · `close_all_positions` · `cancel_order` · `cancel_all_orders` · `set_position_tpsl` · `get_positions` · `get_open_orders` · `get_account_balance` · `get_market_price` · `get_trade_history` · `get_performance_metrics` · `get_market_regime`

`set_position_tpsl` attaches native exchange-side take-profit / stop-loss, so protection survives restarts.

## Telegram Remote

Enable during `pacifica init` or anytime with `/remote`. The TUI shows a one-time pairing code:

```
/remote          # enable + show pairing code
```

Open your bot on Telegram, send `/pair <code>`, and that chat is bound to your agent. After pairing you can check positions, review decisions, and trade in natural language from your phone. Only paired chat IDs are allowed.

## Testing

```bash
pip install pytest
python -m pytest tests/ -q
```

The suite covers the CoinGecko client, market-data fallback, backtests,
sentiment, decision-prompt context, config migration and the agent loop.

## Security

- **Non-custodial** -- Keys stored in `~/.pacificapilot/secrets.env` (chmod 600)
- **BYOK** -- Your AI keys go directly to your provider
- **Confirmation prompts** -- Every trade requires explicit yes/no
- **Testnet first** -- Dry run by default, mainnet requires confirmation

## Links

- [GitHub](https://github.com/MayurK-cmd/Pacifica-Pilot)
- [Issues](https://github.com/MayurK-cmd/Pacifica-Pilot/issues)
- [License](LICENSE) -- MIT
- [Contributing](CONTRIBUTING.md)
- [Solana Perps & Prediction Markets hackathon](https://hackathons.solana.com/hackathons/perps-and-prediction-markets)

## What's new — built Dec 1–8, 2026

PacificaPilot already existed; these are the hackathon additions:

- **`pacificapilot/core/coingecko.py` — CoinGecko as a core data provider.**
  One client (TTL cache, fail-soft, 429 fail-fast) replaced *two* previous
  integrations: Binance (spot price, indicator klines, backtest history) and
  Elfa AI (social sentiment).
- **Community sentiment in the loop** (`pacificapilot/sentiment.py`) —
  CoinGecko community vote split + trending-search status now feed the
  trading agent's prompt (replaces Elfa X mentions).
- **Market context injected into every decision** — 7d/30d price change,
  market-cap rank, distance from ATH, 24h volume, global regime (total
  market-cap 24h change, BTC/ETH dominance) and a trending flag are appended
  to the AI decision prompt each cycle, so CoinGecko shapes *every* trade
  decision, not just the fallback path.
- **Web gateway parity** — `/api/social/:symbol`, `/api/social/trending`,
  `/api/social/narratives` (CoinGecko trending categories) and the daily
  digest run entirely on CoinGecko.

**Disclaimer:** PacificaPilot is experimental software for educational purposes. Trading perpetual futures carries significant risk. AI decisions are not financial advice. Start with testnet and dry run enabled.
