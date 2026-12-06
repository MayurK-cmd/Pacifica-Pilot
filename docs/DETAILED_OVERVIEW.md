# PacificaPilot — Deep Dive

## Table of Contents

1. [Who Can Use This?](#who-can-use-this)
2. [What Problem Does It Solve?](#what-problem-does-it-solve)
3. [Why Is It Better Than Other Trading Agents?](#why-is-it-better-than-other-trading-agents)
4. [The Tech Stack Explained](#the-tech-stack-explained)
5. [How Supermemory Powers the Memory Layer](#how-supermemory-powers-the-memory-layer)
6. [How to Use It](#how-to-use-it)
7. [Architecture Overview](#architecture-overview)
8. [How the Agentic Tool Loop Works](#how-the-agentic-tool-loop-works)
9. [Comparison With Other Tools](#comparison-with-other-tools)

---

## Who Can Use This?

### Crypto Traders
You trade perpetual futures on Pacifica and want an AI agent that runs 24/7, makes decisions based on real technical indicators, and **remembers your preferences and past trades across sessions**. No cloud setup, no monthly subscription — just your keys and your machine.

### AI / ML Enthusiasts
You want to see LLM tool-calling in action in a real financial application. PacificaPilot demonstrates multi-provider AI (Anthropic, OpenAI, Google, OpenRouter), persistent memory via Supermemory, agentic tool loops, and a Textual TUI — all in a single Python codebase.

### Hackathon Participants
PacificaPilot was built for the Supermemory hackathon. It demonstrates:
- End-to-end local AI agent with zero cloud dependencies
- Persistent memory that actually improves the agent over time
- Multi-provider AI with graceful fallback
- A polished TUI that feels like a professional trading tool

### Developers
The codebase is clean Python with clear separation of concerns. Adding new tools, AI providers, or memory containers is straightforward. It's a great reference architecture for anyone building AI agents with tool-calling.

### Privacy-Conscious Users
With local Supermemory mode (`npx supermemory local`), **zero data leaves your machine** — no cloud dependency, no telemetry, no third-party servers.

---

## What Problem Does It Solve?

### 1. The Hallucination Problem
**Every trading agent starts from zero every session.** Open the CLI, and the AI has no idea what it traded yesterday, what patterns it noticed, or what you told it. This causes:

> **User:** "Why did you make that trade last Tuesday?"
> **Agent:** "Based on the RSI being overbought, I decided to short BTC."
> *(The trade never happened. The AI hallucinated it.)*

**PacificaPilot's solution:** Supermemory stores every trade decision, pattern, and preference. When the user asks about past trades, the AI searches memory and responds from real data — not imagination.

### 2. The Repetition Problem
**Users have to re-state preferences constantly.**

> *Session 1:* "I never want to trade SOL."
> *Session 2:* "I told you last time, no SOL."
> *Session 3:* "WHY DO I KEEP SAYING THIS."

**PacificaPilot's solution:** Preferences are stored in Supermemory with the `preferences` container tag. They're injected into the AI's system prompt at every session start. Said once, remembered forever.

### 3. The Context Problem
**CLI trading tools feel like debug sessions.** Raw JSON output, no visual hierarchy, no sense of what the agent is doing.

**PacificaPilot's solution:** A Textual TUI with:
- Fixed header showing mode, prices, and provider
- Scrollable chat panel with styled user/agent/system messages
- Live sidebar with agent status, positions, account, decisions, memory
- Slash command autocomplete with fuzzy filtering
- Keyboard-driven workflow (Ctrl+P palette, Ctrl+M provider switch, etc.)

### 4. The Lock-In Problem
**Most trading bots tie you to one AI provider or require a hosted backend.**

**PacificaPilot's solution:** BYOK (Bring Your Own Key). Use Anthropic, OpenAI, Google Gemini, or OpenRouter. Swap with `/apikey`. No accounts, no subscriptions, no data leaving your machine.

### 5. The Opaque Agent Problem
**Most trading bots are black boxes.** You don't know why they made a trade.

**PacificaPilot's solution:** The agentic tool loop shows every step. The AI explains what it's doing, calls tools to gather data, shows you the results, and then explains its reasoning. Every decision is logged to Supermemory with the full rationale.

---

## Why Is It Better Than Other Trading Agents?

| Feature | Other Trading Bots | PacificaPilot |
|---|---|---|
| **Memory** | None — start from zero every session | Supermemory across sessions — remembers trades, patterns, preferences |
| **AI Providers** | Usually one (OpenAI API) | BYOK — Anthropic, OpenAI, Google, OpenRouter |
| **UI** | CLI prints, basic REPL, or web dashboard | Textual TUI — 3-panel, autocomplete, live sidebar, modals |
| **Tool Loop** | One-shot "ask and respond" | Multi-turn agentic loop — gather data, reason, then respond |
| **Data Locality** | Often requires a hosted backend | 100% local — your machine, your keys |
| **Technical Analysis** | May not have real indicators | Live RSI, MACD, Bollinger, funding, volume, regime detection |
| **Market Regime** | Usually not detected | Trending/ranging/volatile detection with trading guidance |
| **Install** | Complex Docker/Kubernetes setup | `pip install pacificapilot` |
| **Cost** | Monthly SaaS fees + API costs | Free (open source) + your API keys only |

---

## The Tech Stack Explained

### Why Python?
- Universal language for AI/ML
- Rich ecosystem for trading, data analysis, and LLM integration
- The `supermemory`, `openai`, `anthropic`, `google-generativeai` SDKs are all Python-first

### Why Textual (not curses/rich/blessed)?
- **Proper widget system** — panels, scrollable views, input, modals, reactive attributes
- **Handles terminal resize** — automatically reflows layout
- **Mouse support** out of the box
- **CSS-based styling** — familiar to web developers
- **Built on Rich** — can render Rich tables, panels, and markup inside widgets

### Why Supermemory?
- **First memory layer designed for AI agents** — not a generic database
- **Semantic search** — query by natural language, not SQL
- **Profile/context endpoint** — get a distilled summary of what the agent knows
- **Container tags** — separate memory types (decisions, patterns, preferences, performance)
- **Local AND cloud modes** — same API, same SDK, one config change
- **Free tiers** — no cost to start

### Why BYOK AI?
- No vendor lock-in
- Use the best model for each task (Claude for reasoning, GPT for speed, Gemini free tier)
- Swap providers without changing code
- No monthly subscription — pay only for what you use

### Why Pacifica Perpetual Futures?
- Non-custodial on-chain trading
- Real testnet for safe development
- REST API for live market data and order execution
- No KYC for testnet

---

## How Supermemory Powers the Memory Layer

### The Three Operations

| Operation | What it does | When it runs |
|---|---|---|
| `memory.add()` | Save a fact to Supermemory | After every trade decision, position close, pattern detection, preference statement, daily summary |
| `memory.recall()` | Search memories by natural language | Before the Chat Agent answers a history/preference question |
| `memory.context()` | Get full user profile | At every Chat Agent session start — injected into system prompt |

### The 5 Container Tags

```
decisions    → "LONG BTC at $50k, confidence 75%, RSI was 35"
patterns     → "Funding rate spike on ETH: 0.003 at 14:30"
preferences  → "User never wants to trade BONK on either network"
performance  → "Daily: 3 trades, +$12.50 USDC, 67% win rate"
errors       → "CoinGecko fallback activated for BTC at 14:30"
```

### The Flow

```
User says "never trade SOL"
        ↓
_extract_preference("never trade SOL") → "User preference: never trade SOL"
        ↓
memory.add("User preference: never trade SOL", container_tag="preferences")
        ↓       ↓                                   ↓
    (saved to    ↓                                   ↓
     Supermemory ↓                                   ↓
     API)        ↓                                   ↓
           [Next session start]              [User asks about preferences]
                 ↓                                   ↓
memory.context() → "--- MEMORY CONTEXT ---\n  User preference: never trade SOL\n--- END MEMORY CONTEXT ---"
                 ↓                                   ↓
        Injected into system prompt            memory.recall("preferences")
        AI sees it immediately                 Returns matching memories
```

### Local vs Cloud Mode

| Aspect | Cloud | Local |
|---|---|---|
| **Setup** | Get key from app.supermemory.ai | `npm i -g supermemory && npx supermemory local` |
| **Data** | Stored on Supermemory servers | Stored in `./.supermemory` on your machine |
| **Privacy** | Data leaves your machine | Zero data leaves your machine |
| **Dependency** | Internet connection required | Fully offline capability |
| **Best for** | Remote servers, VMs, convenience | Privacy-sensitive users, hackathon submission |

---

## How to Use It

### First Run

```bash
# Install
pip install pacificapilot

# Setup wizard
pacifica init
# → Step 1: Pacifica keys (public + private Solana keypair)
# → Step 2: AI provider (OpenRouter recommended)
# → Step 3: Trading config (symbols, position size, confidence)
# → Step 4: Supermemory (local or cloud, or skip)
```

### Daily Use

```bash
# Launch the TUI
pacifica start
```

The TUI shows:
- **Header** — mode (testnet/mainnet), dry run status, AI provider, live BTC/ETH prices
- **Chat Panel** (left) — conversation with the AI agent, command output
- **Sidebar** (right) — live status: agent state, positions, account, decisions, memory
- **Input Bar** (bottom) — type messages or /commands

### Key Commands

| Command | What it does |
|---|---|
| `/start` | Boot the autonomous Loop Agent |
| `/stop` | Stop the Loop Agent |
| `/pause` | Soft-pause the loop |
| `/resume` | Resume the loop |
| `/config` | View/edit trading parameters |
| `/apikey` | Manage AI provider and Supermemory keys |
| `/mode` | Switch testnet/mainnet |
| `/status` | View system status |
| `/help` | Show all commands |

### Natural Language Examples

```
"open a $50 long on WIF"        → Places order with confirmation
"close all my positions"         → Batch closes everything
"how are BTC markets?"           → Full market analysis with AI reasoning
"what's my performance?"         → Win rate, Sharpe, PnL
"I never want to trade BONK"     → Saved to Supermemory permanently
"what did I trade last week?"    → Recalled from Supermemory
"why did you make that trade?"   → AI explains reasoning from memory
```

---

## Architecture Overview

```
pacificapilot/
├── agents/
│   ├── chat.py      ← Chat Agent with agentic tool loop
│   ├── loop.py      ← Autonomous Loop Agent
│   └── tools.py     ← 9 trading tools + execute/confirm logic
├── core/
│   ├── trading.py   ← Order placement, position management
│   ├── market_data.py  ← Live RSI, MACD, Bollinger, volume
│   ├── risk.py      ← Position sizing, Kelly Criterion
│   ├── analytics.py ← Performance metrics
│   └── pacifica_api.py  ← Pacifica REST client
├── providers/
│   ├── anthropic.py ← Claude integration
│   ├── openai.py    ← GPT integration
│   ├── google.py    ← Gemini integration
│   └── openrouter.py ← OpenRouter integration
├── memory/
│   └── client.py    ← PilotMemory — Supermemory wrapper
├── ui/
│   ├── repl.py      ← Legacy REPL (preserved)
│   ├── repl_commands.py  ← Shared command implementations
│   └── tui/
│       ├── app.py         ← Main Textual App
│       ├── header.py      ← Top bar with prices
│       ├── chat_panel.py  ← Scrollable output
│       ├── sidebar.py     ← Live status sidebar
│       ├── input_bar.py   ← Fixed bottom input
│       ├── autocomplete.py ← Slash command dropdown
│       ├── modals.py      ← Confirmations, settings
│       └── state.py       ← Shared PilotState singleton
├── storage/
│   ├── config.py    ← Config JSON + secrets.env management
│   └── database.py  ← SQLite trade history
├── telegram/        ← Optional Telegram bot
├── memo/            ← On-chain memo logging
├── cli.py           ← Entry point with --legacy fallback
├── setup.py         ← First-run wizard
└── sentiment.py     ← CoinGecko community sentiment
```

---

## How the Agentic Tool Loop Works

Unlike a traditional chatbot that makes one API call and returns, PacificaPilot uses a **multi-turn reasoning loop**:

```
User: "How are BTC markets, should I trade?"
        ↓
Step 1: Send to AI with tool definitions
        ↓
Step 2: AI decides to call get_market_price("BTC")
        ↓
Step 3: Execute the tool → get full market snapshot
        ↓
Step 4: Feed result BACK to the AI (not to the user)
        ↓
Step 5: AI receives data, may call get_market_regime("BTC")
        ↓
Step 6: Execute the tool → get regime + guidance
        ↓
Step 7: Feed result BACK to the AI
        ↓
Step 8: AI has price + RSI + MACD + Bollinger + volume + regime
        ↓
Step 9: AI produces final response (no more tool calls)
        ↓
User sees: "BTC is in a weak uptrend. RSI neutral, MACD bullish.
           Volume is high confirming the move. I'd hold for now."
```

This loop runs up to 8 iterations (configurable) to prevent infinite loops. Trade actions (place_order, close_position) require user confirmation before execution.

---

## Comparison With Other Tools

| Tool | Type | Memory | UI | AI Providers | Local |
|---|---|---|---|---|---|
| **PacificaPilot** | AI Trading Agent | ✅ Supermemory | ✅ Textual TUI | ✅ BYOK (4 providers) | ✅ 100% |
| **Hummingbot** | Market making bot | ❌ | ❌ CLI | ❌ Rule-based | ✅ |
| **Freqtrade** | Strategy backtesting | ❌ | ✅ Web UI | ❌ Rule-based | ✅ |
| **Jesse** | Trading bot | ❌ | ✅ Web UI | ❌ Rule-based | ✅ |
| **TradingView Pine Script** | Strategy scripting | ❌ | ✅ Web UI | ❌ Script-based | ❌ Cloud |
| **ChatGPT + plugins** | General AI | ✅ Session only | ✅ Chat UI | ❌ OpenAI only | ❌ Cloud |
| **Claude Code** | Dev agent | ✅ Session only | ✅ TUI | ❌ Claude only | ✅ CLI |

**What makes PacificaPilot unique:**
- **First trading agent with persistent cross-session memory** — Supermemory integration is the key differentiator
- **Full local operation** — no cloud dependency for trading or memory (with local Supermemory mode)
- **BYOK AI** — use any provider, no lock-in
- **Agentic tool loop** — the AI gathers data, reasons, and explains, not just one-shot responses
- **Professional TUI** — not a debug REPL, a proper trading terminal

---

## Why It Matters

Most AI trading agents are either:
1. **Cloud-only black boxes** — you don't know how decisions are made, and your data leaves your machine
2. **Stateless CLI scripts** — no memory, no learning, no personality
3. **Single-provider locked** — you're tied to one AI vendor

PacificaPilot is different. It's:
- **Local-first** — your keys, your data, your machine
- **Memory-native** — built on Supermemory from day one
- **Provider-flexible** — use any AI, swap anytime
- **Transparent** — the agentic loop shows every step

**For the hackathon:** PacificaPilot demonstrates that an AI trading agent with persistent memory is not just possible — it's practical, it's performant, and it runs entirely on your machine. The Supermemory integration is not a gimmick; it directly solves the hallucination and repetition problems that make other AI trading agents unreliable.
