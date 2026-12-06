# PacificaPilot — Textual TUI Visual Overhaul Spec

## Goal

Rebuild the current CLI UI using Textual to match the visual language
of the Replit animation: pitch black background, electric blue accents,
high-contrast dim/bright pairing, clean panel separation, JetBrains Mono
font throughout. No browser glow effects are possible in a real terminal —
the "glow feel" is achieved through contrast discipline and color pairing
instead.

---

## How to Simulate Glow in a Real Terminal

True CSS text-shadow/box-shadow glow does not exist in terminal emulators.
The visual impression of glow is achieved through these techniques:

1. **Bright + dim contrast pairing**
   Put `#60a5fa` (bright blue) next to `#1e3a5f` (very dark navy) and
   the eye reads the bright color as glowing. This is the core technique.

2. **Bold on accent colors**
   Bold + bright color in Textual renders as more intense on most
   terminals. All electric blue accent text should be bold.

3. **Dark navy as "shadow"**
   Use `#0a1628` as a slightly lighter-than-black surface for panels
   (not pure black). The contrast between panel surface and pitch black
   background creates depth without shadows.

4. **Unicode border characters**
   Box-drawing borders in electric blue around active elements read as
   glowing borders. `─ │ ┌ ┐ └ ┘ ├ ┤ ┬ ┴ ┼` in `#3b82f6` on black
   is as close as terminals get to a neon border.

5. **Dim everything inactive**
   When non-active elements are `#1e3a5f` and the active element is
   `#3b82f6` bold, the active element looks like it's lit up.

---

## Color System — Textual CSS Variables

Define in `pacificapilot.tcss`:

```css
/* Core */
$background:      #000000;   /* pure pitch black — page bg */
$surface:         #0a1628;   /* dark navy — panel surfaces */
$surface-dim:     #050d1a;   /* even darker — sidebar bg */
$border:          #1e3a5f;   /* dark navy border — inactive */
$border-active:   #3b82f6;   /* electric blue — active/focused */

/* Text */
$text:            #ffffff;   /* primary text */
$text-muted:      #475569;   /* dim secondary text */
$text-dim:        #1e3a5f;   /* very dim — decorative, inactive labels */
$text-accent:     #3b82f6;   /* electric blue — accent text, bold */
$text-accent-dim: #93c5fd;   /* lighter blue — values, numbers */

/* Semantic */
$success:         #22c55e;   /* green — positive PnL, wins, confirmed */
$error:           #ef4444;   /* red — negative PnL, errors, mainnet */
$warning:         #f59e0b;   /* amber — dry run off, warnings */

/* Special */
$highlight-bg:    #0f1f3d;   /* dark blue bg — selected rows, active items */
$cursor:          #3b82f6;   /* input cursor color */
```

---

## Typography

Textual does not load web fonts — it uses the terminal's configured font.
Add to setup docs and README:

```
For best visual results, set your terminal font to:
  JetBrains Mono (https://www.jetbrains.com/lego/mono/)
  or Fira Code, or any Nerd Font variant

iTerm2: Preferences → Profiles → Text → Font
macOS Terminal: Terminal → Settings → Profiles → Font
```

Inside Textual, all text rendering inherits the terminal font.
Use Rich markup for bold, italic, and color — not font changes.

---

## Layout — 3 Panel + Header + Footer + Input

```
┌──────────────────────────────────────────────────────────────────────┐
│ HEADER                                                               │
│ PacificaPilot v0.1.0    [TESTNET] [DRY:ON] [claude-sonnet]         │
│                          BTC $67,420 ▲   ETH $3,210 ▼              │
├─────────────────────────────────────────┬────────────────────────────┤
│                                         │                            │
│  CHAT PANEL                             │  SIDEBAR                   │
│  (scrollable, $surface bg)              │  ($surface-dim bg)         │
│                                         │                            │
│  12:34:01  pilot: response text         │  Loop Agent  ● RUNNING     │
│  12:34:01  you:   your message          │  Next cycle: 4m 32s        │
│  ── system event ──                     │                            │
│                                         │  ─── Positions ───         │
│  ▶ place_order(BTC,LONG,$100)           │  BTC LONG  +$8.40 ▲       │
│    ✓ filled @ $67,420                   │  ETH —     no position     │
│                                         │                            │
│                                         │  ─── Account ───           │
│                                         │  Equity:   $2,158.40       │
│                                         │  Available $1,958.40       │
│                                         │  Margin:   $200.00         │
│                                         │                            │
│                                         │  ─── Last Decision ───     │
│                                         │  BTC LONG  78% conf        │
│                                         │  ETH HOLD  44% conf        │
│                                         │                            │
│                                         │  ─── Memory ───            │
│                                         │  ● Local  42 memories      │
├─────────────────────────────────────────┴────────────────────────────┤
│ FOOTER                                                               │
│ loop:● RUNNING  │  claude-sonnet  │  BTC/ETH  │  dry:ON  │  testnet │
├──────────────────────────────────────────────────────────────────────┤
│ INPUT  > |                                                           │
│ [/] commands  [↑↓] history  [Ctrl+P] palette  [Ctrl+M] model       │
└──────────────────────────────────────────────────────────────────────┘
```

### Panel proportions
- Chat panel: 65% of width
- Sidebar: 35% of width
- Header: 2 rows fixed
- Footer: 1 row fixed
- Input bar: 2 rows fixed (input line + hint line)
- Everything else: scrollable chat panel

---

## Textual CSS — Full Stylesheet (pacificapilot.tcss)

```css
/* ── Base ───────────────────────────────────────────────── */
Screen {
    background: $background;
    color: $text;
}

/* ── Header ─────────────────────────────────────────────── */
#header {
    height: 2;
    background: $background;
    border-bottom: tall $border;
    layout: horizontal;
    align: center middle;
    padding: 0 2;
}

#header-left {
    color: $text-accent;
    text-style: bold;
    width: auto;
}

#header-center {
    width: 1fr;
    align: center middle;
    color: $text-muted;
}

#header-badge-testnet {
    background: #0f1f3d;
    color: $text-accent;
    text-style: bold;
    padding: 0 1;
    margin: 0 1;
}

#header-badge-mainnet {
    background: #3f0f0f;
    color: $error;
    text-style: bold;
    padding: 0 1;
    margin: 0 1;
}

#header-badge-dryrun-on {
    background: #0f2f1a;
    color: $success;
    padding: 0 1;
    margin: 0 1;
}

#header-badge-dryrun-off {
    background: #3f2a0f;
    color: $warning;
    text-style: bold;
    padding: 0 1;
    margin: 0 1;
}

#header-prices {
    width: auto;
    color: $text-muted;
}

/* ── Main layout ─────────────────────────────────────────── */
#main-row {
    layout: horizontal;
    height: 1fr;
}

/* ── Chat panel ─────────────────────────────────────────── */
#chat-panel {
    width: 65%;
    background: $surface;
    border-right: tall $border;
    overflow-y: auto;
    padding: 1 2;
}

/* Message types */
.msg-agent-prefix {
    color: $text-accent;
    text-style: bold;
}

.msg-agent-text {
    color: $text;
}

.msg-user {
    color: $text-muted;
    text-align: right;
}

.msg-timestamp {
    color: $text-dim;
}

.msg-system {
    color: $text-muted;
    text-style: italic;
    text-align: center;
}

.msg-history {
    color: $text-dim;
}

/* ── Tool call cards ─────────────────────────────────────── */
.tool-card {
    background: $surface-dim;
    border: tall $border;
    padding: 0 1;
    margin: 1 0;
}

.tool-card-active {
    border: tall $border-active;
}

.tool-card-header {
    color: $text-accent;
    text-style: bold;
}

.tool-card-result-success {
    color: $success;
}

.tool-card-result-error {
    color: $error;
}

.tool-card-body {
    color: $text-muted;
    display: none;
}

.tool-card-body-expanded {
    color: $text-muted;
    display: block;
}

/* ── Sidebar ─────────────────────────────────────────────── */
#sidebar {
    width: 35%;
    background: $surface-dim;
    overflow-y: auto;
    padding: 1 2;
}

.sidebar-section-header {
    color: $text-dim;
    text-style: bold;
    margin-top: 1;
}

.sidebar-agent-running {
    color: $success;
    text-style: bold;
}

.sidebar-agent-paused {
    color: $warning;
    text-style: bold;
}

.sidebar-agent-stopped {
    color: $error;
    text-style: bold;
}

.sidebar-countdown {
    color: $text-muted;
}

.sidebar-position-long {
    color: $text;
}

.sidebar-position-pnl-positive {
    color: $success;
    text-style: bold;
}

.sidebar-position-pnl-negative {
    color: $error;
    text-style: bold;
}

.sidebar-account-label {
    color: $text-muted;
}

.sidebar-account-value {
    color: $text-accent-dim;
}

.sidebar-decision-long {
    color: $success;
}

.sidebar-decision-short {
    color: $error;
}

.sidebar-decision-hold {
    color: $text-muted;
}

.sidebar-memory-connected {
    color: $text-accent;
    text-style: bold;
}

.sidebar-memory-disabled {
    color: $text-dim;
}

.sidebar-memory-offline {
    color: $error;
}

/* ── Footer ─────────────────────────────────────────────── */
#footer {
    height: 1;
    background: $background;
    border-top: tall $border;
    color: $text-muted;
    padding: 0 2;
}

/* ── Input bar ───────────────────────────────────────────── */
#input-bar {
    height: 2;
    background: $background;
    border-top: tall $border-active;
    padding: 0 2;
}

#input-prompt {
    color: $text-accent;
    text-style: bold;
    width: auto;
}

Input {
    background: $background;
    color: $text;
    border: none;
    padding: 0;
    width: 1fr;
}

Input:focus {
    border: none;
    background: $background;
}

#input-hints {
    color: $text-dim;
    height: 1;
}

/* ── Autocomplete dropdown ───────────────────────────────── */
#autocomplete {
    background: $surface-dim;
    border: tall $border-active;
    padding: 0 1;
}

.autocomplete-item {
    color: $text;
    padding: 0 1;
}

.autocomplete-item-highlighted {
    background: $highlight-bg;
    color: $text-accent;
    text-style: bold;
    padding: 0 1;
}

.autocomplete-item-desc {
    color: $text-muted;
}

.autocomplete-match {
    color: $text-accent;
    text-style: bold;
}

/* ── Modals ─────────────────────────────────────────────── */
TradeConfirmModal {
    align: center middle;
}

#trade-confirm-box {
    background: $background;
    border: tall $border-active;
    padding: 2 4;
    width: 60;
    height: auto;
}

#trade-confirm-box-mainnet {
    background: $background;
    border: tall $error;
    padding: 2 4;
    width: 60;
    height: auto;
}

.modal-title {
    color: $text-accent;
    text-style: bold;
    text-align: center;
}

.modal-title-mainnet {
    color: $error;
    text-style: bold;
    text-align: center;
}

.modal-label {
    color: $text-muted;
}

.modal-value {
    color: $text;
}

.modal-confirm-btn {
    color: $success;
    text-style: bold;
}

.modal-cancel-btn {
    color: $text-muted;
}

ProviderModal, SettingsModal, ApiKeyModal {
    align: center middle;
}

#provider-box, #settings-box, #apikey-box {
    background: $surface-dim;
    border: tall $border-active;
    padding: 2 4;
    width: 60;
    height: auto;
}

.modal-header {
    color: $text-accent;
    text-style: bold;
    margin-bottom: 1;
}

.modal-divider {
    color: $border;
}

.provider-item {
    color: $text-muted;
    padding: 0 1;
}

.provider-item-active {
    background: $highlight-bg;
    color: $text-accent;
    text-style: bold;
    padding: 0 1;
}

.settings-toggle-on {
    color: $success;
    text-style: bold;
}

.settings-toggle-off {
    color: $text-muted;
}
```

---

## Widget Implementation Details

### Header (header.py)

Two rows. Row 1: left/center/right layout.
Row 2: just the price line.

Row 1 left: `[bold $text-accent]PacificaPilot[/] [dim]v0.1.0[/]`

Row 1 center: badges rendered as Rich markup inline:
- Testnet: `[$background on #0f1f3d][$text-accent bold] TESTNET [/]`
- Mainnet: `[$background on #3f0f0f][$error bold] MAINNET [/]`
- Dry ON: `[$background on #0f2f1a][$success] DRY:ON [/]`
- Dry OFF: `[$background on #3f2a0f][$warning bold] DRY:OFF [/]`
- Provider: `[dim]claude-sonnet[/]`

Row 1 right: prices from PilotState, updated every 30s.
`[dim]BTC[/] [$text-accent-dim]$67,420[/] [green]▲[/]  [dim]ETH[/] [$text-accent-dim]$3,210[/] [red]▼[/]`

Price direction arrow: compare to last reading. Green ▲ if up,
red ▼ if down, dim – if unchanged.

### Chat Panel (chat_panel.py)

Three message types rendered as Rich Text:

**Agent message:**
```
[dim]12:34:01[/]  [bold $text-accent]pilot:[/] response text here
```

**User message** (right-aligned, use text-align right on the widget):
```
[dim]12:34:01  you: message text[/]
```

**System event** (centered, italic):
```
[dim italic]── Loop Agent paused ──[/]
```

**History messages** (loaded on startup, very dim):
```
[$text-dim]12:10:01  pilot: previous session message[/]
```

Prepend with: `[$text-dim italic]── Previous session ──[/]`

Auto-scroll: only scroll to bottom if user is already at bottom.
Track scroll position; if user scrolls up, stop auto-scrolling
until they return to bottom.

### Tool Call Cards (tool_cards.py)

Collapsed (default):
```
[$text-accent bold]▶[/] [bold]place_order[/](BTC, LONG, $100)
  [dim]running...[/]  ← while executing, show spinner
```

After completion collapsed:
```
[$text-accent bold]▶[/] [bold]place_order[/](BTC, LONG, $100)  [$success]✓ filled @ $67,420[/]
```

Expanded (Ctrl+O or click):
```
[$text-accent bold]▼[/] [bold]place_order[/]
  [dim]symbol:    [/]BTC
  [dim]direction: [/]LONG
  [dim]size_usdc: [/]100
  [$text-dim]────────────────[/]
  [dim]order_id:  [/]abc123
  [dim]fill_price:[/] [$success]$67,420[/]
  [dim]fee:       [/]$0.10
```

The card border changes from `$border` to `$border-active` while
the tool is running, then back to `$border` on completion.
Show a Textual loading indicator (spinner) in the card while running.

### Sidebar (sidebar.py)

Reads from PilotState every 10 seconds via Textual timer.
Never makes API calls.

Section headers rendered as:
`[$text-dim]─── Positions ───────────────────────[/]`
(pad the dashes to full sidebar width)

Agent status:
- Running: `[$success bold]● RUNNING[/]`
- Paused: `[$warning bold]⏸ PAUSED[/]`
- Stopped: `[$error bold]✗ STOPPED[/]`

Countdown: `[$text-muted]Next cycle: 4m 32s[/]`
Update every second via a separate 1s timer.

Position rows:
`[bold]BTC[/]  [bold]LONG[/]   [$success bold]+$8.40 ▲[/]`
`[bold]ETH[/]  [dim]—      no position[/]`

Account values:
`[$text-muted]Equity:   [/][$text-accent-dim]$2,158.40[/]`

Decision rows:
`[bold]BTC[/] [$success]LONG[/]  [$text-muted]78% conf[/]`
`[bold]ETH[/] [$text-muted]HOLD  44% conf[/]`

Memory:
- Connected local: `[$text-accent bold]● Local[/]  [$text-muted]42 memories[/]`
- Connected cloud: `[$text-accent bold]● Cloud[/]  [$text-muted]42 memories[/]`
- Disabled: `[$text-dim]○ Disabled[/]`
- Offline: `[$error]✗ Local offline[/]  [$text-dim]run: npx supermemory local[/]`

### Footer (footer.py)

Single line, all inline:
```
[dim] loop:[/][$success bold]● RUNNING[/]  [dim]│  claude-sonnet  │  BTC/ETH  │  dry:ON  │  testnet[/]
```

Updates reactively from PilotState — no timer needed.
When loop paused: `[$warning]⏸ PAUSED[/]`
When mainnet + dry OFF: `[$error bold]MAINNET LIVE[/]`

### Input Bar (input_bar.py)

Two rows:

Row 1 (input):
```
[$text-accent bold]>[/] [Input widget]
```

Row 2 (hints):
```
[$text-dim][/] commands  [↑↓] history  [Ctrl+P] palette  [Ctrl+M] model[/]
```

Input widget styling: no visible border, pure black background,
white text, electric blue cursor block via:
```css
Input>.input--cursor {
    background: $text-accent;
    color: $background;
}
```

### Autocomplete Dropdown (input_bar.py)

Use `textual-autocomplete` package. Appears above input when
first character is `/`.

Each item row:
```
[col 1: 20 chars] [$text-accent bold]/positions[/]
[col 2: rest]     [$text-muted]List open positions with live PnL[/]
```

Highlighted row:
- Background: `$highlight-bg`
- Command name: `$text-accent bold`
- Matched characters: underlined bold

The dropdown container:
- Background: `$surface-dim`
- Border: `$border-active` (1px, all sides)
- No rounded corners (border-radius: 0)
- Max height: 12 rows, scrollable if more

### Trade Confirmation Modal (modals.py)

Standard (testnet or dry run):
```
┌────────────────────────────────────────────┐
│           ⚠  TRADE CONFIRMATION           │  ← $text-accent bold
│                                            │
│  Action:       LONG BTC-PERP              │
│  Size:         $100 USDC                  │
│  Price:        ~$67,420                   │
│  Stop Loss:    3%  →  $65,397             │
│  Take Profit:  6%  →  $71,445             │
│  Mode:         TESTNET  |  Dry Run: ON    │
│                                            │
│      [Y] Confirm        [N] Cancel        │  ← Y in green, N in dim
└────────────────────────────────────────────┘
```
Border: `$border-active`

Mainnet live:
Same layout but border: `$error`, title in `$error`:
`[$error bold]⚠  LIVE MAINNET ORDER — REAL FUNDS AT RISK[/]`

Second confirmation required — Input widget asking user to
type "CONFIRM" exactly. Validate in real time:
- While typing: border stays `$error`
- When "CONFIRM" matches exactly: border turns `$success`,
  confirm button activates

Default focus: always on Cancel / No. User must actively
choose to confirm.

### Provider Switcher Modal (modals.py)

Opened with Ctrl+M:
```
┌──────────────────────────────────────────┐
│  Switch AI Provider                      │  ← $text-accent bold
│  ────────────────────────────────────    │
│  ● Anthropic    claude-sonnet-4          │  ← current, highlighted
│  ○ OpenAI       gpt-4o                   │
│  ○ Google       gemini-2.0-flash         │
│  ○ OpenRouter   meta-llama/...           │
│  ────────────────────────────────────    │
│  ↑↓ select · Enter switch · Esc close   │  ← dim
└──────────────────────────────────────────┘
```

Current provider row: `$highlight-bg` background, `$text-accent bold`
Other rows: `$text-muted`
Selected (during navigation): `$highlight-bg`, `$text` bold

### Settings Modal (modals.py)

Opened with Ctrl+S:
```
┌──────────────────────────────────────────────┐
│  Settings                                    │
│  ──────────────────────────────────────────  │
│  [x] Dry Run           Ctrl+D               │  ← [x] in green, [ ] in dim
│  [x] Loop Agent        Ctrl+P               │
│  [ ] Show tool output  Ctrl+O               │
│  [x] Memory            Ctrl+E               │
│  [ ] Verbose logs      Ctrl+V               │
│  ──────────────────────────────────────────  │
│  Space to toggle · Esc to close             │
└──────────────────────────────────────────────┘
```

Dry Run toggle OFF → close this modal, open TradeConfirmModal
asking "Disable dry run? Real orders will be placed. Confirm?"

---

## Keyboard Shortcuts — Complete

| Key | Action |
|-----|--------|
| `/` at start of input | Open slash autocomplete |
| `↑` / `↓` in autocomplete | Navigate |
| `Enter` in autocomplete | Select, fill input |
| `Esc` | Close dropdown / modal |
| `↑` / `↓` in empty input | Navigate input history |
| `Ctrl+P` | Full command palette |
| `Ctrl+M` | Provider switcher modal |
| `Ctrl+S` | Settings modal |
| `Ctrl+D` | Toggle Dry Run |
| `Ctrl+L` | Clear chat panel |
| `Ctrl+O` | Expand/collapse latest tool card |
| `Ctrl+E` | Toggle memory session on/off |
| `Ctrl+V` | Toggle verbose logs |
| `Y` / `N` | Confirm / cancel trade modal |
| `Shift+Enter` | New line in input |
| `Ctrl+Q` | Quit with confirmation |
| `Ctrl+B` | Toggle sidebar (more chat space) |
| `Ctrl+R` | Force refresh sidebar from Pacifica |

---

## Implementation Rules for Claude Code

1. Read the existing codebase first. Do NOT rewrite agent logic,
   trading core, or command handlers. This is a UI layer replacement
   only — the existing `repl_commands.py` handlers stay unchanged,
   just called from new Textual widgets instead of the old REPL.

2. Create `pacificapilot.tcss` as the single source of all colors.
   Never hardcode hex values in Python widget code. Always reference
   CSS variables or use `self.app.get_css_variables()`.

3. All widget updates must use Textual's reactive system or
   `call_after_refresh()`. Never write to widgets from background
   threads — this causes rendering corruption on all terminals.

4. The sidebar reads ONLY from PilotState. It never calls Pacifica
   API directly. PilotState is updated by agents after each cycle.

5. Trade confirmation default is always No/Cancel. Never Yes.

6. Session history loads asynchronously after TUI is visible.
   Never block startup waiting for SQLite history load.

7. Add `--legacy` flag to `cli.py` that falls back to the old
   `repl.py` for terminals that can't run Textual (very old SSH,
   minimal Docker containers). Don't delete the old repl.py yet.

8. Add to README: "For best visual results use iTerm2 or any
   terminal with JetBrains Mono configured as the font."

9. Test on macOS Terminal (basic), iTerm2, and a basic SSH session
   before marking done. The layout must not break in any of these.

10. Run `textual devtools` during development to inspect widget
    layout and CSS application. Use `textual run --dev` to enable
    hot-reload of the .tcss file during styling work.

---

## File Structure

```
pacificapilot/ui/tui/
├── __init__.py
├── app.py              # PacificaPilotApp(App) — entry, layout
├── header.py           # Header widget — prices, badges
├── chat_panel.py       # Scrollable chat output
├── sidebar.py          # Live status sidebar
├── footer.py           # Single-line status footer
├── input_bar.py        # Fixed input + autocomplete
├── tool_cards.py       # Collapsible tool call cards
├── modals.py           # Trade, Provider, Settings, ApiKey modals
└── state.py            # PilotState shared dataclass singleton

pacificapilot/
└── pacificapilot.tcss  # ALL colors and styles — single source of truth
```

---

## Build Order

1. `state.py` — PilotState dataclass
2. `pacificapilot.tcss` — full color system
3. `app.py` — skeleton layout, all panels empty
4. `header.py` — with badge rendering and price display
5. `footer.py` — single reactive line
6. `sidebar.py` — all sections, reads from PilotState
7. `chat_panel.py` — three message types + history loader
8. `tool_cards.py` — collapsed/expanded states
9. `input_bar.py` — input + textual-autocomplete wiring
10. `modals.py` — all four modals
11. Wire into `cli.py` entry points
12. Test all keyboard shortcuts
13. Test on macOS Terminal, iTerm2, basic SSH
```