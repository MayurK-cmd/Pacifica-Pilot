# PacificaPilot — CLI Rebuild Spec

## 1. What this project is becoming

PacificaPilot is pivoting from a local web app (React + Express + MongoDB + Privy) into a **terminal-native, BYOK, non-custodial trading agent** for Pacifica Perpetual Futures, distributed as a Python CLI tool (`pip install` / `pipx install`).

The frontend (React/Vite) is **demoted to a marketing + setup-guide site only** — it no longer renders a live dashboard, holds auth, or talks to a backend. It's just static pages explaining the product and walking a user through CLI installation. No Privy, no Express, no MongoDB Atlas.

All trading, AI reasoning, key handling, and state now live entirely inside the CLI tool running on the user's machine (or a VM they control, for remote/Telegram mode).

---

## 2. Core principles (do not violate these)

1. **Non-custodial, always.** The Pacifica private key and any AI provider keys are read from local config/env on the user's machine and never transmitted to any server we control. There is no backend of ours in the trading path anymore.
2. **One trading core, two front doors.** All order placement, position fetching, risk checks, and config mutation live in a single shared module. The Loop Agent and Chat Agent both call into it — neither duplicates trading logic.
3. **Testnet first.** Default mode is `testnet`. Mainnet requires explicit `/mode mainnet` + a loud confirmation. Same code path for both — only base URLs, loaded keys, and the mainnet confirmation gate differ.
4. **Confirm before chat-triggered trades.** The autonomous Loop Agent trades silently within configured guardrails (max position, min confidence, dry run). The Chat Agent (terminal REPL or Telegram) must always show a confirmation prompt before placing any real order triggered by a human message or model tool-call.
5. **Local-first storage, zero setup.** No database server, no cloud account required to run. Config is a human-readable JSON file; trades/positions/decisions live in a local SQLite file (built into Python's stdlib — no install step for the user).

---

## 3. Two agents, one core

### Loop Agent (autonomous)
- Runs on an interval (default 300s) per configured symbol.
- Pipeline: fetch market data (Pacifica + CoinGecko fallback) → fetch CoinGecko community sentiment → build prompt → call BYOK AI provider → parse decision (direction, confidence, size%, reasoning) → if confidence ≥ threshold and no open position, place order via trading core → track trailing SL/TP → log decision + trade to SQLite → fire on-chain memo log (devnet) of decision hash.
- No human confirmation needed; behavior is fully bounded by config guardrails (dry run default ON, max position cap, min confidence gate).

### Chat Agent (interactive)
- Two front doors, same handler: local terminal REPL (`pacifica chat`) and Telegram bot (when remote mode enabled).
- Understands natural language ("close my BTC position", "what's my PnL", "switch to aggressive risk") via tool-calling against the same trading core functions the Loop Agent uses.
- Also handles all `/commands` (see CLI_COMMANDS.md).
- **Any action that places, modifies, or closes a real order must show a confirmation step** ("Confirm: LONG 0.5 BTC at ~$X, SL Y%, TP Z% — reply yes") and wait for explicit user confirmation before executing. This applies in both testnet and mainnet mode, though mainnet should have an additional, more emphatic warning.

### Running both with one command
`pacifica start` launches both agents in a single process using `asyncio` (or threads), so the user sees one terminal session. The two agents should be supervised independently — if the Loop Agent errors and restarts, it must not kill the Chat Agent's REPL/Telegram listener, and vice versa.

---

## 4. BYOK — AI providers

Support exactly four provider types, no more for now:
- Anthropic (direct)
- OpenAI (direct)
- Google Gemini (direct)
- OpenRouter (catch-all / default recommendation, since it proxies most models through one API shape)

Keys are entered via `/apikey` and stored locally (see storage section). The user picks which provider/model the Loop Agent and Chat Agent use independently if desired (e.g., a cheaper model for the loop, a stronger one for chat).

Add a basic cost/rate guardrail: since this is BYOK, a runaway loop hammering a paid model every cycle across multiple symbols is a real bill risk. Consider a configurable max-calls-per-hour or a simple running cost estimator logged to the user.

---

## 5. Local storage — no DB server

Drop MongoDB Atlas entirely. Use two local files, both created automatically on first run, no setup step:

### `config.json` (human-edited, low write frequency)
Holds: symbols list, loop interval, max position USDC, min confidence, stop loss %, take profit %, risk profile (conservative/balanced/aggressive), mode (testnet/mainnet), dry run flag, CoinGecko fallback toggle, remote mode toggle, allowed Telegram chat ID(s), which AI provider/model each agent uses.

This file is safe to hand-edit and should be human-readable. `/config` command reads and writes it.

### `pacificapilot.db` (SQLite, stdlib `sqlite3`, no install needed)
Holds: trade history, open positions state, AI decision log (with reasoning text + confidence + outcome), on-chain memo tx signatures linked to each decision.

Use SQLite here (not JSON) specifically because the Loop Agent and Chat Agent are two processes/tasks that may write concurrently (e.g., loop logs a trade at the same moment chat agent closes a position) — SQLite handles concurrent writes safely; raw JSON read-modify-write does not without custom locking.

### Secrets (Pacifica keys + AI provider keys)
Store separately from `config.json`, ideally in a restricted-permission file (e.g. `~/.pacificapilot/secrets.env` or OS keychain if you want to go further) rather than inline in the main config, so users don't accidentally commit/share keys when sharing their config for debugging.

---

## 6. On-chain logging (Solana, devnet first)

After each Loop Agent decision (and after any Chat Agent-confirmed trade), write a small transaction using the **SPL Memo program** containing a hash (not the full text) of the decision payload: symbol, direction, confidence, timestamp, and a SHA-256 hash of the full reasoning text (the full text itself stays in SQLite).

- Default cluster: **devnet** (free, fast, no real funds at risk) — this is independent of whether Pacifica trading is on testnet or mainnet.
- Signed with the same Solana keypair the agent already holds locally.
- Store the resulting tx signature in SQLite next to the decision record, so users/judges can verify "this AI decision was made at this time, here's the proof" without needing to trust the local log alone.
- Leave a `--memo-cluster mainnet` config option for later, off by default.

---

## 7. Remote mode (Telegram)

Remote mode means the CLI process keeps running unattended (on the user's own machine left on, or a small VM/server they control) so the Telegram bot and Loop Agent stay alive when the terminal isn't actively open.

- Telegram bot is just another front door into the Chat Agent's command handler — same `/commands`, same confirmation-before-trade rule, no duplicated logic.
- On setup, bind a specific Telegram chat ID to the local instance (one-time pairing step) so random users can't message the bot and trigger trades.
- This is purely a deployment/runtime concern (where the process lives), not a new architecture — no backend server of ours is introduced.

---

## 8. Pacifica integration (unchanged)

Markets stay as-is (e.g. BTC, ETH on `test-app.pacifica.fi/trade/...`). `/mode` only changes:
- API base URL (testnet vs mainnet endpoint)
- which keys are loaded
- whether the mainnet confirmation gate is active

It does **not** fork the trading logic into separate code paths.

---

## 9. Packaging

Ship as a proper Python package first:
- `pyproject.toml` with a console entry point so `pacifica` becomes a real terminal command after install.
- Install via `pip install pacificapilot` or, better for CLI tools, `pipx install pacificapilot` (auto-isolates dependencies, avoids polluting user's global Python env).
- npm/Node packaging is explicitly **out of scope for now** — revisit only if there's real demand, since the codebase is Python end-to-end and a JS port would mean rewriting Solana signing, market fetches, and AI calls from scratch.

---

## 10. What gets removed from the current repo

- `frontend/` keeps only marketing/landing + setup guide pages; remove Privy auth, Dashboard.jsx, Onboarding.jsx, tabs/ (Portfolio, Config, Decisions, Logs), and all calls to a backend API.
- `backend/` (Express, Mongoose, JWT, AES key storage for multi-user) is removed entirely — no server in the trading path.
- MongoDB Atlas dependency is removed entirely.
- Replace with: `cli/` (or rename `agent/` → the whole package), containing the Loop Agent, Chat Agent, shared trading core, local storage (config.json + SQLite), provider adapters (Anthropic/OpenAI/Google/OpenRouter), Telegram bot module, and on-chain memo logging module.

---

## 11. Dev-time tool: Pacifica docs MCP (for Claude Code, not shipped in the product)

Pacifica's GitBook docs site exposes a **read-only documentation MCP server** at:

```
https://pacifica.gitbook.io/docs/~gitbook/mcp
```

This is GitBook's generic "docs as MCP" feature, auto-enabled for published GitBook sites — it lets an MCP-aware client search and retrieve exact pages from Pacifica's live docs (endpoints, params, auth scheme, request/response shapes) instead of relying on training data or a scraped copy. It is **not** a trading or market-data MCP — it can't place orders or fetch live prices, it only serves the documentation content itself.

Use case here: add this as an MCP server in Claude Code's settings while building the trading core and Pacifica API client modules, so Claude Code can pull the authoritative, current endpoint definitions (`/order/create_market`, `/info/prices`, `/position`, `/balance`, signature/auth requirements, etc.) directly from the source instead of guessing from this spec or the old README. This is a build-time aid only — it has no role in the shipped CLI package and should not be added as a runtime dependency or referenced in user-facing setup docs.

To connect it in Claude Code: add the MCP server URL above in Claude Code's MCP settings (transport is `sse`/streamable HTTP per GitBook's spec — Claude Code supports MCP discovery and OAuth automatically if the site requires it, though Pacifica's public docs should not).

---

## 12. Build order suggestion for Claude Code

1. Shared trading core module (market data fetch, order execution, position state, risk checks) — pure functions, no agent-specific logic.
2. Local storage layer (config.json read/write, SQLite schema + helpers).
3. BYOK provider adapter layer (one interface, four implementations).
4. Loop Agent using the core + storage + provider layer.
5. Chat Agent (terminal REPL) with `/commands` and confirmation flow, reusing the same core.
6. On-chain memo logging hook, called from both agents after a decision/trade.
7. Telegram bot as a second front door into the Chat Agent's command handler.
8. `pacifica start` orchestration (run Loop + Chat concurrently, independent supervision).
9. Packaging (`pyproject.toml`, entry point, pip/pipx publish).
10. Strip down `frontend/` to static marketing + setup guide only.