# PacificaPilot — Supermemory Dual-Mode Spec

## The Good News

Local and cloud Supermemory use the exact same Python SDK and exact same API
shape. The only difference between the two modes is one config value:
`baseURL`. This means dual-mode support is not a complex fork — it's a single
`if/else` on one setting when the client is initialised.

---

## Two Modes

### Local Mode (localhost:6767)
- Run Supermemory entirely on your own machine
- Zero data leaves your machine (fully offline if you use Ollama as the model)
- Free, no account needed beyond first-boot setup
- Start it with: `npx supermemory local`
- First boot runs an interactive wizard, then prints an API key
- Runs at: `http://localhost:6767`
- All data stored in `./.supermemory` directory on your machine
- Best for: hackathon submission, privacy-sensitive users, offline use,
  and anyone who wants full non-custodial story end to end (no cloud deps)

### Cloud Mode (api.supermemory.ai)
- Hosted by Supermemory, no local process to run or keep alive
- Get a key at: https://app.supermemory.ai
- Runs at: `https://api.supermemory.ai` (default SDK base URL)
- Data stored on Supermemory's servers
- Best for: users running PacificaPilot on a remote VM or server where
  localhost:6767 would not be accessible from the trading agent process,
  or users who don't want to manage a local process

---

## Config — Two New Fields in secrets.env

```env
# Supermemory mode: "local" or "cloud"
SUPERMEMORY_MODE=local

# API key (printed on first boot for local, from dashboard for cloud)
SUPERMEMORY_API_KEY=sm_...

# Only needed if local mode and using a non-default port
# Defaults to http://localhost:6767 if not set
SUPERMEMORY_LOCAL_URL=http://localhost:6767
```

`SUPERMEMORY_MODE` defaults to `local` if not set.
If `SUPERMEMORY_MODE=local` and the local server is not reachable,
the client must fail gracefully (log a clear message, disable memory,
continue trading) — never crash the agent because memory is down.

---

## Client Initialisation Logic (memory/client.py)

```python
def _init_client(self):
    api_key = os.getenv("SUPERMEMORY_API_KEY")
    if not api_key:
        self.enabled = False
        return

    mode = os.getenv("SUPERMEMORY_MODE", "local").lower()

    if mode == "local":
        base_url = os.getenv("SUPERMEMORY_LOCAL_URL", "http://localhost:6767")
        # Quick health check before committing to local mode
        try:
            import requests
            resp = requests.get(f"{base_url}/health", timeout=2)
            if resp.status_code != 200:
                raise ConnectionError("Local Supermemory not healthy")
        except Exception as e:
            print(f"[memory] Local Supermemory not reachable at {base_url}")
            print(f"[memory] Run: npx supermemory local")
            print(f"[memory] Memory disabled — trading continues normally")
            self.enabled = False
            return
        self.client = Supermemory(api_key=api_key, base_url=base_url)

    else:  # cloud
        self.client = Supermemory(api_key=api_key)
        # base_url defaults to Supermemory cloud — no override needed

    self.enabled = True
    self.mode = mode
```

---

## pacifica init Wizard — Updated Step

Replace the single Supermemory step with a two-question flow, still
at the END of the wizard after all required fields:

```
[Optional] Add persistent memory to the Chat Agent?
Supermemory gives the agent memory across sessions — it learns from
your trades, remembers your preferences, and stops hallucinating past events.

  1. Local  — runs on your machine at localhost:6767 (free, private, offline)
              requires: npx supermemory local (Node.js must be installed)
  2. Cloud  — hosted by Supermemory, no local process needed
              requires: free account at https://app.supermemory.ai
  3. Skip   — add later with /apikey supermemory <key>

Choose [1/2/3]:
```

**If user chooses 1 (local):**
```
To start Supermemory locally, run this in a separate terminal:
  npx supermemory local

It will print an API key on first boot. Paste it here:
> sm_...

Verifying connection to http://localhost:6767...
✓ Connected — memory enabled in local mode

Note: Supermemory local must be running whenever PacificaPilot is running.
Add it to your startup or run it before pacifica start.
```

**If user chooses 2 (cloud):**
```
Get your free API key at: https://app.supermemory.ai
Paste it here:
> sm_...

✓ Connected — memory enabled in cloud mode
```

**If user chooses 3 (skip):**
```
Memory disabled. Enable it later with:
  /apikey supermemory <key>        (defaults to local mode)
  /apikey supermemory <key> cloud  (cloud mode)
```

---

## /apikey Command — Updated Syntax

```
/apikey supermemory <key>          → local mode (default)
/apikey supermemory <key> cloud    → cloud mode
/apikey supermemory <key> local    → local mode explicit
```

After setting:
- Write SUPERMEMORY_API_KEY and SUPERMEMORY_MODE to secrets.env
- Run health check for local mode, verify key for cloud mode
- Reinitialise PilotMemory singleton without restart
- Print mode and connection status

---

## /status Command — Memory Section

Add a memory block to /status output showing which mode is active:

Local mode connected:
```
Memory:  ● Local  (localhost:6767)  |  42 memories
```

Cloud mode connected:
```
Memory:  ● Cloud  (supermemory.ai)  |  42 memories
```

Disabled:
```
Memory:  ○ Disabled  (run /apikey supermemory <key> to enable)
```

Local mode configured but server not reachable:
```
Memory:  ✗ Local unreachable  —  run: npx supermemory local
```

---

## Sidebar Widget Update (TUI)

The memory section in the status sidebar (from CLI_UI_SPEC.md) should
show mode alongside connection status:

```
─── Memory ───
● Local  42 memories     ← green, local running
● Cloud  42 memories     ← green, cloud connected
○ Disabled               ← grey
✗ Local offline          ← red, configured but not running
```

---

## Hackathon Submission Note

The localhost:6767 hackathon specifically wants projects built on
Supermemory local. Default the mode to `local` in the init wizard
(option 1 is pre-selected) so the first-run experience points users
toward local mode. This also aligns with PacificaPilot's non-custodial
pitch — local Supermemory means zero data leaves the user's machine,
which is a stronger privacy story than cloud memory.

For the hackathon demo specifically: run `npx supermemory local` before
starting the demo, show the agent making a trade decision, then ask the
Chat Agent "why did you make that trade" — it should answer from memory
pulled from localhost:6767, which is a clean end-to-end local demo.

---

## What Does NOT Change

Everything in SUPERMEMORY_SPEC.md stays the same:
- Container tags (decisions, patterns, preferences, performance)
- What gets written when (after decisions, after closes, daily summaries)
- What gets read when (session start context, before history queries)
- Error handling (memory failure never blocks trading)
- The PilotMemory class interface (add, recall, context methods)

The only change is how the Supermemory client is initialised inside
PilotMemory.__init__() — local vs cloud is a one-line baseURL difference.
All the write/recall/context calls above it are identical either way.