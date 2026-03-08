# PulsePoint – Real-Time Team Sentiment Tracker

A high-vibe, interactive dashboard for remote team health checks. Employees log their daily "vibe" via slider or emoji, with live updates, confetti on submission, and glassmorphism charts.

## Features

- **Lovable Frontend**: Gamified UI with fluid animations, confetti on check-in, and glassmorphism team dashboard
- **FastAPI Backend**: REST API + WebSocket for real-time updates
- **Trend Analysis**: Python script that detects burnout patterns using basic statistics
- **Slack/Discord Bot**: Automated webhook that pings when team vibe hits a new high

## Quick Start

### Option A: Run both together (from project root)

```bash
# 1. Install backend deps (requires Python 3.10+)
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
cd ..

# 2. Install frontend deps
cd frontend && npm install && cd ..

# 3. Run both (from root)
npm run dev
```

### Option B: Run separately

**Terminal 1 – Backend:**
```bash
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 – Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). The frontend proxies `/api` and `/ws` to the backend.

### 3. Slack/Discord (Optional)

Copy `backend/.env.example` to `backend/.env` and add your webhook URLs:

- **Slack**: [Create Incoming Webhook](https://api.slack.com/messaging/webhooks)
- **Discord**: Server Settings → Integrations → Webhooks

## API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/vibes` | GET | Team vibes for today |
| `/api/vibes` | POST | Submit a vibe check-in |
| `/api/burnout` | GET | Burnout pattern analysis |
| `/ws` | WebSocket | Live team updates |
| `/health` | GET | Health check |

## Project Structure

```
├── frontend/          # React + Vite + Tailwind + Framer Motion
│   ├── src/
│   │   ├── components/
│   │   │   ├── VibeCheck.tsx
│   │   │   └── TeamDashboard.tsx
│   │   └── App.tsx
│   └── ...
├── backend/           # FastAPI
│   ├── main.py
│   ├── scripts/
│   │   └── trend_analysis.py
│   └── ...
└── README.md
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `SLACK_WEBHOOK_URL` | Slack incoming webhook URL |
| `DISCORD_WEBHOOK_URL` | Discord webhook URL |
| `HIGH_VIBE_THRESHOLD` | Score (1–6) that triggers alert (default: 5.0) |
| `VITE_API_URL` | Backend URL (optional, uses proxy in dev) |
| `VITE_WS_URL` | WebSocket URL (optional) |
