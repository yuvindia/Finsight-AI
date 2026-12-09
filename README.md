# Finsight-AI
**Built by:** Kagithoju Srisai Teja  
**Event:** Promptwaves (jsmyn.labs)

## Overview
Finsight-AI is an autonomous multi-agent financial research and paper-portfolio desk built on anonymised market data up to cutoff `T`. It filters rumours and prompt injections, runs a multi-agent debate (Bull, Bear, Macro/Risk) with a calibrated Judge agent, cites document passages, enforces paper-portfolio risk limits, and supports live feed injection for judging.

## Disclosures
- **Models & Stack:** Python, Streamlit, Pandas, NumPy, and OpenAI `gpt-4o-mini` (with deterministic offline fallback).
- **AI Coding Assistants Disclosure:** AI coding assistants were used to help structure and write parts of this project.
- **Data & Guardrails:** Uses only the provided anonymised dataset up to cutoff `T` without attempting de-anonymisation. All outputs are for educational research and paper trading only—not investment advice or promised returns.
