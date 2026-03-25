# 🤖 AutoCorp AI — Autonomous AI Companies Platform

> **1 person → 1 AI system → full company**

Platform where 5 AI agents (CEO, Marketing, Sales, Operations, Finance) run an entire company autonomously. Enter your product, audience, and budget — the AI does the rest.

## ⚡ Key Features

- **AI Founder Mode** — Type one sentence → get a complete company
- **🧪 Simulation Mode** — Test business ideas risk-free (30/60/90 day sandbox)
- **🔍 Decision Transparency** — Every AI decision shows why, confidence, and risk
- **🧠 5 Specialized Agents** — CEO, Marketing, Sales, Operations, Finance
- **📊 Live Command Center** — Watch agents collaborate in real-time
- **🔄 Multi-LLM** — Ollama (local/free) + OpenAI + Anthropic support

## 🚀 Quick Start

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Start the backend
python -m uvicorn api.main:app --reload --port 8000

# 3. Start the frontend (separate terminal)
cd frontend && npm run dev

# 4. Open http://localhost:5173
```

## 📁 Architecture

```
├── agents/           # 5 AI agents + base class + LLM client
├── orchestration/    # Message bus, orchestrator, memory store
├── automation/       # Simulation engine, AI founder
├── api/              # FastAPI backend (REST + WebSocket)
├── frontend/         # React + Vite dashboard
├── config/           # Settings + environment
└── logs/             # Structured logging
```

## 🛠 Tech Stack

| Layer | Tech |
|-------|------|
| LLM | Ollama (deepseek-r1:7b) + OpenAI + Anthropic |
| Backend | Python, FastAPI, WebSocket |
| Frontend | React, Vite, Vanilla CSS |
| Memory | ChromaDB (RAG) |
| Architecture | Multi-agent, Event-driven |
