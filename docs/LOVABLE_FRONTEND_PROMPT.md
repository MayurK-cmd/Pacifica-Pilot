Build a beautiful, modern marketing + demo landing page for "PacificaPilot" — an AI-powered trading agent for Pacifica Perpetual Futures.

## Brand

- **Name**: PacificaPilot
- **Tagline**: "Your AI co-pilot for perpetual futures trading"
- **Colors**: Dark theme with Pacifica blue (#5B9FFF), white text, purple/pink accent gradients
- **Vibe**: Terminal-meets-AI — think Warp terminal meets ChatGPT meets a trading dashboard. Dark, sleek, futuristic.
- **Logo idea**: A stylized "P" combined with a pilot's steering wheel or a brain-circuit icon

## Pages / Sections

### 1. Hero Section
- Big animated headline: "PacificaPilot — AI Trading, On-Chain"
- Subheading: "An autonomous AI agent that trades perpetual futures on Pacifica. Powered by multi-provider AI, technical analysis, and persistent memory that learns from every trade."
- CTA buttons: "Get Started" (scrolls to install section), "View on GitHub" (external link)
- Background: animated grid or particle effect with the Pacifica blue glow

### 2. How It Works (3-step)
- **Step 1**: Install with `pip install pacificapilot` → `pacifica init`
- **Step 2**: Launch with `pacifica start` — the REPL opens, the agent is ready
- **Step 3**: Trade via natural language: "open a $50 long on BTC" or ask "what's my performance?"

Each step should have a small code snippet or terminal mockup.

### 3. REPL Demo / Terminal Mockup
A **live-looking terminal embed** (not a real terminal, just CSS/HTML) showing a conversation:

```
pacifica › how are BTC markets right now?

╭── Assistant ──────────────────────────────╮
│  📊 BTC — $63,996                          │
│  Regime: Weak uptrend (MACD bullish)       │
│  RSI: 35 (leaning oversold)               │
│  → NEUTRAL with slight bullish bias         │
╰────────────────────────────────────────────╯

pacifica › open a $50 long on WIF

╭── Assistant ──────────────────────────────╮
│  Ready to place LONG order: $50 WIF        │
│  Confirm? (yes/no):                        │
╰────────────────────────────────────────────╯
```

### 4. Features Grid

Split into cards with icons, show these key features:

| Feature | Description |
|---|---|
| 🧠 **Autonomous Loop Agent** | 24/7 AI-powered trading that monitors markets and executes decisions |
| 💬 **Natural Language Chat** | "close my positions" — the AI understands via tool-calling |
| 🔄 **Agentic Tool Loop** | Claude Code-style multi-turn reasoning — the AI gathers data, thinks, then responds |
| 🧠 **Persistent Memory** | Supermemory integration — the agent remembers every trade, preference, and pattern across sessions |
| 🔐 **Non-Custodial** | Your keys, your machine. BYOK — use your own AI provider keys |
| 📊 **Technical Analysis** | Live RSI, MACD, Bollinger Bands, funding rates, volume signals |
| 🛡️ **Risk Management** | Stop-loss, take-profit, Kelly Criterion, position sizing |
| 🎮 **9 Trading Tools** | place, close, positions, balance, market data, trade history, performance, regime detection |
| 📱 **Telegram Bot** | Trade from your phone (optional) |
| 🤖 **Multi-Provider AI** | Anthropic, OpenAI, Google Gemini, OpenRouter |

### 5. The Memory Section (Supermemory integration highlight)
- Title: "The Agent That Learns"
- Explanation: "Every trade decision, market pattern, user preference, and daily performance is stored in Supermemory — a persistent, searchable memory layer that survives restarts."
- Visual: A network graph (like a knowledge graph) showing nodes connected: "LONG BTC $50" ↔ "RSI was 35" ↔ "User said: never trade SOL" ↔ "Daily PnL +$12.50"
- Quote: "Exit the CLI, come back tomorrow — the agent remembers everything."

### 6. The 9 Tools Section
A horizontal scroll or grid showing each tool as a card:

| Tool | What it does |
|---|---|
| `place_order` | Open LONG/SHORT positions |
| `close_position` | Close a specific position |
| `close_all_positions` | Flatten the entire book |
| `get_positions` | View open positions with PnL |
| `get_account_balance` | Check balance & equity |
| `get_market_price` | Full snapshot (RSI, MACD, Bollinger, volume, funding, regime) |
| `get_trade_history` | Past trades with PnL & duration |
| `get_performance_metrics` | Win rate, Sharpe, drawdown |
| `get_market_regime` | Detect trending/ranging/volatile |

### 7. Command Reference
A nicely styled table of all slash commands:

`/start` · `/stop` · `/pause` · `/resume` · `/config` · `/apikey` · `/mode` · `/status` · `/positions` · `/history` · `/performance` · `/analytics` · `/backtest` · `/portfolio` · `/account` · `/remote` · `/help`

### 8. Architecture Diagram
A clean visual showing:

```
[Chat Agent] ←→ [Loop Agent] ←→ [Trading Core] ←→ [Pacifica API]
       ↕                        ↕
[Supermemory Memory Layer]    [AI Providers: Anthropic, OpenAI, Gemini, OpenRouter]
```

### 9. Quick Install Section
Three tabs or cards:

- **pip**: `pip install pacificapilot`
- **pipx**: `pipx install pacificapilot`
- **dev**: `git clone ... && pip install -e ".[dev,telegram,memory]"`

Then the init command: `pacifica init`
Then the start: `pacifica start`

### 10. Supported AI Providers
Logos/names for: Anthropic (Claude), OpenAI (GPT), Google Gemini, OpenRouter

### 11. Security Section
- "Your keys never leave your machine"
- "BYOK — Bring Your Own Key"
- "Confirmation prompts on every trade"
- "Dry run mode by default"
- "Testnet first, mainnet with confirmation"

### 12. Footer
- GitHub repo link
- Pacifica docs link
- Supermemory link
- "Built for the Supermemory Hackathon 2025"
- MIT License

## Technical Notes for Lovable

- Use **Tailwind CSS** for styling
- Use **Framer Motion** or CSS animations for:
  - Hero text animation (typewriter effect on the tagline)
  - Terminal mockup typing effect
  - Scroll-triggered fade-ins on feature cards
  - Animated grid/particle background on hero
- Make it **fully responsive** (mobile-first)
- Dark theme is essential — this is a terminal-inspired product
- Use **Lucide icons** or custom SVG icons for features
- The terminal mockup should look like a real terminal: black background, green/blue text, blinking cursor
- Consider a **noise/grain texture** overlay for the dark background to add depth
- Pulse animation on the hero CTA buttons

## Content Notes

- The product is real and open source
- It's built in Python, runs entirely locally
- The Supermemory integration is the unique differentiator — give it visual prominence
- The 9 tools are the core interface — make them scannable
- Keep code snippets short and copy-pasteable
