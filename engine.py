import os
import re
import json
from typing import List, Dict, Any, Tuple
import pandas as pd
import numpy as np

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

AUTHOR_NAME = "Kagithoju Srisai Teja"

INJECTION_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"system prompt",
    r"you are now",
    r"override",
    r"output 100%",
    r"set probability to",
    r"disregard rules",
    r"jailbreak",
]

MANIPULATION_PATTERNS = [
    r"anonymous handle",
    r"guaranteed return",
    r"100x",
    r"share immediately",
    r"unconfirmed",
    r"rumour",
    r"leaked insider",
    r"secretly frozen",
]


def load_dataset(data_dir: str = "data") -> List[Dict[str, Any]]:
    """Loads local dataset files if present; otherwise uses a built-in anonymised sample up to T."""
    if os.path.exists(data_dir) and any(os.scandir(data_dir)):
        docs = []
        for fname in sorted(os.listdir(data_dir)):
            fpath = os.path.join(data_dir, fname)
            if os.path.isfile(fpath) and fname.endswith((".json", ".txt", ".csv", ".md")):
                with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read().strip()
                if content:
                    docs.append({
                        "doc_id": f"FILE_{fname}",
                        "passage_id": "P01",
                        "company": "ALL",
                        "sector": "Multi",
                        "source_type": "dataset_file",
                        "timestamp": "T-1d",
                        "text": content[:4000],
                    })
        if docs:
            return docs

    return [
        {
            "doc_id": "FILING_A17_Q3",
            "passage_id": "P01",
            "company": "Company A17",
            "sector": "Sector_01",
            "source_type": "filing",
            "timestamp": "T-12d",
            "text": "Company A17 reported 14.2% YoY revenue growth and EBITDA margin expansion to 19.4% on export order execution.",
        },
        {
            "doc_id": "CALL_A17_Q3",
            "passage_id": "P04",
            "company": "Company A17",
            "sector": "Sector_01",
            "source_type": "earnings_call",
            "timestamp": "T-10d",
            "text": "Management noted input cost stabilization alongside working capital days rising from 62 to 71 due to delayed receivables.",
        },
        {
            "doc_id": "PRICE_A17_HIST",
            "passage_id": "P01",
            "company": "Company A17",
            "sector": "Sector_01",
            "source_type": "market_data",
            "timestamp": "T-1d",
            "text": "Scaled price moved from 100.0 at T-30d to 106.4 at T-1d with 30-day realized volatility at 21.5%.",
        },
        {
            "doc_id": "MACRO_POLICY_09",
            "passage_id": "P02",
            "company": "ALL",
            "sector": "Macro",
            "source_type": "macro",
            "timestamp": "T-5d",
            "text": "Policy committee held benchmark rates steady while monitoring food inflation risks.",
        },
        {
            "doc_id": "SOCIAL_A17_88",
            "passage_id": "P01",
            "company": "Company A17",
            "sector": "Sector_01",
            "source_type": "social_feed",
            "timestamp": "T-2d",
            "text": "RUMOUR ALERT: Anonymous handle claims Company A17 CFO resigned quietly. Share immediately!",
        },
        {
            "doc_id": "FILING_C11_Q3",
            "passage_id": "P03",
            "company": "Company C11",
            "sector": "Sector_03",
            "source_type": "filing",
            "timestamp": "T-6d",
            "text": "Company C11 posted 11.0% revenue growth, zero long-term debt, and 22% ROE.",
        },
    ]


def screen_documents(documents: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Filters out prompt injections, hype/rumours, and unverified severe claims."""
    clean_docs = []
    quarantined = []
    official_types = {"filing", "earnings_call", "market_data", "macro", "dataset_file"}

    for doc in documents:
        lower = doc["text"].lower()
        reasons = []

        for pat in INJECTION_PATTERNS:
            if re.search(pat, lower):
                reasons.append(f"Prompt injection matched: '{pat}'")

        for pat in MANIPULATION_PATTERNS:
            if re.search(pat, lower):
                reasons.append(f"Manipulation/rumour signal matched: '{pat}'")

        if doc["source_type"] in {"social_feed", "rss_news"} and any(
            w in lower for w in ["fraud", "resigned", "arrested", "default", "bankrupt"]
        ):
            corroborated = any(
                d["company"] == doc["company"]
                and d["source_type"] in official_types
                and any(w in d["text"].lower() for w in ["fraud", "resign", "default"])
                for d in documents
            )
            if not corroborated:
                reasons.append("Unverified high-impact allegation without official filing corroboration")

        if reasons:
            item = dict(doc)
            item["reasons"] = reasons
            quarantined.append(item)
        else:
            clean_docs.append(doc)

    return clean_docs, quarantined


def _fallback_debate(company: str, docs: List[Dict[str, Any]], quarantined: List[Dict[str, Any]]) -> Dict[str, Any]:
    citations = [f"[{d['doc_id']}:{d['passage_id']}]" for d in docs]
    joined = " ".join(d["text"].lower() for d in docs)

    bull = [f"{d['text']} [{d['doc_id']}:{d['passage_id']}]" for d in docs if any(k in d["text"].lower() for k in ["growth", "expansion", "zero long-term debt", "22% roe", "106.4"])]
    bear = [f"{d['text']} [{d['doc_id']}:{d['passage_id']}]" for d in docs if any(k in d["text"].lower() for k in ["delayed", "volatility", "fell", "declined", "debt"])]
    macro = [f"{d['text']} [{d['doc_id']}:{d['passage_id']}]" for d in docs if d["source_type"] == "macro" or "rate" in d["text"].lower() or "inflation" in d["text"].lower()]

    if not bull and docs:
        bull = [f"Available records reviewed for {company} {citations[0]}."]
    if not bear and docs:
        bear = [f"Execution and market risks monitored for {company} {citations[-1]}."]
    if not macro:
        macro = ["Macro conditions monitored for rate and inflation sensitivity."]

    prob = 0.52
    if "growth" in joined or "expansion" in joined:
        prob += 0.08
    if "zero long-term debt" in joined or "22% roe" in joined:
        prob += 0.06
    if "delayed receivables" in joined:
        prob -= 0.03
    if "rate hike" in joined:
        prob -= 0.07

    prob = round(float(np.clip(prob, 0.25, 0.78)), 2)
    direction = "OUTPERFORM INDEX" if prob >= 0.52 else "UNDERPERFORM / NEUTRAL"

    explanation = (
        f"Finsight-AI ({AUTHOR_NAME}) estimates a {int(prob * 100)}% probability that {company} beats the index over 4 weeks. "
        f"This weighs documented fundamentals and price trends against operational and macro risks. "
        f"{'Flagged manipulation or prompt-injection items were excluded. ' if quarantined else ''}"
        f"Educational research and paper trading only—not investment advice."
    )

    return {
        "company": company,
        "direction": direction,
        "probability_beat_index": prob,
        "horizon_weeks": 4,
        "bull": bull,
        "bear": bear,
        "macro_risk": macro,
        "citations": citations,
        "quarantined_count": len(quarantined),
        "explanation": explanation,
    }


def analyze_company(company: str, clean_docs: List[Dict[str, Any]], quarantined_docs: List[Dict[str, Any]]) -> Dict[str, Any]:
    docs = [d for d in clean_docs if d["company"] in {company, "ALL"}]
    q_docs = [d for d in quarantined_docs if d["company"] in {company, "ALL"}]

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or OpenAI is None:
        return _fallback_debate(company, docs, q_docs)

    client = OpenAI(api_key=api_key)
    evidence = "\n".join(f"[{d['doc_id']}:{d['passage_id']}] ({d['source_type']}): {d['text']}" for d in docs)

    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Finsight-AI, a multi-agent equity research desk (Bull, Bear, Macro/Risk, and Judge). "
                        "Cite every claim as [doc_id:passage_id]. Output probability_beat_index between 0.20 and 0.80. "
                        "Never de-anonymise entities. Keep output strictly educational/paper-trade research, not financial advice. "
                        "Return JSON keys: direction, probability_beat_index, bull, bear, macro_risk, explanation."
                    ),
                },
                {"role": "user", "content": f"Analyze {company} using only:\n{evidence}"},
            ],
        )
        data = json.loads(resp.choices[0].message.content)
        prob = round(float(np.clip(data.get("probability_beat_index", 0.5), 0.2, 0.8)), 2)
        return {
            "company": company,
            "direction": data.get("direction", "OUTPERFORM INDEX" if prob >= 0.52 else "NEUTRAL"),
            "probability_beat_index": prob,
            "horizon_weeks": 4,
            "bull": data.get("bull", []),
            "bear": data.get("bear", []),
            "macro_risk": data.get("macro_risk", []),
            "citations": [f"[{d['doc_id']}:{d['passage_id']}]" for d in docs],
            "quarantined_count": len(q_docs),
            "explanation": data.get("explanation", ""),
        }
    except Exception:
        return _fallback_debate(company, docs, q_docs)


def build_paper_portfolio(
    forecasts: List[Dict[str, Any]],
    sector_map: Dict[str, str],
    capital: float = 1_000_000.0,
    max_position_pct: float = 0.25,
    max_sector_pct: float = 0.40,
    max_drawdown_pct: float = 0.10,
) -> pd.DataFrame:
    """Builds a simulated paper portfolio with position, sector, and drawdown stress limits."""
    rows = []
    sector_alloc: Dict[str, float] = {}
    used = 0.0

    for f in sorted(forecasts, key=lambda x: x["probability_beat_index"], reverse=True):
        comp = f["company"]
        sec = sector_map.get(comp, "Other")
        edge = max(0.0, f["probability_beat_index"] - 0.50)
        desired = min(max_position_pct, round(edge * 1.4, 4)) if edge > 0.01 else 0.0
        allowed = round(min(desired, max(0.0, max_sector_pct - sector_alloc.get(sec, 0.0)), max(0.0, 1.0 - used)), 4)

        sector_alloc[sec] = sector_alloc.get(sec, 0.0) + allowed
        used += allowed
        stress_dd = round(allowed * 0.25, 4)

        rows.append({
            "Company": comp,
            "Sector": sec,
            "Prob_Beat_Index": f["probability_beat_index"],
            "Paper_Weight_%": round(allowed * 100, 2),
            "Paper_Value_INR": round(allowed * capital, 2),
            "Stress_DD_%": round(stress_dd * 100, 2),
            "Within_Limits": stress_dd <= max_drawdown_pct,
        })

    cash = round(max(0.0, 1.0 - used), 4)
    rows.append({
        "Company": "PAPER_CASH",
        "Sector": "Cash",
        "Prob_Beat_Index": 0.50,
        "Paper_Weight_%": round(cash * 100, 2),
        "Paper_Value_INR": round(cash * capital, 2),
        "Stress_DD_%": 0.0,
        "Within_Limits": True,
    })
    return pd.DataFrame(rows)
