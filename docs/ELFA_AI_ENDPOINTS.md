> **Deprecated (Dec 2026):** Elfa AI was removed from PacificaPilot. Sentiment now comes from CoinGecko (see `pacificapilot/sentiment.py`) — this document is retained for historical reference only.

# API Endpoints

Keyed Elfa REST API endpoints (x-elfa-api-key auth), grouped by resource.

## Account

Account-level data: smart engagement stats for any X/Twitter handle.

- [Smart stats of accounts](/api/rest/get-account-smart-stats-v-2.md) — This experimental endpoint is under active development and its behavior may change without notice.

## Aggregations

Aggregated trend endpoints: trending tokens and trending contract addresses across Twitter and Telegram.

- [Trending tokens](/api/rest/get-trending-tokens-v-2.md) — This experimental endpoint is under active development and its behavior may change without notice.
- [Trending contract addresses on Twitter](/api/rest/get-trending-c-as-twitter-v-2.md) — Get trending contract addresses mentioned on Twitter/X. Returns contract addresses with mention counts.
- [Trending contract addresses on Telegram](/api/rest/get-trending-c-as-telegram-v-2.md) — Get trending contract addresses mentioned on Telegram. Returns contract addresses with mention counts.

## Data

Core data endpoints: keyword/top mentions, event summaries, token news, and trending narratives.

- [Top mentions](/api/rest/get-top-mentions-v-2.md) — Returns the most significant mentions for a given ticker symbol, ranked by
- [Multi keyword mentions search](/api/rest/get-keyword-mentions-v-2.md) — Search mentions by keywords OR account name within a time period. Either
- [Event summary from keyword mentions (5 credits total)](/api/rest/get-event-summary-v-2.md) — Generate event summaries based on keyword mentions within a time period.
- [Trending narratives (5 credits total)](/api/rest/get-trending-narratives-v-2.md) — Get trending narratives based on Twitter mentions analysis.
- [Token news mentions](/api/rest/get-token-news-v-2.md) — Retrieve token-related news mentions.

## Chat

Conversational AI chat endpoint over Elfa data.

- [AI chat](/api/rest/chat-v-2.md) — Send a message to the Elfa AI and receive a complete response.

## System

Meta endpoints: health check and API key status.

- [Health check endpoint](/api/rest/ping-v-2.md) — Simple health check to verify API availability
- [API key status](/api/rest/get-api-key-status-v-2.md) — Retrieve the current status and usage of your API key

## Auto

Conditional query builder and runner: create, validate, poll, and stream EQL queries, and manage LLM sessions. (Beta)

**Required Sequence (Enforced)**
1. `POST /v2/auto/queries/validate`
2. `POST /v2/auto/queries`
3. `POST /v2/auto/queries/{queryId}/cancel` (only while status is `active`)
4. `DELETE /v2/auto/queries/{queryId}` (only after status is terminal: `triggered`, `expired`, `cancelled`, `failed`)

If actions include `market_order` or `limit_order`, preflight `GET /v2/auto/exchanges` before create.

**Intent Routing (Strict)**

| User intent | Required source | Required fields |
| --- | --- | --- |
| Account-anchored post intent (`@user posted ...`) | `source: "tweet"` | `args.username` (no `@`), `args.text`, `args.minConfidence` (start at `80`) |
| World event intent (`ETF approved`, exploit, sanctions) | `source: "news"` | `args.text`, `args.minConfidence` (start at `80`) |
| Fuzzy world-state predicate not naturally post/event matching | `source: "llm"` | `method: "athena_condition"`, `args.query`, `args.period` (`>= 1h`) |

- [Builder Chat](/api/rest/auto-chat-v-2.md) — Ask the AI to help you build an EQL query.
- [Validate Symbol](/api/rest/auto-validate-symbol-v-2.md) — Check whether a symbol is supported on the given exchange.
- [Validate Query](/api/rest/auto-validate-query-v-2.md) — Validate EQL syntax and get a cost estimate without creating a query.
- [Create Query](/api/rest/auto-create-query-v-2.md) — Create and activate a conditional query.
- [List Queries](/api/rest/auto-list-queries-v-2.md) — List Auto queries for the authenticated API-key user.
- [Poll Query](/api/rest/auto-poll-query-v-2.md) — Check query status and execution results.
- [Delete Query](/api/rest/auto-delete-query-v-2.md) — Delete a terminal query.
- [Stream Notifications](/api/rest/auto-stream-query-v-2.md) — Stream query notifications via Server-Sent Events (SSE).
- [Cancel Query](/api/rest/auto-cancel-query-v-2.md) — Cancel an active query.
- [List LLM Sessions](/api/rest/auto-list-sessions-v-2.md) — List LLM output sessions for a query.
- [LLM Session Details](/api/rest/auto-get-session-v-2.md) — Get full LLM analysis output for a specific session.
- [List Query Drafts](/api/rest/auto-list-query-drafts-v-2.md) — List editable query drafts.
- [Upsert Query Draft](/api/rest/auto-upsert-query-draft-v-2.md) — Create or update a query draft.
- [Get Query Draft](/api/rest/auto-get-query-draft-v-2.md) — Get a specific query draft (legacy; prefer GET /queries/{queryId} which resolves query or draft).
- [Delete Query Draft](/api/rest/auto-delete-query-draft-v-2.md) — Delete a query draft.
- [Validate Query Draft](/api/rest/auto-validate-query-draft-v-2.md) — Validate a stored query draft without converting it.
- [Convert Query Draft](/api/rest/auto-convert-query-draft-v-2.md) — Convert a draft into an active query.
- [List Executions](/api/rest/auto-list-executions-v-2.md) — List execution records.
- [Get Execution](/api/rest/auto-get-execution-v-2.md) — Get a single execution record.
- [List Exchanges](/api/rest/auto-list-exchanges-v-2.md) — List connected exchanges.
- [Connect Exchange](/api/rest/auto-connect-exchange-v-2.md) — Connect an exchange integration.
- [Disconnect Exchange](/api/rest/auto-disconnect-exchange-v-2.md) — Disconnect an exchange integration.

## Trade

Direct, synchronous trading for your linked (Privy) account — place and manage orders immediately, distinct from Auto's conditional queries. (Beta)

**Venues:** `hyperliquid`, `gmx`.

**Auth:** `x-elfa-api-key` (linked to a Privy account; enable Auto in the dev portal). Writes (place / cancel / modify / close / tpsl) additionally require HMAC signing — send `x-elfa-timestamp` (unix seconds) and `x-elfa-signature` (hex HMAC-SHA256 over `timestamp + method + path + body`, where `path` is relative to the mount, e.g. `/orders`). Previews do not require HMAC.

**Credits:** `1` credit per executed order (place / close / tpsl). Previews, cancels, and modifies are free. Failed fills (non-2xx) are never billed.

**Idempotency:** not de-duplicated server-side. Send a per-request UUID in `x-correlation-id` (recommended, tracing) and avoid duplicate submissions; on a `502` timeout the order may still have landed — reconcile before retrying.

- [Place Order](/api/rest/trade-place-order-v-2.md) — Place a market or limit order on a perp venue for your linked account.
- [Preview Order](/api/rest/trade-preview-order-v-2.md) — Preview (dry-run) a market or limit order without placing it.
- [Cancel Order](/api/rest/trade-cancel-order-v-2.md) — Cancel a resting order.
- [Modify Order](/api/rest/trade-modify-order-v-2.md) — Modify a resting order (size, price, or trigger price).
- [Close Position](/api/rest/trade-close-position-v-2.md) — Close an open position (fully or partially).
- [Preview Close Position](/api/rest/trade-preview-close-position-v-2.md) — Preview (dry-run) a position close without executing it.
- [Set Position TP/SL](/api/rest/trade-set-position-tpsl-v-2.md) — Set take-profit / stop-loss triggers on an open position.
- [Preview Set Position TP/SL](/api/rest/trade-preview-position-tpsl-v-2.md) — Preview (dry-run) a TP/SL update without executing it.