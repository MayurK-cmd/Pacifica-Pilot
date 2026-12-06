# PacificaPilot — Supermemory Integration Spec

## Why This Exists

The Chat Agent currently has zero memory between sessions. Every restart it
forgets every past trade, every user preference, every market observation the
Loop Agent has made. This causes hallucination, repetitive questions, and
responses that ignore obvious context ("what happened last time I traded ETH"
returns nothing useful because it can't reason over raw SQLite rows).

Supermemory fixes this by giving both agents a persistent, searchable memory
layer that survives restarts and accumulates knowledge over time.

---

## What Supermemory Is (Simple Version)

Supermemory is a memory engine that sits between your AI and its conversations.
It stores facts and observations as memories, builds a user profile from them
over time, and injects the right context into each new session automatically.

Three operations matter for PacificaPilot:

| Operation | What it does | When PacificaPilot uses it |
|-----------|-------------|---------------------------|
| `memory` | Save a fact or observation | After every trade, decision, user preference change |
| `recall` | Search memories by natural language query | Before Chat Agent responds to any question |
| `context` | Inject full user profile + recent activity into system prompt | At the start of every Chat Agent session |

It is NOT a database replacement. SQLite still holds the raw trade/decision
log. Supermemory holds the *interpreted*, *searchable*, *agent-readable*
layer on top — the difference between "here are 500 rows" and "here's what
you've learned from those 500 rows."

---

## MCP Connection

Supermemory exposes an MCP server. Connect it in Claude Code during
development so it can reference memory architecture while building:

```json
{
  "mcpServers": {
    "supermemory": {
      "url": "https://mcp.supermemory.ai/mcp",
      "headers": {
        "Authorization": "Bearer sm_your_api_key_here"
      }
    }
  }
}
```

For the hackathon (localhost:6767 / local mode), run Supermemory locally:

```bash
pip install supermemory
# or
npm install supermemory
```

Get API key at: https://app.supermemory.ai

Add to `~/.pacificapilot/secrets.env`:
```
SUPERMEMORY_API_KEY=sm_...
```

---

## Memory Architecture — What Gets Stored

Use container tags (Supermemory's project scoping) to separate memory types
so recall queries don't mix trading decisions with user preferences:

| Container Tag | What's stored | Written by | Read by |
|---------------|--------------|------------|---------|
| `decisions` | AI decision reasoning, confidence, outcome per trade | Loop Agent | Chat Agent |
| `patterns` | Market observations the agent has noticed over time | Loop Agent | Loop Agent + Chat Agent |
| `preferences` | User config changes, stated preferences, risk tolerance | Chat Agent | Chat Agent |
| `performance` | Periodic summaries: win rate, best/worst symbols, drawdown periods | Loop Agent (daily) | Chat Agent |
| `errors` | Failures, API errors, fallback activations, why a trade was skipped | Both agents | Both agents |

---

## Integration Points — Where to Add Memory Calls

### Loop Agent (`agents/loop.py`)

**After every decision (LONG / SHORT / HOLD):**
```python
# Write decision memory
memory_client.add(
    content=f"Decision: {direction} {symbol} confidence={confidence:.0%}. "
            f"Reasoning: {reasoning}. RSI={rsi_1h}, funding={funding_rate}",
    container_tag="decisions"
)
```

**After position close (SL/TP hit or manual):**
```python
# Write outcome memory — this is what makes future decisions smarter
memory_client.add(
    content=f"Trade closed: {direction} {symbol} PnL={pnl_usdc:+.2f} USDC "
            f"({'win' if pnl_usdc > 0 else 'loss'}). "
            f"Entry={entry_price}, Exit={exit_price}, "
            f"Duration={duration_minutes}min",
    container_tag="decisions"
)
```

**After each cycle, if a notable market pattern is observed:**
```python
# Only write if something actually worth noting happened
# e.g. funding spike, basis divergence, RSI extreme
memory_client.add(
    content=f"Pattern observed {symbol}: {observation}",
    container_tag="patterns"
)
```

**Daily summary (write once per day, not every cycle):**
```python
memory_client.add(
    content=f"Daily summary {date}: {trades_today} trades, "
            f"PnL={daily_pnl:+.2f} USDC, win_rate={win_rate:.0%}. "
            f"Best: {best_symbol}, Worst: {worst_symbol}",
    container_tag="performance"
)
```

### Chat Agent (`agents/chat.py`)

**At session start — inject memory context into system prompt:**
```python
# Pull context before building the system prompt
context = memory_client.context(include_profile=True)

system_prompt = f"""You are PacificaPilot's Chat Agent...

--- MEMORY CONTEXT ---
{context}
--- END MEMORY CONTEXT ---

Use this context to give informed answers. If the user asks about past
trades or patterns, recall from memory before answering.
"""
```

**Before answering any question about history/performance:**
```python
# Semantic search — much better than raw SQLite for natural language
memories = memory_client.recall(
    query=user_message,
    container_tag="decisions",
    limit=5
)
# Inject into the prompt alongside the user's question
```

**After user changes a preference or states something worth remembering:**
```python
# Examples: "I don't want to trade on weekends",
# "always confirm before positions over $200",
# "I prefer Claude over GPT for trading decisions"
memory_client.add(
    content=f"User preference: {extracted_preference}",
    container_tag="preferences"
)
```

---

## What This Fixes (Current Known Issues)

| Current Problem | How Supermemory Fixes It |
|----------------|--------------------------|
| Chat Agent hallucinates past trades | Recalls actual decisions from memory before responding |
| Chat Agent asks for context it should already know | Session start context injection gives it the full picture |
| "Why did you do that trade last Tuesday" returns nothing useful | Semantic recall over decisions container finds it naturally |
| Agent ignores user preferences set in previous sessions | Preferences container persists across restarts |
| Loop Agent makes same mistake repeatedly | Outcome memories + pattern memories feed back into decisions |
| Every session starts completely blank | `context` call injects profile + recent activity automatically |

---

## Python Client — Simple Wrapper to Build

Create `pacificapilot/memory/client.py`:

```python
from supermemory import Supermemory
import os

class PilotMemory:
    def __init__(self):
        api_key = os.getenv("SUPERMEMORY_API_KEY")
        if not api_key:
            # Memory is optional — agent works without it, just less smart
            self.enabled = False
            return
        self.client = Supermemory(api_key=api_key)
        self.enabled = True

    def add(self, content: str, container_tag: str):
        if not self.enabled:
            return
        try:
            self.client.memories.add(
                content=content,
                containerTags=[container_tag]
            )
        except Exception:
            pass  # Memory failure should never block trading

    def recall(self, query: str, container_tag: str = None, limit: int = 5):
        if not self.enabled:
            return []
        try:
            results = self.client.memories.search(
                q=query,
                containerTags=[container_tag] if container_tag else None,
                limit=limit
            )
            return [r.content for r in results.results]
        except Exception:
            return []

    def context(self, include_profile: bool = True) -> str:
        if not self.enabled:
            return ""
        try:
            return self.client.memories.context(
                includeProfile=include_profile
            )
        except Exception:
            return ""
```

Key design decision: **memory failure never blocks trading.** Every call is
wrapped in try/except and the agent continues normally if Supermemory is
unavailable, unset, or errors. It's an enhancement layer, not a dependency.

---

## Setup Flow Change (`pacifica init`)

Add one optional step at the end of the init wizard:

```
[Optional] Supermemory API key (gives the Chat Agent persistent memory
across sessions — get a free key at app.supermemory.ai):
> sk_...  (or press Enter to skip)
```

If provided: write to `secrets.env` as `SUPERMEMORY_API_KEY`.
If skipped: agent works fine, just without memory persistence.

---

## Hackathon Submission Notes (localhost:6767)

The Supermemory hackathon (July 9-13) specifically wants projects built on
Supermemory local. For submission:

- Run Supermemory locally instead of the cloud API
- The `SUPERMEMORY_API_KEY` still authenticates to their API even in local mode
- Demo angle: "An AI trading agent that learns from its own trade history and
  remembers user preferences across sessions — powered by Supermemory local"
- The memory layer is genuinely additive here, not a forced integration —
  the hallucination/context problem is real and Supermemory directly solves it

Submission requirements: project URL, GitHub repo, show what you built in
their Discord. Your Vercel frontend + GitHub repo already satisfies this.
The Supermemory integration is one new module (`memory/client.py`) plus
memory write/recall calls in the agents — scoped tightly enough to ship
in 5 days alongside your existing build.