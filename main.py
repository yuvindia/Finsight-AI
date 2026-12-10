"""Optional Python server (live yfinance prices). Run from the repo root:
   pip install -r backend/requirements.txt && python backend/main.py   ->  http://localhost:8000
Educational research only. Not investment advice. Paper trading only."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from flask import Flask, jsonify, request, send_from_directory
from engine import analyze, UNIVERSE

ROOT = os.path.dirname(HERE)
app = Flask(__name__)

@app.get("/")
def home():
    return send_from_directory(ROOT, "index.html")

@app.get("/api/universe")
def universe():
    return jsonify(UNIVERSE)

@app.post("/api/analyze")
def run():
    b = request.get_json(silent=True) or {}
    t = str(b.get("ticker", "RELIANCE.NS")).upper()
    if t not in UNIVERSE:
        return jsonify(error="Unsupported ticker"), 400
    feed = [str(x)[:2000] for x in (b.get("feed") or [])][:10]
    shock = b.get("shock") if b.get("shock") in ("real", "fake", "poisoned") else None
    return jsonify(analyze(t, feed, shock))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), debug=False)
