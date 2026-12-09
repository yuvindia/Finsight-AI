# Finsight AI

Multi-agent equity research desk for Indian (NSE `.NS`) stocks, built for the PromptWaves "Signal in the Noise" hackathon.

**Educational research only. Not investment advice. No returns are promised. Paper trading simulation only: no real money, trades or brokerage connections.**

## Run locally (one command)
```
pip install -r requirements.txt && python main.py     # http://localhost:8000
```
## Deploy
Push to GitHub, import the repo in Vercel (zero config). `vercel.json` routes `/api/*` to `api/index.py`; `index.html` is served statically.

## How the 8 requirements map
1. **Research + judge feed**: `market()` and `corpus()` in `backend/engine.py`; textarea + "Inject feed and re-run" in the UI.
2. **Debate + Chief Judge**: Bullish Fundamentalist, Bearish Skeptic, Risk & Macro agents, then a judge with explicit falsifiers.
3. **Citations**: every point carries `doc_id`, `source_title`, `source_type`, exact `passage`; uncited points are dropped and counted.
4. **Forecast**: probability of beating Nifty 50 over 4 weeks, capped to 20-80% to avoid false certainty.
5. **Defense**: `defend()` strips injection patterns, scores hype, blocks unverified rumors; badges show clean / sanitized / flagged / blocked.
6. **Shock simulator**: real (RBI hike), fake (fraud rumor), poisoned (hidden prompt injection) buttons.
7. **Paper portfolio**: ₹10,00,000 pretend capital, 10% per-stock cap, 25% sector cap, 8% drawdown guard, no shorting or leverage, plus a 3-scenario stress test.
8. **Explainer**: plain English and Hindi, with browser `speechSynthesis` playback.

## Data sources
- Prices and Nifty 50 (`^NSEI`): Yahoo Finance via `yfinance`. If offline or rate-limited, seeded **sample data** is used and the UI says so.
- Filings, earnings notes, press and social items: **bundled illustrative samples** plus judge-injected text. They are not real filings. Swap `corpus()` for NSE/BSE announcements, RSS or a news API for production use.

## Transparency
- The agents are deterministic, rule-based analysts over cited passages (no LLM key needed). An LLM can be added behind `agent()`.
- This project was built with the help of an AI coding assistant (Claude by Anthropic).

## Hosting note
`index.html` includes an in-browser copy of the engine. If the Python API is unreachable (for example on a static-only host), the page runs the same pipeline locally using seeded sample prices. With the Python backend running, prices come from yfinance.
