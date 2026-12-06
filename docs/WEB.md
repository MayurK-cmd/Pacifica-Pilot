# PacificaPilot Web Frontend

## Overview

Build a new **`/web` React + TypeScript frontend** for PacificaPilot.

The existing Python TUI remains the **interactive AI trading cockpit**.

The web frontend is a **visual trading intelligence and observability dashboard** — it shows what PacificaPilot is seeing, deciding, holding, and how it is performing.

**Do not replace, modify, or remove the existing TUI/app.**

---

# 1. Product Philosophy

The web frontend should feel like a **professional crypto trading intelligence terminal**, not a generic AI SaaS dashboard.

### Web = Observability + Intelligence

The web frontend should answer:

1. What is the market doing?
2. What assets are interesting?
3. What does PacificaPilot currently think?
4. Why does it have that bias?
5. What positions are currently open?
6. How has the agent performed?
7. What social/news signals are influencing the market?
8. What is the agent currently doing?

### TUI = Interaction

The existing TUI remains responsible for:

* AI interaction
* Natural-language commands
* Agent control
* Interactive terminal workflows
* Trading-agent interaction
* Detailed CLI experience

## Do NOT add to the web frontend

* AI chat
* Natural-language commands
* Browser terminal
* Start/stop agent controls
* Manual trade execution
* API-key management
* TUI controls
* Browser replacement for the TUI

The web frontend is primarily **read-only monitoring and intelligence** for MVP.

---

# 2. Project Structure

Create a new top-level application:

```text
/
├── app/              # Existing frontend/TUI-related application — DO NOT REPLACE
├── ...existing PacificaPilot files...
│
└── web/              # NEW PacificaPilot web frontend
```

The existing application must continue working independently.

Do not migrate the existing TUI into `/web`.

---

# 3. Technology Stack

Use:

* React
* TypeScript
* Vite
* Tailwind CSS
* shadcn/ui
* Lucide React
* Recharts
* React Router / TanStack Router
* TanStack Query for server-state/data fetching

Use **21st.dev components sparingly**.

Use them only where they materially improve the interface, such as:

* Application shell/navigation
* A polished metric component
* A high-quality data visualization/composition

Do not turn the UI into a collection of unrelated component-library demos.

---

# 4. Design Direction

## Visual Style

Light-first interface.

Use:

* White/off-white backgrounds
* Clean typography
* Thin borders
* Compact cards
* Dense but readable information
* Subtle gradients
* Small status indicators
* Professional financial-dashboard aesthetics
* Strong information hierarchy

Avoid:

* Generic AI SaaS appearance
* Excessive glassmorphism
* Huge hero sections
* Excessive rounded cards
* Neon overload
* Giant gradients
* Decorative illustrations
* Excessive animations

The product should feel like a **serious crypto trading terminal**.

---

# 5. Routes

Implement the following routes:

```text
/
├── Dashboard
│
├── /markets
│   └── Market scanner
│
├── /markets/:symbol
│   └── Asset intelligence
│
├── /portfolio
│   └── Account + trading performance
│
└── /agent
    └── PacificaPilot agent observability
```

---

# 6. Global Application Shell

Create:

```text
AppShell
├── Sidebar
├── Header
└── Main Content
```

### Sidebar

Navigation:

```text
PACIFICA PILOT

Dashboard
Markets
Portfolio
Agent
```

Keep navigation compact.

### Header

Display:

* PacificaPilot logo/name
* TESTNET / MAINNET indicator
* Agent status
* Last data refresh
* Wallet/account connection state

Do not expose private keys or secrets.

---

# 7. Data Architecture

There must be **NO mock data**.

Do not create:

```text
mock.ts
fake positions
fake prices
fake PnL
fake agent events
hardcoded demo market data
```

The UI must consume real backend/provider data.

When data is unavailable, show proper:

* Loading states
* Empty states
* Error states
* Retry actions
* "Data unavailable" states

Never silently replace missing API data with fake values.

---

# 8. Required APIs

V1 should use three primary data sources:

## 8.1 Pacifica

Pacifica is the primary trading/account data source.

Use it for:

* Account information
* Equity
* Balance
* Open positions
* Position size
* Entry price
* Mark price
* Unrealized PnL
* Realized PnL
* Leverage
* Funding
* Orders
* Trades
* Closed positions
* Perpetual market data
* Price data
* Other account/trading information exposed by Pacifica

Do not use CoinGecko for account/PnL/position information.

---

## 8.2 Social Intelligence (CoinGecko)

Use CoinGecko for social and narrative intelligence.

Use it for:

* Community sentiment (sentiment votes up/down percentage)
* Mention count (community votes)
* Trending score
* Social trends
* Sentiment where available
* Trending narratives (CoinGecko trending categories)
* Trending tokens
* Market narrative signals

Important:

Trending categories and social metrics should be presented accurately as social/news-source intelligence where applicable, rather than pretending they are a traditional newswire.

If a particular CoinGecko metric requires a paid tier (`COINGECKO_PRO`) and is unavailable, show an appropriate unavailable state instead of mocking it.

---

## 8.3 CoinGecko

Use CoinGecko for broad market context and asset metadata.

Use it for:

* Market cap
* FDV
* Circulating supply
* Total supply
* Asset metadata
* Market rankings
* Broad market comparison
* General market context

CoinGecko is **not** the source of truth for:

* Pacifica positions
* PnL
* Account equity
* Trading history
* Agent decisions

---

# 9. API Boundary

Do not expose provider API keys in the browser.

Recommended architecture:

```text
Browser
   │
   ▼
PacificaPilot Backend/API
   │
   ├── Pacifica
   └── CoinGecko
```

The frontend should consume typed backend endpoints.

Example:

```text
web/src/api/
├── pacifica.ts
└── coingecko.ts
```

or an equivalent API-service architecture.

Provider-specific secrets must remain server-side.

---

# 10. Pacifica Score

Pacifica Score is a **PacificaPilot-generated intelligence score**.

It should not be fetched from an external API.

Conceptually:

```text
Pacifica
    +
CoinGecko
    +
PacificaPilot analysis
        │
        ▼
Pacifica Score
```

Potential score factors:

* Technical
* Momentum
* Social
* News
* Funding
* Volume
* Market regime
* Risk

Example:

```text
PACIFICA SCORE

72 / 100

Technical       +24
Social          +19
News            +14
Funding          +8
Momentum         +7
Risk            -10
```

The exact scoring model should remain owned by PacificaPilot.

---

# 11. Dashboard `/`

The dashboard is the primary landing page.

It should immediately communicate:

* Account health
* Open positions
* PnL
* Current market conditions
* Pacifica Score
* AI directional bias
* Social/news intelligence
* Agent activity

---

## Header

Example structure:

```text
PACIFICA PILOT

● AGENT ONLINE     TESTNET
Last updated: 12s ago
```

---

# 12. Market Strip

Show a compact market strip containing important assets.

Example:

```text
BTC     $...
ETH     $...
SOL     $...
HYPE    $...
```

For each asset:

* Price
* 24h change
* Small trend indicator

Use real API data.

---

# 13. Overview Cards

Display:

```text
Equity
Today PnL
Unrealized PnL
Win Rate
Open Positions
```

Example:

```text
EQUITY
$12,421

TODAY PNL
+$284.12

UNREALIZED
+$91.40

WIN RATE
67%

OPEN POSITIONS
3
```

All values must come from real backend/provider data.

---

# 14. Main Asset Intelligence

Create a primary market intelligence section.

Display:

* Asset
* Current price
* 24h change
* Live chart
* Volume
* RSI
* MACD
* Bollinger Bands
* Funding rate
* Market regime

Use Recharts or an appropriate charting solution.

Do not build a fake chart with generated data.

If historical data is unavailable:

```text
Historical market data unavailable
```

---

# 15. Pacifica Score Component

Make Pacifica Score visually prominent.

Example:

```text
BTC

PACIFICA SCORE
72 / 100

Technical       ████████████
Momentum        ████████
Social          █████████
News            ███████
Funding         █████
Risk            ███
```

Include a concise explanation of the score.

---

# 16. AI Signal

Display the agent's current directional signal as **read-only intelligence**.

Example:

```text
BTC

LONG BIAS

Confidence
72 / 100

Technical     +24
Social        +19
News          +14
Funding        +8
Momentum       +7
Risk          -10

WAIT FOR CONFIRMATION
```

Possible states:

```text
LONG
SHORT
NEUTRAL
WAIT
```

Do not turn this into a trading control.

The user must not be able to execute a trade from this component.

---

# 17. Open Positions

Show all currently open positions.

Display:

* Symbol
* Direction
* Size
* Entry price
* Mark price
* Leverage
* Unrealized PnL
* PnL %
* Funding
* Current status

Example:

```text
OPEN POSITIONS

BTC-PERP
LONG
Entry     $...
Mark      $...
Size      ...
Leverage  5x
PnL       +$...
```

This is one of the most important dashboard components.

---

# 18. Last 5 Positions

Display the **five most recently closed positions**.

Display:

* Asset
* Long/Short
* Entry
* Exit
* Realized PnL
* Duration
* Close time

Example:

```text
RECENT POSITIONS

BTC   LONG    +$142    42m
SOL   SHORT   +$81     1h 12m
ETH   LONG    -$34     28m
...
```

Only show actual historical trades/positions.

---

# 19. PnL Chart

Display historical performance.

Possible periods:

```text
24H
7D
30D
ALL
```

Display:

* Cumulative PnL
* Realized PnL
* Optional unrealized PnL where meaningful

Use actual account/trading history.

---

# 20. Social Intelligence (CoinGecko)

Create a dedicated intelligence panel.

Display:

* Mention count (community votes)
* Trending assets
* Social sentiment where available
* Trending narratives
* Trending score
* Important social activity

Example:

```text
SOCIAL INTELLIGENCE

BTC
Community votes   12,431
Sentiment         92% up

SOL
Community votes    8,102
Sentiment         88% up

Trending narratives

• ETF flows
• L2 activity
• DeFi liquidity
```

If a metric is not available under the current CoinGecko plan/API access, show that it is unavailable.

---

# 21. News / Narrative Feed

Display relevant market intelligence.

Each item should include:

* Asset
* Source/type
* Timestamp
* Headline/post summary
* Relevant narrative
* Sentiment where available

Do not misrepresent social posts as traditional news articles.

---

# 22. Agent Activity

Display recent PacificaPilot activity.

Example:

```text
AGENT ACTIVITY

12:42
Scanned BTC

12:40
Updated market regime

12:37
Signal changed:
NEUTRAL → LONG

12:31
Funding condition updated
```

This is observability only.

Do not expose the interactive AI terminal here.

---

# 23. System Status

Show system health.

Example:

```text
SYSTEM STATUS

● Pacifica API       Operational
● CoinGecko API       Operational
● Agent               Running
● Market Stream       Connected
```

If an API fails:

```text
● CoinGecko API
Degraded

Unable to retrieve social intelligence.
Retry
```

---

# 24. Markets `/markets`

Create a market scanner.

Table columns:

```text
Asset
Price
24h
Pacifica Score
Bias
Social
Funding
Regime
```

Features:

* Search
* Sorting
* Filtering
* Asset selection
* Real-time/periodic updates

Example:

```text
MARKETS

BTC     $...   +2.1%   72   LONG     Bullish   0.01%   TRENDING
ETH     $...   -0.4%   51   NEUTRAL  Neutral   0.00%   RANGE
SOL     $...   +4.2%   81   LONG     Bullish   0.03%   TRENDING
```

Every row must represent real data.

---

# 25. Asset Detail `/markets/:symbol`

Create a dedicated intelligence page for an asset.

Sections:

```text
Asset Header
│
├── Price
├── 24h Change
└── Market metadata

Chart
│
├── Price
├── Volume
├── RSI
├── MACD
└── Bollinger Bands

Pacifica Score
│
└── Score breakdown

AI Signal
│
└── Direction + confidence

Market Conditions
│
├── Funding
├── Volume
└── Regime

Social Intelligence
│
├── Community votes
├── Sentiment
└── Trending score

News / Narratives

Agent Decisions
```

Show recent PacificaPilot decisions related to that asset.

---

# 26. Portfolio `/portfolio`

This page is specifically for the user's **Pacifica trading account and performance**.

It should provide a deeper account-level view than the dashboard.

## Wallet / Account Connection

If Pacifica requires wallet/account identification, provide a wallet connection flow.

Conceptually:

```text
Connect Wallet
      │
      ▼
Identify Pacifica Account
      │
      ▼
PacificaPilot Backend
      │
      ▼
Pacifica
      │
      ▼
Account Data
```

The exact authentication/account mechanism must be verified against PacificaPilot's existing Pacifica integration before implementation.

Do not assume a generic wallet flow if Pacifica uses a different account model.

Never send private keys to the backend/frontend.

---

## Portfolio Overview

Display:

```text
Total Equity
Available Balance
Today's PnL
Unrealized PnL
Realized PnL
Win Rate
```

Example:

```text
PORTFOLIO

EQUITY
$12,421

AVAILABLE
$8,930

TODAY
+$284

REALIZED
+$193

UNREALIZED
+$91

WIN RATE
67%
```

---

## Portfolio Performance

Provide selectable time ranges:

```text
24H
7D
30D
ALL
```

Display:

* Equity curve
* Cumulative PnL
* Realized PnL
* Drawdown where available

---

## Portfolio Open Positions

Show all currently open positions with expanded account information.

Columns:

```text
Asset
Side
Size
Entry
Mark
Leverage
Unrealized PnL
PnL %
Funding
```

---

## Portfolio Recent Positions

Show at least the latest five closed positions.

Allow the user to eventually expand into full trading history.

Columns:

```text
Asset
Side
Entry
Exit
Size
Realized PnL
Duration
Opened
Closed
```

---

## Portfolio Statistics

Where the underlying data supports it, calculate/display:

* Win rate
* Total trades
* Winning trades
* Losing trades
* Average winning trade
* Average losing trade
* Profit factor
* Average trade duration
* Largest win
* Largest loss
* Max drawdown

Do not invent metrics if insufficient historical data exists.

---

# 27. Agent `/agent`

This page provides deeper PacificaPilot observability.

Display:

```text
AGENT STATUS
● ONLINE

CURRENT ASSET
BTC

CURRENT REGIME
TRENDING

PACIFICA SCORE
72

CURRENT BIAS
LONG
```

---

## Last Decision

Show:

```text
LAST DECISION

BTC
LONG BIAS

Confidence: 72

Reasoning factors:
Technical
Momentum
Social
Funding
Risk
```

Do not expose private chain-of-thought.

Show concise structured decision factors instead.

---

# 28. Decision Timeline

Display recent agent decisions/events.

Example:

```text
12:42
BTC scanned

12:40
Regime changed:
RANGE → TRENDING

12:37
Signal:
NEUTRAL → LONG

12:35
Funding updated
```

This is an observability timeline, not an AI chat interface.

---

# 29. Agent Health

Show:

* Agent running state
* Last heartbeat
* Last analysis
* Market-data connection
* Pacifica connection
* CoinGecko connection
* Backend status

---

# 30. Real-Time Data

Where appropriate, use:

```text
WebSocket / SSE
```

for:

* Live prices
* Position updates
* Agent events
* Account changes

Use REST/API requests for:

* Historical data
* Market metadata
* Trade history
* Social intelligence
* News/narratives

Use TanStack Query for:

* Caching
* Refetching
* Loading states
* Error states
* Query invalidation

Do not simulate real-time updates with random intervals or generated values.

---

# 31. Typed Data Models

Create strongly typed models such as:

```text
Market
Position
ClosedPosition
PnLPoint
Signal
ScoreBreakdown
NewsItem
SocialIntelligence
AgentEvent
SystemStatus
Portfolio
```

Example:

```ts
type SignalDirection =
  | "LONG"
  | "SHORT"
  | "NEUTRAL"
  | "WAIT";
```

Avoid `any` wherever possible.

---

# 32. Recommended Frontend Structure

```text
web/
├── src/
│   ├── api/
│   │   ├── pacifica.ts
│   │   └── coingecko.ts
│   │
│   ├── components/
│   │   ├── layout/
│   │   │   ├── AppShell.tsx
│   │   │   ├── Header.tsx
│   │   │   └── Sidebar.tsx
│   │   │
│   │   ├── dashboard/
│   │   │   ├── MarketStrip.tsx
│   │   │   ├── OverviewCards.tsx
│   │   │   ├── AssetChart.tsx
│   │   │   ├── PacificaScore.tsx
│   │   │   ├── AISignal.tsx
│   │   │   ├── OpenPositions.tsx
│   │   │   ├── RecentPositions.tsx
│   │   │   ├── PnLChart.tsx
│   │   │   ├── SocialIntelligence.tsx
│   │   │   ├── NewsFeed.tsx
│   │   │   ├── AgentActivity.tsx
│   │   │   └── SystemStatus.tsx
│   │   │
│   │   ├── markets/
│   │   │   ├── MarketTable.tsx
│   │   │   └── MarketFilters.tsx
│   │   │
│   │   ├── portfolio/
│   │   │   ├── PortfolioOverview.tsx
│   │   │   ├── PerformanceSummary.tsx
│   │   │   ├── PositionTable.tsx
│   │   │   └── TradeTable.tsx
│   │   │
│   │   └── agent/
│   │       ├── AgentStatus.tsx
│   │       ├── DecisionTimeline.tsx
│   │       └── DecisionBreakdown.tsx
│   │
│   ├── pages/
│   │   ├── Dashboard.tsx
│   │   ├── Markets.tsx
│   │   ├── AssetDetail.tsx
│   │   ├── Portfolio.tsx
│   │   └── Agent.tsx
│   │
│   ├── hooks/
│   │
│   ├── types/
│   │   └── trading.ts
│   │
│   └── lib/
│       └── utils.ts
│
├── package.json
├── vite.config.ts
└── ...
```

Do not create a `mock.ts` file.

---

# 33. Error Handling

Every API-backed component must support:

### Loading

```text
Loading market data...
```

### Empty

```text
No open positions
```

### Error

```text
Unable to load portfolio data.

Retry
```

### Partial Failure

If CoinGecko fails but Pacifica works:

```text
Social intelligence unavailable
```

The rest of the dashboard should continue functioning.

Do not make the entire application unusable because one provider is unavailable.

---

# 34. Security

Never expose:

* Private keys
* Trading secrets
* Provider API keys
* CoinGecko API key
* Backend credentials

The browser should only receive the minimum data required for rendering.

Do not implement direct client-side trading execution in MVP.

---

# 35. Responsive Design

Desktop-first.

Primary target:

```text
1440px+
```

But the UI should remain usable on:

* 1280px
* Tablet
* Mobile

On mobile:

* Collapse sidebar
* Stack cards
* Make tables horizontally scrollable
* Preserve important metrics
* Avoid destroying information hierarchy

---

# 36. Accessibility

Implement:

* Semantic HTML
* Keyboard navigation
* Visible focus states
* Accessible buttons
* Proper table headers
* Sufficient contrast
* Accessible chart labels where practical
* Meaningful loading/error states

Do not rely only on color to communicate:

* Profit/loss
* Long/short
* Status
* Errors

---

# 37. Performance

Use:

* Lazy-loaded routes where useful
* TanStack Query caching
* Memoization only where needed
* Efficient chart rendering
* Avoid unnecessary polling
* WebSockets/SSE where appropriate

Do not continuously refetch static metadata.

---

# 38. Implementation Rules

### Must

* Use real API data
* Use typed API responses
* Handle loading/error/empty states
* Keep provider secrets server-side
* Keep TUI untouched
* Keep web and TUI independent
* Use Pacifica as the source of truth for trading/account data
* Use CoinGecko for social/narrative intelligence
* Use CoinGecko for broad market metadata/context
* Generate Pacifica Score from PacificaPilot's own intelligence layer

### Must Not

* Add mock data
* Add fake trades
* Add fake PnL
* Add fake prices
* Add random chart values
* Add a browser terminal
* Add AI chat
* Add manual trade execution
* Add API-key forms
* Expose private keys
* Replace the existing TUI

---

# 39. Product Hierarchy

Information priority should be:

```text
1. Account Health
2. Open Positions
3. PnL
4. Current Market
5. Pacifica Score
6. AI Directional Bias
7. Technicals / Funding / Regime
8. Social Intelligence
9. Agent Activity
10. Secondary Metadata
```

The most important information should be visible without excessive scrolling.

---

# 40. Final MVP Definition

The first working version should provide:

```text
Dashboard
├── Market overview
├── Account overview
├── PnL
├── Open positions
├── Last 5 closed positions
├── Pacifica Score
├── AI signal
├── Technical indicators
├── Funding
├── Market regime
├── Social intelligence
├── News/narratives
├── Agent activity
└── System status

Markets
├── Market scanner
└── Asset filtering/search

Asset Detail
├── Live/historical chart
├── Technicals
├── Pacifica Score
├── AI signal
├── Funding
├── Regime
├── Social intelligence
├── News/narratives
└── Agent decisions

Portfolio
├── Account connection
├── Equity
├── Balance
├── PnL
├── Performance chart
├── Open positions
├── Recent positions
└── Trading statistics

Agent
├── Agent status
├── Current market
├── Current regime
├── Pacifica Score
├── Current bias
├── Recent decisions
├── Decision factors
└── System health
```

Everything must use **real data**.

No mock/demo data should exist in the final implementation.

---

# 41. Definition of Done

The `/web` application is complete when:

* [ ] `/web` exists as an independent frontend
* [ ] Existing TUI still works unchanged
* [ ] Dashboard works
* [ ] Markets page works
* [ ] Asset detail page works
* [ ] Portfolio page works
* [ ] Agent page works
* [ ] Pacifica integration works
* [ ] CoinGecko integration works
* [ ] No mock data exists
* [ ] Loading states exist
* [ ] Error states exist
* [ ] Empty states exist
* [ ] Pacifica Score is calculated from real intelligence
* [ ] Open positions are real
* [ ] Last 5 positions are real
* [ ] PnL is real
* [ ] Portfolio data is real
* [ ] Social intelligence is real
* [ ] Provider secrets remain server-side
* [ ] No browser trading controls exist
* [ ] No AI terminal/chat exists
* [ ] No private keys are exposed
* [ ] Responsive layout works
* [ ] Accessibility basics are implemented
* [ ] Build succeeds
* [ ] TypeScript has no avoidable type errors
* [ ] Existing PacificaPilot functionality remains intact
