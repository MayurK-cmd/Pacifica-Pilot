# PacificaPilot — CLI Commands Reference

These commands work identically whether typed into the local terminal REPL (`pacifica chat`) or sent via Telegram once remote mode is enabled — both are front doors into the same Chat Agent command handler. No command logic should be duplicated between the two.

## Top-level shell commands (run before/outside the REPL)

| Command | Description |
|---|---|
| `pacifica start` | Launches both the Loop Agent and Chat Agent (REPL + Telegram if enabled) in one process/session. |
| `pacifica init` | First-run setup wizard: collects Pacifica public/private key, prompts for at least one AI provider key, sets default mode (testnet), writes initial `config.json` + secrets file. |
| `pacifica chat` | Starts only the Chat Agent REPL (no autonomous loop), for users who just want to ask/trade manually. |

## In-session `/commands`

| Command | Description |
|---|---|
| `/config` | View current config; edit symbols, loop interval, max position, min confidence, SL/TP, risk profile. |
| `/apikey` | Add, update, or remove AI provider keys (Anthropic, OpenAI, Google, OpenRouter) and Pacifica keys. |
| `/mode` | Switch between `testnet` and `mainnet`. Switching to mainnet triggers an explicit, emphatic confirmation step before taking effect. |
| `/status` | Shows whether the Loop Agent is running, current mode, dry-run state, and a summary of the last decision per symbol. |
| `/positions` | Lists currently open positions with unrealized PnL. |
| `/history` | Recent trade and decision history (pulled from local SQLite). |
| `/pause` | Stops the Loop Agent without exiting the CLI session (Chat Agent stays available). |
| `/resume` | Restarts the Loop Agent after a pause. |
| `/remote` | Enable/disable Telegram remote mode; handles the one-time Telegram chat ID pairing step. |
| `/help` | Lists all available commands. |

## Natural-language trade requests (Chat Agent only)

Examples a user might type or message, handled via tool-calling into the shared trading core:

- "close my BTC position"
- "what's my current PnL"
- "why did you go short on ETH earlier"
- "switch to aggressive risk for the next hour"
- "long 0.5 BTC"

**Rule:** any natural-language request that would place, modify, or close a real order must trigger a confirmation prompt (e.g. "Confirm: LONG 0.5 BTC at ~$X, SL Y%, TP Z% — reply yes to confirm") before execution. This applies in both testnet and mainnet mode. The Loop Agent never needs this since it operates autonomously within configured guardrails — confirmation is specific to human/chat-triggered actions.

## Telegram-specific notes

- First-time pairing: `/remote` in the local terminal generates a one-time code; user sends it to the bot once to bind their Telegram chat ID to this local instance. Only that chat ID can issue commands or trades afterward.
- All `/commands` and natural-language trade flows above work identically over Telegram.
- Push notifications (trade executed, SL/TP hit, agent paused/resumed/errored) should be sent proactively to the paired chat ID, not just in response to a query.