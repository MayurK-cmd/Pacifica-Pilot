# PacificaPilot — CLI UI Redesign Spec

## The Problem With The Current UI

The current REPL is a basic input loop — no visual hierarchy, no slash
autocomplete, no persistent layout, no status context. The user has to
remember every command name, can't see the agent's state at a glance, and
the chat input disappears into a scrolling wall of text. It feels like a
print-statement debug session, not a trading tool.

The target: feel like opencode or Claude Code — a proper TUI with a fixed
layout, slash command autocomplete, keyboard shortcuts, and clear visual
separation between the agent's output and the user's input.

---

## Library Choice

Use **Textual** (Python, `pip install textual`) as the TUI framework.

Reasons:
- Python-native, no JS runtime needed
- Proper widget system (panels, fixed bars, scrollable views, input)
- Handles terminal resize, mouse support, keyboard shortcuts natively
- Active, well-documented, used in production CLI tools
- Works on macOS, Linux, Windows Terminal

Do NOT use raw `curses`, `blessed`, or `rich` alone — they're too low-level
for a layout this complex. Rich is fine as a rendering layer inside Textual
widgets (Textual already uses Rich internally).

---

## Layout — Fixed 3-Panel Design

```
┌─────────────────────────────────────────────────────────────────────┐
│  HEADER BAR  [PacificaPilot]  [mode: testnet]  [dry run: ON]       │
│              [provider: claude-sonnet]  [BTC $67,420 ▲ ETH $3,210] │
├──────────────────────────────┬──────────────────────────────────────┤
│                              │                                      │
│   CHAT / OUTPUT PANEL        │   STATUS SIDEBAR                    │
│   (scrollable)               │                                      │
│                              │   Loop Agent: ● RUNNING             │
│   Agent responses, trade     │   Next cycle: 4m 32s                │
│   confirmations, command     │                                      │
│   output all appear here     │   ─── Open Positions ───            │
│                              │   BTC LONG  +$12.40  ▲              │
│                              │   ETH SHORT  -$3.20  ▼              │
│                              │                                      │
│                              │   ─── Account ───                   │
│                              │   Equity:  $2,150.00                │
│                              │   Available: $1,800.00              │
│                              │   Margin:  $350.00                  │
│                              │                                      │
│                              │   ─── Last Decision ───             │
│                              │   BTC: LONG 72% conf                │
│                              │   ETH: HOLD 48% conf                │
│                              │                                      │
│                              │   ─── Memory ───                    │
│                              │   ● Supermemory connected           │
│                              │   42 memories stored                │
├──────────────────────────────┴──────────────────────────────────────┤
│  INPUT BAR  >  [                                                  ] │
│  [/] commands  [↑↓] history  [Esc] cancel  [Ctrl+P] command palette│
└─────────────────────────────────────────────────────────────────────┘
```

### Panel details

**Header bar (top, fixed)**
- Project name + version on the left
- Mode (testnet/mainnet), dry run status, active AI provider in the center
- Live BTC and ETH mark prices on the right, updated every 30s
- Color: green for testnet/dry-run ON, amber for live/dry-run OFF, red for mainnet live

**Chat/output panel (left, scrollable)**
- All agent responses, trade confirmations, command output
- Clear visual separation: agent messages (left-aligned, accent color prefix),
  user messages (right-aligned, dim), system events (center, italic)
- Trade confirmation prompts rendered as a distinct block with
  [Y] / [N] keyboard shortcuts, not raw "type yes"
- Timestamps on every message (HH:MM:SS)
- Auto-scrolls to bottom on new content, but doesn't hijack scroll
  if user has scrolled up to read history

**Status sidebar (right, fixed, updates live)**
- Loop Agent status: ● RUNNING (green) / ⏸ PAUSED (amber) / ✗ STOPPED (red)
- Countdown to next cycle
- Open positions with live unrealized PnL (color-coded +/-)
- Account equity, available, margin
- Last AI decision per symbol with confidence score
- Supermemory status (connected / disabled)
- Updates every 10 seconds without any user action

**Input bar (bottom, fixed)**
- Always visible — never scrolls away
- Single-line input with prompt `>`
- Slash command autocomplete dropdown appears above the input bar
  when the first character typed is `/`
- Command history navigable with ↑ / ↓ arrow keys
- Shift+Enter for multiline input
- Keyboard shortcut hints shown in a dim row below the input

---

## Slash Command Autocomplete

When user types `/` in the input bar, a dropdown appears above it listing
all available commands with a short description. Typing more letters fuzzy-
filters the list in real time. Arrow keys navigate, Enter selects, Esc closes.

```
┌──────────────────────────────────────────────────────┐
│  /config    View or edit trading parameters          │
│  /account   Fetch live account stats from Pacifica  │
│  /positions List open positions with PnL            │
│  /pause     Pause the Loop Agent                    │
│  /resume    Resume the Loop Agent                   │
│  /history   Show recent trades                      │
│  /mode      Switch testnet / mainnet                │
│  /apikey    Manage AI provider keys                 │
│  /status    Full agent and account status           │
│  /backtest  Run historical backtest                 │
│  /perf...   Performance metrics (Sharpe, drawdown)  │
│  /exit      Quit PacificaPilot                      │
└──────────────────────────────────────────────────────┘
> /co|                    ← user typed /co, list filtered to /config
```

Autocomplete must:
- Appear instantly on `/` keypress, no delay
- Filter fuzzy (typing `/pos` matches `/positions`)
- Show command name + short one-line description side by side
- Show full list when only `/` is typed (all commands)
- Dismiss on Esc or if user clears the `/`
- Not interfere with natural language input (only activates on `/` prefix)

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `/` at start of input | Open slash command autocomplete |
| `↑` / `↓` in autocomplete | Navigate commands |
| `Enter` in autocomplete | Select and execute command |
| `Esc` | Close autocomplete / cancel confirmation |
| `↑` / `↓` in empty input | Navigate input history |
| `Ctrl+P` | Open full command palette (searchable) |
| `Ctrl+L` | Clear chat panel |
| `Ctrl+S` | Toggle sidebar (hide/show for more chat space) |
| `Ctrl+C` / `Ctrl+Q` | Quit with confirmation prompt |
| `Y` / `N` | Confirm / cancel a trade confirmation prompt |
| `Shift+Enter` | New line in input (for multiline messages) |
| `Ctrl+R` | Force-refresh sidebar data from Pacifica API |

---

## Trade Confirmation UX

Currently the agent prints plain text and waits for "yes" to be typed.
Replace this with a dedicated confirmation widget:

```
╔═══════════════════════════════════════════════════════╗
║  ⚠  TRADE CONFIRMATION                               ║
║                                                       ║
║  Action:   LONG BTC-PERP                             ║
║  Size:     $100 USDC                                 ║
║  Price:    ~$67,420                                  ║
║  Stop Loss:  3% → $65,397                            ║
║  Take Profit: 6% → $71,465                           ║
║  Mode:     TESTNET  |  DRY RUN: OFF                  ║
║                                                       ║
║        [Y] Confirm        [N] Cancel                  ║
╚═══════════════════════════════════════════════════════╝
```

- Y and N keys work directly without pressing Enter
- Esc cancels
- Mainnet confirmation adds a second, more emphatic step with a
  RED border and "THIS IS A REAL MAINNET ORDER" header

---

## Provider Toggle (AI Toggle Like opencode)

A quick provider switcher accessible from the header or via `/apikey`:

```
  Switch AI Provider
  ─────────────────────────────────
  ● Anthropic     claude-sonnet-4  (current)
  ○ OpenAI        gpt-4o
  ○ Google        gemini-2.0-flash
  ○ OpenRouter    meta-llama/...
  ─────────────────────────────────
  Use ↑↓ to select, Enter to switch
```

This appears as an overlay in the center of the screen, like a modal.
Accessible via `Ctrl+M` (model/provider) from anywhere in the REPL.

---

## Visual Design

**Colors** — match Pacifica's aesthetic (dark terminal, minimal, high-contrast):

| Element | Color |
|---------|-------|
| Background | Near-black (`#0a0a0a` or terminal default) |
| Primary text | Off-white (`#e8e8e8`) |
| Accent / agent name | Teal / cyan (`#00d4aa` — matches Pacifica green) |
| Positive PnL / success | Green (`#22c55e`) |
| Negative PnL / error | Red (`#ef4444`) |
| Warning / amber | Amber (`#f59e0b`) — dry run off, mainnet |
| Dim / secondary | Grey (`#6b7280`) |
| Border / separator | Dark grey (`#1f2937`) |
| Input bar background | Slightly lighter than bg (`#111111`) |

**Typography / formatting:**
- Use Rich markup inside Textual widgets for bold, color, tables
- Monospace throughout (terminal default)
- Timestamps always dim/grey — never the same color as content
- Command output (like `/account`) rendered as a Rich table, not raw text
- PnL values always include `+` or `-` prefix, never just a number

---

## OpenClaw-Inspired Patterns to Include

These specific patterns from OpenClaw's TUI are worth matching because
users coming from opencode/openclaw will expect them:

### Tool call cards (Ctrl+O to expand/collapse)
When the Chat Agent calls a trading tool (place order, fetch balance,
close position), render it as a collapsible card in the chat panel,
not as raw text. Collapsed view shows just the tool name and status.
Expanded view shows full arguments and result.

```
collapsed:  ▶ place_order(BTC, LONG, $100)  ✓ filled @ $67,420
expanded:   ▼ place_order
              args:  symbol=BTC  direction=LONG  size_usdc=100
              result: order_id=abc123  fill_price=67420  fee=0.10
```

Ctrl+O toggles collapsed/expanded for the most recent tool card.
While a tool is running, show a spinner and stream partial updates
into the card in real time.

### Settings toggle panel (Ctrl+S or /settings)
A small overlay showing toggleable settings the user can flip live:

```
┌─ Settings ──────────────────────────────┐
│  [x] Dry Run          (toggle: Ctrl+D)  │
│  [ ] Show tool output (toggle: Ctrl+O)  │
│  [x] Loop Agent       (toggle: Ctrl+P)  │
│  [x] Memory           (toggle: Ctrl+E)  │
│  [ ] Verbose logs     (toggle: Ctrl+V)  │
└─────────────────────────────────────────┘
```

Dry Run and Loop Agent toggles persist to config.json.
Show a confirmation before turning Dry Run OFF.

### Footer bar
Add a slim footer row between chat panel and input bar:

```
 loop:● RUNNING  |  provider: claude-sonnet  |  BTC/ETH  |  dry:ON  |  testnet
```

Persistent at-a-glance status without requiring the user to look at
the sidebar.

### /loop toggle (OpenClaw /deliver equivalent)
Support /loop on and /loop off as aliases for /resume and /pause
so users coming from OpenClaw have a familiar pattern.

### Session history on startup
Load last 50 messages from SQLite on startup into the chat panel so
the user has context from previous sessions, not a blank screen.
Show at the top: "── Loaded 50 messages from previous session ──"

### Light/dark terminal auto-detection
Auto-detect terminal background, default to dark. Allow override via
PACIFICAPILOT_THEME=light|dark env var.

---

## What Changes vs Current Implementation

| Current | New |
|---------|-----|
| Scrolling text wall | Fixed 3-panel layout |
| Type full command and guess | Slash autocomplete with descriptions |
| "type yes to confirm" | Visual confirmation widget, Y/N keys |
| No live status | Sidebar with live positions, PnL, agent state |
| Basic `input()` prompt | Fixed bottom input bar, always visible |
| No keyboard shortcuts | Full shortcut system |
| No provider switching | Ctrl+M overlay provider switcher |
| Raw text command output | Rich tables and formatted output |
| No price visibility | Live BTC/ETH price in header |
| No memory status | Supermemory connection shown in sidebar |

---

## Implementation Notes for Claude Code

- All Textual widgets should update via `self.call_after_refresh()` or
  Textual's reactive attributes — do not use threads writing directly to
  widgets, this causes rendering artifacts.
- The status sidebar should pull data from the shared trading core's
  in-memory state (positions, last decision, agent status) — not by
  making new Pacifica API calls on every sidebar refresh. The trading
  core updates its state; the sidebar just reads it.
- The slash autocomplete dropdown is a Textual `OptionList` widget
  positioned above the input bar, shown/hidden reactively.
- The trade confirmation widget is a Textual `ModalScreen`.
- The provider switcher is a Textual `ModalScreen`.
- Input history is a simple in-memory list, max 100 entries,
  navigated with arrow keys when input is empty.
- The existing `/command` handler logic in `repl_commands.py` stays
  unchanged — the new UI is a front-end layer, not a rewrite of
  command logic.