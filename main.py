"""
PulsePoint Backend - Real-Time Team Sentiment Tracker
FastAPI server with WebSocket, trend analysis, and Slack/Discord hooks.
"""

from dotenv import load_dotenv
load_dotenv()

import asyncio
import json
import os
from datetime import datetime, timedelta
from typing import Optional

import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx

from scripts.trend_analysis import compute_trend, detect_burnout_pattern

# --- Config ---
SLACK_WEBHOOK = os.getenv("SLACK_WEBHOOK_URL", "")
DISCORD_WEBHOOK = os.getenv("DISCORD_WEBHOOK_URL", "")
HIGH_VIBE_THRESHOLD = float(os.getenv("HIGH_VIBE_THRESHOLD", "5.0"))

# --- In-memory store (use Redis/DB in production) ---
vibes: list[dict] = []
connections: list[WebSocket] = []

app = FastAPI(title="PulsePoint API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Models ---
class VibeSubmission(BaseModel):
    score: int
    emoji: str
    label: str
    timestamp: str
    userName: Optional[str] = "Anonymous"


# --- Notify Slack ---
async def notify_slack(message: str) -> None:
    if not SLACK_WEBHOOK:
        return
    async with httpx.AsyncClient() as client:
        await client.post(
            SLACK_WEBHOOK,
            json={"text": message},
            timeout=5.0,
        )


# --- Notify Discord ---
async def notify_discord(message: str) -> None:
    if not DISCORD_WEBHOOK:
        return
    async with httpx.AsyncClient() as client:
        await client.post(
            DISCORD_WEBHOOK,
            json={"content": message},
            timeout=5.0,
        )


# --- Broadcast to all WebSocket clients ---
async def broadcast(data: dict) -> None:
    dead = []
    for ws in connections:
        try:
            await ws.send_json(data)
        except Exception:
            dead.append(ws)
    for ws in dead:
        connections.remove(ws)


# --- Build team response ---
def get_team_data() -> dict:
    today = datetime.utcnow().date().isoformat()
    today_vibes = [v for v in vibes if v.get("timestamp", "").startswith(today)]
    if not today_vibes:
        return {"members": [], "averageScore": 0, "trend": "stable"}

    scores = [v["score"] for v in today_vibes]
    avg = float(np.mean(scores))
    trend = compute_trend(vibes)

    members = [
        {
            "id": str(i),
            "name": v.get("userName", "Anonymous"),
            "score": v["score"],
            "emoji": v.get("emoji", "😐"),
            "label": v.get("label", "Okay"),
            "timestamp": v["timestamp"],
        }
        for i, v in enumerate(today_vibes)
    ]

    return {"members": members, "averageScore": round(avg, 1), "trend": trend}


# --- REST API ---
@app.get("/api/vibes")
def get_vibes():
    return get_team_data()


@app.post("/api/vibes")
async def post_vibe(vibe: VibeSubmission):
    global vibes
    record = vibe.model_dump()
    record["timestamp"] = record.get("timestamp") or datetime.utcnow().isoformat()
    vibes.append(record)

    # Keep last 30 days
    cutoff = datetime.utcnow() - timedelta(days=30)
    vibes[:] = [v for v in vibes if v.get("timestamp", "") >= cutoff.isoformat()]

    data = get_team_data()
    avg = data["averageScore"]

    # High-vibe alert
    if avg >= HIGH_VIBE_THRESHOLD:
        msg = f"🎉 *Team vibe hit a new high!* Average: {avg}/6"
        asyncio.create_task(notify_slack(msg))
        asyncio.create_task(notify_discord(msg))

    await broadcast({"type": "team_update", **data})
    return {"ok": True, **data}


# --- WebSocket ---
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    connections.append(ws)
    try:
        await ws.send_json({"type": "team_update", **get_team_data()})
        while True:
            _ = await ws.receive_text()
    except WebSocketDisconnect:
        connections.remove(ws)


# --- Burnout analysis ---
@app.get("/api/burnout")
def get_burnout_analysis():
    return detect_burnout_pattern(vibes)


# --- Health ---
@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
