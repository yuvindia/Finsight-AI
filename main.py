"""Finsight AI server. Local run:  pip install -r requirements.txt && python main.py"""
import os
from flask import Flask, jsonify, request, send_from_directory
from backend.engine import analyze, UNIVERSE

ROOT = os.path.dirname(os.path.abspath(__file__))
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
        return jsonify(error=f"Unsupported ticker. Choose one of {list(UNIVERSE)}"), 400
    feed = [str(x)[:2000] for x in (b.get("feed") or [])][:10]
    shock = b.get("shock") if b.get("shock") in ("real", "fake", "poisoned") else None
    return jsonify(analyze(t, feed, shock))

if __name__ == "__main__":
    print("Finsight AI -> http://localhost:8000")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), debug=False)
    
