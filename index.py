from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from backend.engine import run_multi_agent_research

app = FastAPI(title="Finsight AI — Signal in the Noise Research Desk", version="2.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class FeedItem(BaseModel):
    doc_id: Optional[str] = None
    title: str
    source_type: str = "Live Feed"
    passage: str
    sentiment: float = 0.0
    verified: bool = False


class AnalyzeRequest(BaseModel):
    symbol: str = "RELIANCE.NS"
    shock_mode: str = "NONE"
    feed_items: List[FeedItem] = []


@app.get("/", response_class=HTMLResponse)
def root_page() -> str:
    html_path = Path(__file__).resolve().parent / "index.html"
    return html_path.read_text(encoding="utf-8")


@app.get("/api/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "app": "Finsight AI"}


@app.post("/api/analyze")
def analyze(req: AnalyzeRequest) -> Dict[str, Any]:
    return run_multi_agent_research(
        symbol=req.symbol,
        custom_items=[x.model_dump() for x in req.feed_items],
        shock_mode=req.shock_mode,
    )
