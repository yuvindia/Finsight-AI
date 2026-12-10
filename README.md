# Finsight AI

Autonomous multi-agent equity research desk for Indian (NSE `.NS`) stocks, built for the PromptWaves "Signal in the Noise" hackathon.

**Educational research only. Not investment advice. No returns are promised. Paper trading simulation only: no real money, trades or brokerage connections.**

## Run it
- **Web app (no install):** open `index.html`, or deploy the repo root to Vercel as a static site. The full pipeline runs in the browser.
- **With live prices (optional Python server):** `pip install -r backend/requirements.txt && python backend/main.py`, then open http://localhost:8000. The page uses the server automatically when it is reachable.

## Repository layout
```
index.html            UI + in-browser engine (works on any static host)
backend/engine.py     Same pipeline in Python, with live yfinance prices
backend/main.py       Optional Flask server (/api/analyze)
backend/requirements.txt
README.md
```

## How the 8 requirements are met
1. **Research + live judge feed:** market data, filings, earnings notes, press and social items; judges can inject lines and re-run live.
2. **Debate + Chief Judge:** Bullish Fundamentalist, Bearish Skeptic and Risk & Macro agents, then a judge with explicit falsifiers.
3. **Citations:** every point carries `doc_id`, `source_title`, `source_type` and the exact passage. Uncited points are dropped and counted.
4. **Forecast:** probability of beating the Nifty 50 over 4 weeks, capped at 20-80% to avoid false certainty.
5. **Manipulation defense:** hidden instructions are stripped, hype is scored, unverified rumors are blocked; every input gets a clean / sanitized / flagged / blocked badge.
6. **Shock simulator:** real (RBI rate hike), fake (fraud rumor) and poisoned-document buttons.
7. **Paper portfolio:** INR 10,00,000 pretend capital, 10% per-stock cap, 25% sector cap, 8% drawdown guard, no shorting or leverage, plus a 3-scenario stress test.
8. **Plain language:** English and Hindi explainer with browser speech playback (`speechSynthesis`).

## Data sources
- **Prices and Nifty 50 (`^NSEI`):** Yahoo Finance via `yfinance`, used by the Python server. When it is not running (for example on a static host), the page uses clearly labelled seeded **sample prices**.
- **Filings, earnings notes, press, social items:** bundled **illustrative samples** plus text injected by judges. They are not real filings. Replace `corpus()` / `lCorpus()` with NSE/BSE announcements or a news API for production use.

## Models and AI disclosure
- The agents are deterministic, rule-based analysts over cited passages. No LLM is called at runtime.
- This project was built with the help of an AI coding assistant (Claude by Anthropic).

## Dashboard features
- **Command center:** paper exposure, loss in a 20% crash, threats stopped, average forecast.
- **Market board + threat monitor:** all five stocks at a glance; every blocked or sanitized input with its reason.
- **Portfolio:** per-stock 10%, sector 25% and portfolio drawdown guard (8% loss in a 20% crash), plus a stress test.
- **Research desk:** debate, citations with source trust scores, "why the forecast moved", forecast ledger.
- **Claim verifier:** finds the supporting passage; numbers found in no source are flagged as possible hallucinations.
- **Self-test tab:** 11 live checks of the defenses and risk limits.

## Testing
`pip install pytest flask yfinance && pytest` runs the Python tests in `tests/` (also run on every push by GitHub Actions). The browser engine has the same checks in the Self-test tab.

## Security
Content-Security-Policy meta tag, security headers in `vercel.json`, and all dynamic text is HTML-escaped.
