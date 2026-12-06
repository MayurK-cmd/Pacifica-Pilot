# PacificaPilot CLI Documentation

**Version:** 0.1.0  
**Status:** Active Development  
**Last Updated:** 2026-07-07

## Overview

PacificaPilot is a terminal-native, non-custodial AI trading agent for Pacifica Perpetual Futures. It combines on-chain perpetual futures trading with AI reasoning and social sentiment analysis—all running locally on your machine with your own API keys (BYOK).

## Installation

### Using pipx (Recommended)
```bash
pipx install pacificapilot
```

### Using pip
```bash
pip install pacificapilot
```

## CLI Commands

### Top-Level Commands

| Command | Description | Status |
|---------|-------------|--------|
| `pacifica init` | First-run setup wizard | ✅ Working |
| `pacifica start` | Launch Loop Agent + Chat Agent + Telegram (if enabled) | ✅ Working |
| `pacifica chat` | Interactive chat agent REPL only | ✅ Working |

### Setup Wizard (`pacifica init`)

Collects:
1. Pacifica public/private keys (Solana keypair)
2. AI provider choice and API key
3. Trading parameters (symbols, position limits, confidence threshold)

All config stored in `~/.pacificapilot/`

## Interactive Commands (Chat Mode)

Available when running `pacifica chat` or `pacifica start`:

### Account & Portfolio

| Command | Description | Status | Example |
|---------|-------------|--------|---------|
| `/account [days]` | Show account stats from Pacifica (balance, equity, PnL, volume, funding) | ✅ Fixed (2026-07-07) | `/account 30d` |
| `/positions` | List open positions with unrealized PnL | ✅ Working | `/positions` |
| `/portfolio` | Show portfolio risk metrics and correlation | ✅ Working | `/portfolio` |

### Trading History & Analytics

| Command | Description | Status | Example |
|---------|-------------|--------|---------|
| `/history [limit]` | Recent trade and decision history | ✅ Working | `/history 20` |
| `/performance [limit]` | Show performance metrics (Sharpe, drawdown, profit factor) | ✅ Working | `/performance 100` |
| `/analytics [symbol]` | Detailed analytics and monthly returns | ✅ Working | `/analytics BTC` |
| `/backtest <symbol> <days>` | Run backtest on historical data | ✅ Working | `/backtest ETH 30` |

### Configuration

| Command | Description | Status | Example |
|---------|-------------|--------|---------|
| `/config` | View current configuration | ✅ Working | `/config` |
| `/config <key> <value>` | Edit configuration parameter | ✅ Working | `/config max_position_usdc 200` |
| `/apikey` | Manage AI provider keys | ✅ Working | `/apikey` |
| `/apikey <provider> <key>` | Add/update API key | ✅ Working | `/apikey anthropic sk-ant-...` |
| `/mode [testnet\|mainnet]` | Switch between testnet and mainnet | ✅ Working | `/mode testnet` |

### Agent Control

| Command | Description | Status | Example |
|---------|-------------|--------|---------|
| `/status` | Loop Agent status and recent decisions | ✅ Working | `/status` |
| `/pause` | Stop Loop Agent (chat stays active) | ✅ Working | `/pause` |
| `/resume` | Restart Loop Agent | ✅ Working | `/resume` |
| `/remote` | Enable/disable Telegram remote mode | ✅ Working | `/remote enable` |

### Help

| Command | Description | Status |
|---------|-------------|--------|
| `/help` | Show all available commands | ✅ Working |

## Configuration Parameters

Edit via `/config <key> <value>` or directly in `~/.pacificapilot/config.json`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `symbols` | `["BTC", "ETH"]` | Markets to trade |
| `loop_interval_seconds` | `300` | How often Loop Agent runs |
| `max_position_usdc` | `50` | Max position size per symbol |
| `min_confidence` | `0.6` | Minimum AI confidence to place trades (0.0-1.0) |
| `stop_loss_pct` | `3.0` | Stop loss percentage |
| `take_profit_pct` | `6.0` | Take profit percentage |
| `risk_profile` | `"balanced"` | `"conservative"` \| `"balanced"` \| `"aggressive"` |
| `mode` | `"testnet"` | `"testnet"` \| `"mainnet"` |
| `dry_run` | `true` | If true, no real orders placed |
| `use_coingecko_fallback` | `true` | Use CoinGecko data if Pacifica unavailable |

## AI Providers

Configure with `/apikey <provider> <key>`:

| Provider | Models | Notes |
|----------|--------|-------|
| `openrouter` | All providers via one API | Recommended default |
| `anthropic` | Claude 3.5 Sonnet/Haiku | High-quality reasoning |
| `openai` | GPT-4o, GPT-4o-mini | Fast, cost-effective |
| `google` | Gemini 2.0 Flash | Free tier available |

## Recent Fixes (2026-07-07)

### `/account` Command
**Status:** ✅ Now Working

**Issues Fixed:**
1. Removed duplicate method definition causing conflicts
2. Fixed incorrect API endpoint URLs:
   - `get_account_info`: `/account-info` → `/account`
   - `get_trade_history`: `/trade-history` → `/trades/history`
   - `get_account_equity_history`: `/account-equity-history` → `/portfolio`
   - `get_funding_history`: `/funding-history` → `/funding/history`
   - `get_account_balance_history`: `/account-balance-history` → `/account/balance/history`
3. Fixed data structure mismatch in equity history processing

**Output Format:**
```
============================================================
PACIFICA ACCOUNT STATS
============================================================
Wallet: HxjB35T6...JNsFpYbo

Balance & Equity:
  USDC Balance: $2,000.00
  Account Equity: $2,150.25
  Available to Trade: $1,800.75
  Margin Used: $349.50

Open Positions:
  Position Count: 2
  Total Position Value: $500.00
  Unrealized PnL: +$50.00

Performance (7d):
  Total PnL: +$150.25 (+7.52%)

Trading Activity (25 trades):
  Total Trading Volume: $15,430.00

Funding Payments (last 10):
  Total Funding: -$12.50

============================================================
```

## Architecture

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

## File Structure

```
~/.pacificapilot/
├── config.json          # Trading configuration
├── secrets.env          # API keys and private keys (restricted permissions)
├── positions.json       # Current position state
└── trades.db           # SQLite database for trade history
```

## Security

- **Non-custodial**: Keys stored locally in `~/.pacificapilot/secrets.env`
- **Testnet default**: All new setups start on Pacifica testnet
- **Dry run default**: No real orders placed until you disable dry run
- **Mainnet confirmation**: Emphatic warning + confirmation required
- **BYOK**: Your AI provider keys go directly to the provider's API

## Known Limitations

1. **Natural language trading**: Experimental, limited functionality
2. **WebSocket subscriptions**: Not yet implemented for real-time updates
3. **Advanced order types**: Only market and limit orders supported
4. **Multi-account**: Single account per installation

## Troubleshooting

### `/account` command fails
- **Fixed as of 2026-07-07** - ensure you're running the latest version
- Verify Pacifica API keys are set: `/apikey`
- Check mode: `/mode` (testnet vs mainnet)

### No market data
- Check Pacifica keys are configured
- Enable CoinGecko fallback: `/config use_coingecko_fallback true`

### Login fails (dashboard)
- Verify Privy App ID/Secret in backend `.env`
- Check MongoDB connection

### Agent shows Offline
- Toggle "Enabled" ON in the Config tab (dashboard)
- Verify `AGENT_API_SECRET` matches between agent and backend

## Development

### Install for development
```bash
git clone https://github.com/yourusername/pacificapilot.git
cd pacificapilot
pip install -e ".[dev,telegram]"
```

### Run tests
```bash
python test_trading_core.py
python test_storage.py
```

## Support

- **Issues**: Report at project GitHub repository
- **Documentation**: See `CLI_README.md` and `README.md`
- **API Docs**: https://pacifica.gitbook.io/docs

## License

MIT License — see LICENSE file for details

---

**Note**: This is experimental software. Trading perpetual futures carries significant risk of loss. Start with testnet and small positions. Never risk more than you can afford to lose.
