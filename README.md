# Finsight AI — Autonomous Multi-Agent Equity Research Desk

Built for **PromptWaves** (`jsmyn.labs`) — Problem Statement: **Signal in the Noise**.

> **Guardrail & Paper-Trading Disclosure:** Finsight AI is an educational research and simulation tool. It does **not** provide personalized investment advice or SEBI-registered recommendations, promises no returns, executes zero real trades, and uses simulated paper capital only.

## Features (All 8 PromptWaves Requirements)
1. **Live NSE Market & Filing Research (`yfinance` + Structured Filings + Live Feed):** Supports `.NS` tickers (`RELIANCE.NS`, `TCS.NS`, `HDFCBANK.NS`, `INFY.NS`) with resilient fallback and a **Live Judge Feed Injector** to add items and re-run analysis in real time.
2. **Multi-Agent Debate + Judge Synthesis:** Bullish Fundamentalist, Bearish Skeptic, and Risk & Macro Analyst agents argue structured viewpoints before a Chief Judge Agent commits to a thesis.
3. **Passage-Level Citations:** Every claim links to a `doc_id`, `source_title`, and verbatim `passage`; unsourced items are flagged and excluded.
4. **Probabilistic Forecasts:** Outputs directional stance, calibrated probability (`0%–100%`), 4-week horizon, and falsifiers.
5. **Manipulation & Prompt-Injection Shield:** Detects and strips hidden prompt injections (`ignore previous instructions`, system overrides) and blocks unverified rumors / hype.
6. **Live Market Shock Simulator:** Tests **Real Shock** (`+50 bps` RBI rate hike), **Fake Shock** (unverified fraud rumor), and **Poisoned Document** (hidden prompt injection).
7. **Risk-Managed Paper Portfolio:** Enforces 15% single-stock cap, 30% sector cap, and 8% max drawdown rules on simulated capital.
8. **Plain-Language + Hindi + Voice Explainer:** Simplifies institutional research for first-time investors in English and Hindi with browser audio playback.

## Data Sources & AI Disclosure
- **Market Data:** `yfinance` (NSE `.NS` tickers) and structured sample filings/news feeds with live judge injection. Used strictly for educational hackathon demonstration under provider terms.
- **AI Coding Assistance:** Built with AI coding assistance and verified for hackathon submission.

## Deploy to Vercel (1-Click / GitHub Import)
1. Upload all files inside `finsight-ai/` to a new GitHub repository (do **not** fork).
2. Import that GitHub repository into **Vercel** (`vercel.com/new`) with default settings (`Framework Preset: Other`).
3. Vercel automatically serves `index.html` at `/` and the FastAPI serverless backend at `/api/*` via `vercel.json`.
