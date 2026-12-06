# Claude Code Prompt 2 — CLI UI Redesign (Textual TUI)

Run this AFTER Prompt 1 (Supermemory) is complete and verified working.

---

Read the full codebase first, then read:
1. README.md
2. docs/CLI_UI_SPEC.md  ← primary reference for this task
3. docs/CLI_COMMANDS.md

We are replacing the current basic REPL with a proper TUI using Textual.
The current UI is a scrolling print-statement loop. The target is a
fixed 3-panel layout with slash autocomplete, live sidebar, fixed input
bar, and trade confirmation modals — similar to how opencode and Claude
Code feel in the terminal.

RULES before touching any file:

1. Do NOT rewrite command logic. All the existing /command handlers in
   ui/repl_commands.py stay exactly as they are. The new UI is a
   front-end rendering layer that calls the same handlers. If a command
   works today, it must still work identically after this change.

2. Do NOT touch agents/loop.py, agents/chat.py, core/trading.py, or
   any provider adapters. This is purely a UI replacement.

3. The status sidebar reads from in-memory state (a shared state object
   that the trading core and agents already update). It does NOT make
   new Pacifica API calls on every sidebar refresh. If a shared state
   object doesn't exist yet, create a lightweight one that the existing
   agents write to — but do not change how the agents themselves work.

4. pip install textual before writing any code. Verify import works.

5. Every Textual widget update must use Textual's reactive system or
   call_after_refresh() — never write to widgets from a background
   thread directly. This causes rendering corruption.

6. The TUI must degrade gracefully in terminals that don't support
   256 colors or mouse. It should still be usable (just less pretty)
   in a basic SSH session.

---

STEP 1 — Install Textual and scaffold the app structure

pip install textual and add to pyproject.toml dependencies.

Create pacificapilot/ui/tui/ directory:
  pacificapilot/ui/tui/__init__.py
  pacificapilot/ui/tui/app.py         ← main Textual App class
  pacificapilot/ui/tui/header.py      ← header bar widget
  pacificapilot/ui/tui/chat_panel.py  ← scrollable chat/output panel
  pacificapilot/ui/tui/sidebar.py     ← live status sidebar widget
  pacificapilot/ui/tui/input_bar.py   ← fixed bottom input bar
  pacificapilot/ui/tui/autocomplete.py ← slash command dropdown
  pacificapilot/ui/tui/modals.py      ← confirmation + provider modals
  pacificapilot/ui/tui/state.py       ← shared live state dataclass

Keep the old pacificapilot/ui/repl.py and repl_commands.py intact —
do not delete them until the new TUI is fully verified working. The
cli.py entry point should detect a --legacy flag to fall back to the
old REPL if needed during transition.

---

STEP 2 — Shared live state (ui/tui/state.py)

Create a PilotState dataclass (or simple class with reactive attributes)
that holds:
  - agent_running: bool
  - agent_paused: bool
  - next_cycle_seconds: int
  - open_positions: list[dict]  (symbol, direction, size, entry, pnl)
  - account_equity: float
  - account_available: float
  - account_margin: float
  - last_decisions: dict[str, dict]  (symbol -> {direction, confidence})
  - btc_price: float
  - eth_price: float
  - memory_enabled: bool
  - memory_count: int
  - mode: str  ("testnet" | "mainnet")
  - dry_run: bool
  - provider_name: str

This is a singleton. The Loop Agent and Chat Agent write to it after
each cycle. The sidebar reads from it on a 10-second timer.

The agents should already be doing most of this work — you're just
giving them a shared object to write their results into instead of
(or in addition to) SQLite/JSON.

---

STEP 3 — Layout (ui/tui/app.py)

Build the main PacificaPilotApp(App) class with this exact layout:

  compose() returns:
    Header()           ← top, fixed height ~2 rows
    Horizontal:
      ChatPanel()      ← left, takes ~65% of width, scrollable
      Sidebar()        ← right, takes ~35% of width, fixed, scrollable
    InputBar()         ← bottom, fixed height ~3 rows

The layout must:
  - Never let the input bar scroll off screen
  - Never let the header scroll off screen
  - Handle terminal resize without breaking (Textual handles this, just
    don't use hardcoded pixel dimensions — use percentage or fr units)
  - Default terminal size assumption: 120 columns x 40 rows minimum

---

STEP 4 — Header bar (ui/tui/header.py)

Static bar, updates every 30 seconds for prices.

Left side: "PacificaPilot v0.1.0"
Center: mode badge (green "TESTNET" or red "MAINNET"), dry run badge
        (green "DRY RUN: ON" or amber "DRY RUN: OFF"), provider name
Right side: "BTC $XX,XXX ▲" and "ETH $X,XXX ▼" with color based on
            direction (green up, red down vs last reading)

Price updates: set a Textual timer to call _refresh_prices() every 30s.
_refresh_prices() reads from PilotState (which the Loop Agent updates)
— do NOT make a new API call from the header widget itself.

---

STEP 5 — Chat panel (ui/tui/chat_panel.py)

Scrollable output area. Three message types, styled differently:

  USER message: right-aligned, dim color
    Format: "HH:MM:SS  you: {message}"

  AGENT message: left-aligned, teal/accent color for "pilot:" prefix
    Format: "HH:MM:SS  pilot: {message}"

  SYSTEM event: centered, italic, grey
    Format: "── {event} ──"
    Used for: trade executed, agent paused, cycle complete, errors

Methods to expose:
  add_user_message(text: str)
  add_agent_message(text: str)
  add_system_event(text: str)
  add_raw(renderable)  ← for Rich tables (command output)

Auto-scroll behavior:
  If the user has scrolled to the bottom (or hasn't scrolled up),
  auto-scroll on new message.
  If the user has scrolled up to read history, do NOT auto-scroll —
  they're reading something.

---

STEP 6 — Status sidebar (ui/tui/sidebar.py)

Reads from PilotState. Refreshes every 10 seconds via Textual timer.
Never makes API calls itself.

Sections separated by dim horizontal rules:

  Loop Agent
    ● RUNNING (green) / ⏸ PAUSED (amber) / ✗ STOPPED (red)
    Next cycle: Xm Xs  (countdown)

  Open Positions
    If none: "No open positions"
    If any: one row per position
    BTC  LONG   +$12.40  ▲   (green if positive, red if negative)
    ETH  SHORT  -$3.20   ▼

  Account
    Equity:     $X,XXX.XX
    Available:  $X,XXX.XX
    Margin:     $XXX.XX

  Last Decisions
    BTC: LONG   72% conf
    ETH: HOLD   48% conf
    (dim grey if decision is > 1 cycle old)

  Memory
    ● Connected  42 memories  (green, if Supermemory enabled)
    ○ Disabled               (grey, if no API key)

---

STEP 7 — Input bar (ui/tui/input_bar.py)

Fixed bottom bar. Always visible.

Contains:
  - A single-line Input widget with placeholder "Message or /command..."
  - Keyboard shortcut hint row below (dim):
    "[/] commands  [↑↓] history  [Ctrl+P] palette  [Ctrl+M] model"

Behavior:
  - On any keypress when input is empty and key is ↑/↓: navigate
    command history (in-memory list, max 100 entries)
  - On `/` as first character: show autocomplete dropdown (Step 8)
  - On Enter: submit message to Chat Agent handler, clear input,
    add user message to ChatPanel, add response to ChatPanel
  - On Shift+Enter: insert newline (multiline input)
  - On Ctrl+C or Ctrl+Q: trigger quit confirmation

---

STEP 8 — Slash autocomplete (ui/tui/autocomplete.py)

A Textual OptionList widget that appears above the input bar when the
user types `/` and disappears otherwise.

Commands to show in the autocomplete, with descriptions:

  /config      View or edit trading parameters
  /apikey      Manage AI provider and Pacifica keys
  /mode        Switch between testnet and mainnet
  /status      Show agent status and recent decisions
  /positions   List open positions with live PnL
  /account     Fetch account stats from Pacifica
  /history     Show recent trade history
  /performance Performance metrics (Sharpe, win rate, drawdown)
  /analytics   Monthly returns and per-symbol breakdown
  /backtest    Run backtest on historical data
  /portfolio   Portfolio risk metrics and correlation
  /pause       Pause the Loop Agent
  /resume      Resume the Loop Agent
  /remote      Enable or disable Telegram remote mode
  /help        Show all available commands
  /exit        Quit PacificaPilot

Filtering behavior:
  - Show all commands when only `/` is typed
  - Fuzzy filter as user types more (e.g. `/pos` shows `/positions`,
    `/portfolio`)
  - Arrow keys navigate the list
  - Enter selects the highlighted command, fills input bar with it,
    closes autocomplete, positions cursor after the command name
    so user can type arguments (e.g. `/backtest ` with cursor ready)
  - Esc closes autocomplete without selecting
  - If no commands match: show "No matching commands" in grey

---

STEP 9 — Trade confirmation modal (ui/tui/modals.py)

A Textual ModalScreen that replaces the current "type yes to confirm" flow.

TradeConfirmModal(ModalScreen):
  Shows a bordered box with:
    Title: "⚠  TRADE CONFIRMATION"
    Rows: Action, Size, Price, Stop Loss, Take Profit, Mode, Dry Run status
    Footer: "[Y] Confirm    [N] Cancel"

  Testnet mode: white/grey border
  Mainnet mode: red border, title changes to "⚠  LIVE MAINNET ORDER"

  Key bindings on the modal:
    Y or y → confirm → return True to caller
    N or n → cancel → return False to caller
    Esc    → cancel → return False to caller

The existing confirmation flow in agents/chat.py calls a function that
currently does input("Confirm? (yes/no): "). Replace that function call
to instead push the TradeConfirmModal and await its result. The rest
of the confirmation logic (what to do on yes/no) stays unchanged.

---

STEP 10 — Provider switcher modal (ui/tui/modals.py)

ProviderSwitchModal(ModalScreen):
  Shows a centered overlay listing configured providers.
  Radio-button style selection.
  Currently active provider is highlighted.
  Arrow keys navigate, Enter switches, Esc closes.

  After switch: update PilotState.provider_name, header refreshes,
  Chat Agent uses new provider on next message.

  Accessible via Ctrl+M from anywhere in the REPL.

---

STEP 11 — Wire everything together (cli.py / orchestrator.py)

Update pacifica start to:
  1. Start Loop Agent in background (asyncio task or thread — same as now)
  2. Start Telegram listener if configured (same as now)
  3. Launch PacificaPilotApp().run() for the TUI (this blocks until quit)
  4. On TUI quit: gracefully stop Loop Agent and Telegram listener

Update pacifica chat to:
  Launch PacificaPilotApp().run() without starting the Loop Agent.
  Sidebar shows "Loop Agent: ✗ STOPPED" in this mode.

Add --legacy flag to cli.py that falls back to the old repl.py if
someone has a terminal that can't run Textual (very old SSH setups).

---

STEP 11b — OpenClaw-inspired patterns (ui/tui/)

After the core layout is working, add these specific patterns from
CLI_UI_SPEC.md's "OpenClaw-Inspired Patterns" section:

Tool call cards:
- When Chat Agent executes a tool (place_order, get_balance, close_position
  etc.), render a collapsible ToolCard widget in the chat panel instead of
  raw text output
- Collapsed: one line showing tool name, args summary, status icon + result
- Expanded: full args dict and full result dict, formatted as a Rich table
- Ctrl+O toggles the most recently completed tool card
- While running: show spinner, stream partial updates into the card

Settings toggle panel:
- Ctrl+S opens a SettingsModal (Textual ModalScreen)
- Five toggles: Dry Run, Show tool output, Loop Agent, Memory, Verbose logs
- Dry Run and Loop Agent write through to config.json on toggle
- Dry Run OFF requires a confirmation step before applying
- All others are session-only (lost on restart)

Footer bar:
- Add a one-line Footer widget between ChatPanel and InputBar
- Shows: loop status, provider name, active symbols, dry run status, mode
- Updates reactively from PilotState — no separate timer needed

/loop command:
- Add /loop on and /loop off as aliases for /resume and /pause
- Register them in the autocomplete list with description
  "/loop on — resume Loop Agent  /loop off — pause Loop Agent"

Session history on startup:
- On app startup, query SQLite for last 50 decision/trade records
- Render them into the ChatPanel as dim historical messages before
  the live session starts
- Prepend with a system event: "── Previous session history ──"
- Do NOT block startup waiting for this — load it async after the
  UI is visible

Light/dark theme detection:
- Check PACIFICAPILOT_THEME env var first (light | dark)
- If not set, use Textual's built-in theme detection
- Default to dark if detection is inconclusive
- Apply the correct color palette from CLI_UI_SPEC.md accordingly

STEP 12 — Tests (tests/unit/test_tui.py)

Textual provides a testing harness (textual.testing). Use it to test:
  - App composes without errors (pilot_test = await app.run_async())
  - InputBar shows autocomplete when "/" is typed
  - Autocomplete filters correctly for partial input "/po" → /positions
  - Autocomplete clears on Esc
  - ChatPanel auto-scrolls when user is at bottom
  - ChatPanel does NOT auto-scroll when user has scrolled up
  - TradeConfirmModal returns True on Y keypress
  - TradeConfirmModal returns False on N keypress and Esc
  - Sidebar sections render without error when PilotState has no positions
  - Sidebar renders correctly with 2 open positions in PilotState
  - Header shows correct mode badge colors for testnet vs mainnet

---

FINAL CHECK after all steps:

Run pacifica start in a real terminal (not a unit test).
Verify:
  1. Header visible with prices, mode, provider
  2. Sidebar visible with agent state
  3. Input bar fixed at bottom, never scrolls away
  4. Type "/" — autocomplete appears immediately
  5. Type "/pos" — list filters to /positions and /portfolio only
  6. Press Enter on /positions — command runs, output appears in chat panel
  7. Type "what is my balance" — Chat Agent responds in chat panel
  8. If a trade confirmation is triggered — modal appears, Y/N work
  9. Ctrl+M — provider switcher modal appears
  10. Ctrl+Q — quit confirmation appears, does not exit immediately

Additional OpenClaw-pattern checks:
  11. Trigger a trade tool call via natural language — tool card appears
      in chat panel as collapsed card, Ctrl+O expands it
  12. Ctrl+S opens settings panel with 5 toggles visible
  13. Toggle Dry Run OFF in settings — confirmation prompt appears
  14. Footer bar visible between chat and input, updates when /pause called
  15. /loop off works identically to /pause
  16. On startup, previous session history loads into chat panel (dim)
  17. PACIFICAPILOT_THEME=light env var produces a light color scheme

If any of these 17 checks fail, fix before considering this done.