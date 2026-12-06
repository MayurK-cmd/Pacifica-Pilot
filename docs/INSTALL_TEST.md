# PacificaPilot CLI — Installation & Testing Guide

## Quick Start

### 1. Install the package locally

```bash
# Install in development mode with all dependencies
pip install -e ".[telegram]"
```

This installs the `pacifica` command and all dependencies.

### 2. Run the setup wizard

```bash
pacifica init
```

You'll be prompted for:
- Pacifica public/private keys (Solana keypair)
- AI provider (OpenRouter recommended, or Anthropic/OpenAI/Google)
- AI provider API key
- Trading symbols (default: BTC, ETH)
- Max position size (default: $100 USDC)
- Min confidence threshold (default: 60%)

**Config is saved to**: `~/.pacificapilot/config.json`  
**Secrets are saved to**: `~/.pacificapilot/secrets.env` (restricted permissions)

### 3. Test the Chat Agent

```bash
pacifica chat
```

Try these commands:
- `/help` — Show all available commands
- `/config` — View your configuration
- `/status` — Check Loop Agent status
- Type `exit` to quit

### 4. Test the full system

```bash
pacifica start
```

This launches:
- **Loop Agent**: Autonomous trading on configured interval (default 5 min)
- **Chat Agent**: Interactive REPL in the terminal
- **Telegram bot**: If remote mode is enabled

Press `Ctrl+C` to stop all agents.

## Testing Without Real Keys

If you don't have real API keys yet, you can still test the structure:

```bash
# Test core trading functions
python test_trading_core.py

# Test storage layer
python test_storage.py
```

These tests will:
- Connect to Pacifica testnet API
- Fetch market data from Pacifica (CoinGecko fallback)
- Calculate RSI and risk metrics
- Test config and database operations
- NOT place any real orders (dry run mode)

## Default Safety Settings

New installations start with:
- ✅ Mode: **testnet**
- ✅ Dry run: **true** (no real orders)
- ✅ Memo cluster: **devnet** (free Solana logging)

To disable dry run (testnet only at first):
```bash
pacifica chat
# Then type:
/config dry_run false
```

To switch to mainnet (requires emphatic confirmation):
```bash
/mode mainnet
# You must type: YES I UNDERSTAND
```

## Project Structure

```
pacificapilot/               # Main package
├── core/                    # Trading engine (pure functions)
│   ├── trading.py          # Order execution, position management
│   ├── market_data.py      # Pacifica + CoinGecko data, RSI
│   └── risk.py             # Position sizing, validation
├── storage/                 # Local persistence (no DB server)
│   ├── config.py           # config.json management
│   └── database.py         # SQLite for trades/positions/decisions
├── providers/               # BYOK AI adapters
│   ├── base.py             # Shared prompt builder
│   ├── anthropic.py        # Claude direct
│   ├── openai.py           # GPT direct
│   ├── google.py           # Gemini direct
│   └── openrouter.py       # Unified API (recommended)
├── agents/                  # Two agents, one trading core
│   ├── loop.py             # Autonomous trading loop
│   └── chat.py             # Interactive REPL with /commands
├── telegram/                # Remote mode via Telegram
│   └── bot.py              # Routes messages to Chat Agent
├── memo/                    # On-chain decision logging
│   └── logger.py           # SPL Memo program (Solana)
├── cli.py                   # Entry point (pacifica command)
├── orchestrator.py          # Runs all agents concurrently
├── sentiment.py             # CoinGecko community sentiment
└── setup.py                 # First-run wizard

test_trading_core.py         # Test market data & risk functions
test_storage.py              # Test config & database
pyproject.toml               # Package definition
CLI_README.md                # Full user documentation
```

## Key Features Built

✅ **Non-custodial**: Keys stay on your machine  
✅ **BYOK**: Bring your own AI provider keys  
✅ **Testnet default**: Safe testing environment  
✅ **Dry run default**: No accidental real orders  
✅ **Multi-timeframe RSI**: 5m and 1h with signals  
✅ **Trailing stops**: Dynamic SL/TP tracking  
✅ **Basis spread detection**: Cross-check Pacifica vs CoinGecko  
✅ **On-chain logging**: Verifiable decisions via Solana SPL Memo  
✅ **Remote mode**: Trade from Telegram  
✅ **Cost tracking**: Token usage and API cost estimates  

## Next Steps

1. **Test locally first**:
   ```bash
   pip install -e ".[telegram]"
   python test_trading_core.py
   python test_storage.py
   ```

2. **Run setup wizard**:
   ```bash
   pacifica init
   ```

3. **Test chat commands**:
   ```bash
   pacifica chat
   /help
   /config
   /status
   ```

4. **Review configuration**:
   - Edit `~/.pacificapilot/config.json` directly, or
   - Use `/config <key> <value>` commands

5. **Before mainnet**: Test thoroughly on testnet with small positions

## Troubleshooting

**"pacifica command not found"**:
```bash
# Make sure the package is installed
pip list | grep pacificapilot

# Or install again
pip install -e .
```

**"No API key found"**:
```bash
pacifica chat
/apikey openrouter <your-key>
```

**Telegram pairing**:
```bash
# In terminal
pacifica chat
/remote enable
# Copy the 6-digit code shown

# In Telegram, message your bot:
/pair 123456
```

## Documentation

- **User guide**: `CLI_README.md`
- **Commands reference**: `docs/CLI_COMMANDS.md`
- **Architecture spec**: `docs/PACIFICAPILOT_SPEC.md`
- **Build progress**: `docs/BUILD_PROGRESS.md`

## Support

Built following the spec from `docs/PACIFICAPILOT_SPEC.md` section 12 build order.

Ready to trade autonomously on Pacifica with AI reasoning + social sentiment!
