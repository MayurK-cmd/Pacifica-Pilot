# PacificaPilot CLI

**Terminal-native, non-custodial AI trading agent for Pacifica Perpetual Futures**

PacificaPilot is a Python CLI tool that combines on-chain perpetual futures trading with AI reasoning and social sentiment analysis — all running locally on your machine with your own API keys (BYOK).

## 🎯 What It Does

- **Autonomous Loop Agent**: Continuously monitors markets, analyzes sentiment, and executes trades based on AI decisions
- **Interactive Chat Agent**: Natural language interface with `/commands` for manual trading and configuration
- **Multi-Provider AI**: Bring your own API keys for Anthropic, OpenAI, Google, or OpenRouter
- **Non-Custodial**: Your Pacifica and AI provider keys never leave your machine
- **Social Intelligence**: Integrates CoinGecko community sentiment data for informed decisions
- **On-Chain Logging**: Verifiable decision records via Solana SPL Memo program
- **Remote Mode**: Optional Telegram bot for trading from anywhere

## 🚀 Quick Start

### Installation

**Recommended: pipx (isolated environment)**
```bash
pipx install pacificapilot
```

**Or: pip**
```bash
pip install pacificapilot
```

### First-Run Setup

```bash
pacifica init
```

The setup wizard will collect:
1. Pacifica public/private keys (Solana keypair)
2. AI provider choice and API key
3. Trading parameters (symbols, position limits, confidence threshold)

All config is stored in `~/.pacificapilot/`

### Start Trading

**Interactive chat mode:**
```bash
pacifica chat
```

**Full autonomous mode (Loop + Chat + Telegram):**
```bash
pacifica start
```

## 📋 Commands

Available in both terminal REPL and Telegram:

| Command | Description |
|---------|-------------|
| `/config` | View/edit trading parameters |
| `/apikey` | Manage AI provider keys |
| `/mode` | Switch between testnet and mainnet |
| `/status` | Loop Agent status and recent decisions |
| `/positions` | Open positions with unrealized PnL |
| `/history` | Recent trades and total PnL |
| `/pause` | Stop Loop Agent (chat stays active) |
| `/resume` | Restart Loop Agent |
| `/remote` | Enable/disable Telegram mode |
| `/help` | Show all commands |

## 🔐 Security & Safety

- **Non-custodial**: Keys stored locally in `~/.pacificapilot/secrets.env` (restricted permissions)
- **Testnet default**: All new setups start on Pacifica testnet
- **Dry run default**: No real orders placed until you disable dry run
- **Mainnet confirmation**: Emphatic warning + confirmation required to switch to mainnet
- **BYOK**: Your AI provider keys go directly to the provider's API, not through us

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│        YOUR MACHINE (all components)             │
│                                                  │
│  Loop Agent ──┐                                  │
│               ├──> Trading Core ──> Pacifica API │
│  Chat Agent ──┤    (shared)                      │
│               │                                  │
│  Telegram ────┘                                  │
│                                                  │
│  Storage: config.json + SQLite                   │
│  Secrets: ~/.pacificapilot/secrets.env           │
└─────────────────────────────────────────────────┘
```

**No backend server** — everything runs locally on your machine or a VM you control.

## 📊 Trading Core Features

- **Multi-timeframe RSI**: 5m and 1h intervals with human-readable signals
- **Basis spread detection**: Flags Pacifica vs CoinGecko price divergence >2%
- **Dynamic position sizing**: Balance-aware with configurable limits
- **Trailing stops**: Automatic trailing stop-loss for open positions
- **Risk profiles**: Conservative / Balanced / Aggressive sizing
- **Confidence gating**: Only trades when AI confidence ≥ threshold

## 🤖 AI Providers

Choose one (or use different models for Loop vs Chat):

| Provider | Models | Best For |
|----------|--------|----------|
| **OpenRouter** | All providers via one API | Recommended default |
| Anthropic | Claude 3.5 Sonnet/Haiku | High-quality reasoning |
| OpenAI | GPT-4o, GPT-4o-mini | Fast, cost-effective |
| Google | Gemini 2.0 Flash | Free tier available |

## 📦 What's Included

```
pacificapilot/
├── core/              # Trading execution, market data, risk management
├── storage/           # Config.json and SQLite database
├── providers/         # AI provider adapters (Anthropic, OpenAI, Google, OpenRouter)
├── agents/            # Loop Agent and Chat Agent
├── telegram/          # Telegram bot for remote mode
├── memo/              # On-chain decision logging (Solana)
└── cli.py             # Entry point
```

## 🔧 Configuration

**Config location**: `~/.pacificapilot/config.json`

Key settings:
- `symbols`: Markets to trade (e.g., `["BTC", "ETH"]`)
- `loop_interval_seconds`: How often Loop Agent runs (default 300)
- `max_position_usdc`: Max position size per symbol
- `min_confidence`: Minimum AI confidence to place trades (0.0-1.0)
- `stop_loss_pct` / `take_profit_pct`: Exit triggers
- `risk_profile`: "conservative" | "balanced" | "aggressive"
- `mode`: "testnet" | "mainnet"
- `dry_run`: If true, no real orders placed

Edit via `/config` command or directly in the JSON file.

## 📡 Remote Mode (Telegram)

1. Get a Telegram bot token from [@BotFather](https://t.me/BotFather)
2. Add the token: `/apikey telegram <your-token>`
3. Enable remote mode: `/remote enable`
4. Copy the pairing code shown
5. Message your bot on Telegram and send `/pair <code>`
6. Use all `/commands` and natural language from Telegram

**Note**: The bot runs on your machine — it's a front door into the local Chat Agent, not a hosted service.

## 🔗 On-Chain Logging

Every Loop Agent decision is logged to Solana devnet (free) via SPL Memo program:
- Decision hash includes: symbol, action, confidence, timestamp, reasoning hash
- Transaction signature stored in SQLite
- Verifiable proof-of-decision-time without trusting local logs alone
- Default cluster: devnet (set `memo_cluster: "mainnet"` to log to mainnet)

## 🧪 Development

**Install for development:**
```bash
git clone https://github.com/yourusername/pacificapilot.git
cd pacificapilot
pip install -e ".[dev,telegram]"
```

**Run tests:**
```bash
# Test trading core
python test_trading_core.py

# Test storage layer
python test_storage.py
```

**Package structure:**
- Core modules are pure functions (no state, no side effects)
- Both agents call the same trading core — no logic duplication
- Storage layer uses SQLite (stdlib, no server) for concurrency-safe writes
- All providers implement the same `AIProvider` interface

## ⚠️ Disclaimer

PacificaPilot is experimental software for educational and research purposes. Trading perpetual futures carries significant risk of loss. The AI makes decisions autonomously within your configured guardrails, but:

- AI decisions are not financial advice
- Past performance does not guarantee future results
- You are responsible for all trades executed by the agent
- Start with testnet and small positions
- Never risk more than you can afford to lose

**Use at your own risk.**

## 📄 License

MIT License — see LICENSE file for details.

## 🐛 Issues & Support

Report issues at: https://github.com/yourusername/pacificapilot/issues

## 🎓 Built With

- [Pacifica](https://pacifica.fi) — Solana perpetual futures DEX
- [CoinGecko](https://www.coingecko.com) — Market data, community sentiment, and trending narratives
- [Anthropic Claude](https://anthropic.com) / [OpenAI](https://openai.com) / [Google Gemini](https://ai.google.dev) — AI reasoning
- [Solana](https://solana.com) — On-chain decision logging via SPL Memo
