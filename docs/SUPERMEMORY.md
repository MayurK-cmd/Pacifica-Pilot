# Claude Code Prompt 1 — Supermemory Integration

---

Read the full codebase first, then read these docs in order:
1. README.md
2. docs/PACIFICAPILOT_SPEC.md
3. docs/SUPERMEMORY_SPEC.md

We are adding a persistent memory layer using Supermemory. The Chat Agent
currently loses all context between sessions and hallucinates past trades
because it has zero memory. This is the fix.

RULES — read these before touching any file:

1. Memory failure must NEVER block trading or crash the agent. Every single
   Supermemory call must be wrapped in try/except. If the call errors, log
   it silently and continue. Trading is the priority, memory is the layer.

2. Do not touch trading core, order execution, risk, or market data code.
   This is additive only — new module + write/recall hooks in two agent files.

3. SUPERMEMORY_API_KEY is optional. If missing from secrets.env, set
   self.enabled = False and return empty/None from all methods silently.
   Never raise an error or print a warning on every loop cycle if it's unset.

4. Use container tags to scope memory types — do not mix trade decisions
   with user preferences in the same container. They need separate recall.

5. pip install supermemory before writing any code. Verify the import works.

---

STEP 1 — Install and create the memory client

pip install supermemory and add it to pyproject.toml optional dependencies.

Create pacificapilot/memory/__init__.py (empty, just makes it a package).

Create pacificapilot/memory/client.py with a PilotMemory class:

  __init__:
    - Read SUPERMEMORY_API_KEY from secrets.env via the existing secrets
      loading mechanism (however the rest of the codebase reads secrets)
    - If key present: initialise Supermemory client, set self.enabled = True
    - If key missing: set self.enabled = False, do not raise

  add(self, content: str, container_tag: str) -> None:
    - If not enabled: return immediately
    - Call supermemory client to store memory with container tag
    - Wrap entire call in try/except, log error if it fails, never raise

  recall(self, query: str, container_tag: str = None, limit: int = 5)
         -> list[str]:
    - If not enabled: return []
    - Search memories by query, optionally filtered by container tag
    - Return list of content strings (not raw API objects)
    - Wrap in try/except, return [] on error

  context(self, include_profile: bool = True) -> str:
    - If not enabled: return ""
    - Return Supermemory context string for system prompt injection
    - Wrap in try/except, return "" on error

Container tags to use (these are the only four — do not invent others):
  "decisions"   — AI trade decisions and outcomes
  "patterns"    — Market observations
  "preferences" — User stated preferences and config changes
  "performance" — Daily/periodic performance summaries

Confirm Step 1 works: import PilotMemory, instantiate it with a real
SUPERMEMORY_API_KEY in secrets.env, call add() with a test string,
verify it appears in the Supermemory dashboard before continuing.

---

STEP 2 — Loop Agent memory writes (agents/loop.py)

Do NOT restructure the loop. Add memory.add() calls at these exact points:

After every AI decision is returned and parsed:
  memory.add(
    f"Decision: {direction} {symbol} confidence={confidence:.0%}. "
    f"Reasoning: {reasoning[:200]}. "
    f"Signals: RSI_1h={rsi_1h}, RSI_5m={rsi_5m}, funding={funding_rate}",
    container_tag="decisions"
  )

After every position close (SL hit, TP hit, or manual close):
  memory.add(
    f"Trade closed: {direction} {symbol} "
    f"PnL={pnl_usdc:+.2f} USDC ({'win' if pnl_usdc > 0 else 'loss'}). "
    f"Entry={entry_price}, Exit={exit_price}, Duration={duration_min}min",
    container_tag="decisions"
  )

After each cycle where a notable condition is detected (only write if at
least one of these is true — do not write a pattern memory every cycle):
  - RSI_1h < 30 or > 70
  - funding_rate absolute value > 0.001
  - basis_spread > 2%
  memory.add(
    f"Pattern: {symbol} {condition_description} at {timestamp}",
    container_tag="patterns"
  )

Once per day (track last_daily_summary_date in config.json, write only
if today's date != last saved date, then update the date):
  memory.add(
    f"Daily summary {date}: {trade_count} trades, "
    f"PnL={daily_pnl:+.2f} USDC, win_rate={win_rate:.0%}. "
    f"Symbols: {symbol_summary}",
    container_tag="performance"
  )

When the Loop Agent skips a trade (confidence below threshold or dry run
blocks it), also write to decisions so the agent knows what it chose NOT
to do:
  memory.add(
    f"HOLD {symbol}: confidence={confidence:.0%} below threshold "
    f"or dry_run=True. Reasoning: {reasoning[:100]}",
    container_tag="decisions"
  )

---

STEP 3 — Chat Agent memory reads and writes (agents/chat.py)

At session start, before the system prompt is built:
  context_str = memory.context(include_profile=True)
  
  Add to system prompt between clear delimiters:
  "--- MEMORY CONTEXT ---\n{context_str}\n--- END MEMORY CONTEXT ---\n"
  "Use this context to give informed, specific answers about past trades,
  patterns, and user preferences. If you don't have a memory for something,
  say so — don't guess."

Before the AI call for any user message containing any of these words:
  ["last", "before", "history", "why", "what happened", "pattern",
   "remember", "previously", "did you", "when did", "best", "worst"]
  
  results = memory.recall(query=user_message, limit=5)
  if results:
    inject them above the user's message in the prompt:
    "Relevant memories:\n" + "\n".join(f"- {r}" for r in results)

After any user message that sets a config value (/config command was used),
states a preference, or contains phrases like "always", "never", "I want",
"I prefer", "don't trade", "remind me":
  memory.add(extracted_preference, container_tag="preferences")
  
  Extract the preference cleanly — do not store the full raw message,
  store a clean summary like "User prefers not to trade on weekends" or
  "User wants confirmation on all positions over $200 USDC".

---

STEP 4 — Error and fallback memory writes

In whatever module handles CoinGecko fallback activation:
  memory.add(
    f"CoinGecko fallback activated for {symbol} at {timestamp}. "
    f"Pacifica API returned {error_code}",
    container_tag="patterns"
  )

When any AI provider returns a malformed or unparseable response:
  memory.add(
    f"Provider error: {provider_name} returned malformed response "
    f"for {symbol} at {timestamp}",
    container_tag="patterns"
  )

---

STEP 5 — pacifica init wizard (setup.py)

Add ONE optional step at the very end of the existing wizard, after all
required fields have been collected and saved:

  Print:
  "\n[Optional] Supermemory API key"
  "Gives the Chat Agent persistent memory across sessions."
  "Get a free key at: https://app.supermemory.ai"
  "Press Enter to skip: "

  If user provides a key:
    Write SUPERMEMORY_API_KEY=<key> to secrets.env
    Print "✓ Memory enabled — the agent will learn from every session"
  
  If user presses Enter:
    Print "Memory disabled — you can enable it later with:"
    Print "  /apikey supermemory sm_..."

---

STEP 6 — /apikey command update (ui/repl_commands.py)

Add "supermemory" as a valid provider name in /apikey so users can do:
  /apikey supermemory sm_abc123...

This should:
  - Write SUPERMEMORY_API_KEY to secrets.env with chmod 600
  - Reinitialise the PilotMemory singleton so it picks up the new key
    without requiring a restart
  - Print "✓ Supermemory connected" with a quick test (call memory.recall
    with a dummy query to verify the key works before confirming)

---

STEP 7 — Tests (tests/unit/test_memory.py)

Write pytest tests covering:
  - PilotMemory with valid key (mock supermemory HTTP): add(), recall(),
    context() all return expected types
  - PilotMemory with missing key: enabled=False, add() returns None,
    recall() returns [], context() returns ""  — no exceptions raised
  - PilotMemory when API errors: all methods return empty/None, no raise
  - Loop Agent completes a full decision cycle when memory.add() raises
    an unexpected exception — trade must still execute correctly
  - Chat Agent system prompt contains the memory context delimiters
    when memory.context() returns a non-empty string
  - Chat Agent system prompt still works correctly when memory.context()
    returns "" (memory disabled or error)

Use pytest fixtures to mock the Supermemory HTTP calls — do not make real
API calls in unit tests.

---

After completing all 7 steps:
Run the full agent with pacifica start, set dry_run=True, let it run for
2 cycles, then open pacifica chat and ask "what happened in the last trade
decision". The Chat Agent should be able to answer from memory, not from
a raw SQLite query. If it can't, something in Step 3 isn't wired correctly.