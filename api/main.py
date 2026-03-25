"""
FastAPI Backend — REST API + WebSocket for the Autonomous AI Companies platform.
Serves the frontend, provides agent management, and streams real-time updates.
"""

import asyncio
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import threading
import os

from api.models import (
    CompanyCreateRequest,
    AgentTaskRequest,
    CustomerMessageRequest,
    MessageResponse,
)
from api.company_manager import CompanyManager
from automation.simulation_engine import SimulationEngine, AIFounderEngine
from config.settings import settings
from logs.logger import get_logger

logger = get_logger("API")

# Global company manager
company_manager = CompanyManager()
simulation_engine = SimulationEngine()
ai_founder = AIFounderEngine()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    logger.info(f"🚀 {settings.APP_NAME} v{settings.VERSION} starting...")
    logger.info(f"   LLM Provider: {settings.llm.PROVIDER}")
    logger.info(f"   Model: {settings.llm.OLLAMA_MODEL}")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="Platform where AI agents run entire companies autonomously",
    lifespan=lifespan,
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Company Endpoints ───

@app.post("/api/company/create")
async def create_company(request: CompanyCreateRequest):
    """Create a new AI-run company."""
    config = request.model_dump()
    result = company_manager.create_company(config)
    return MessageResponse(
        status="success",
        message=f"Company '{request.company_name}' created successfully",
        data=result,
    )


@app.post("/api/company/{company_id}/launch")
async def launch_company(company_id: str):
    """Launch the company — activates all AI agents."""
    
    # Run in a background thread (LLM calls are blocking)
    result = {"status": "launching"}
    
    def _launch():
        nonlocal result
        try:
            result.update(company_manager.launch_company(company_id))
        except Exception as e:
            result.update({"status": "error", "error": str(e)})
    
    thread = threading.Thread(target=_launch)
    thread.start()
    thread.join(timeout=600)  # 10 minute timeout for full agent pipeline
    
    if thread.is_alive():
        return MessageResponse(
            status="in_progress",
            message="Company launch is still in progress. Check status endpoint.",
        )
    
    return MessageResponse(
        status=result.get("status", "unknown"),
        message=f"Company launch complete",
        data=result,
    )


@app.get("/api/company/{company_id}/status")
async def get_company_status(company_id: str):
    """Get company lifecycle status."""
    status = company_manager.get_company_status(company_id)
    if status.get("status") == "error":
        raise HTTPException(status_code=404, detail=status["error"])
    return status


@app.get("/api/company/{company_id}/dashboard")
async def get_dashboard(company_id: str):
    """Get full dashboard data for the frontend."""
    dashboard = company_manager.get_dashboard(company_id)
    if dashboard.get("status") == "error":
        raise HTTPException(status_code=404, detail=dashboard["error"])
    return dashboard


@app.get("/api/company/{company_id}/agents")
async def get_agents(company_id: str):
    """Get all agent statuses."""
    company = company_manager.get_company(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    agents = {}
    for name, agent in company.agents.items():
        agents[name] = agent.get_status()
    return agents


@app.get("/api/company/{company_id}/reports")
async def get_reports(company_id: str):
    """Get all agent-generated reports."""
    company = company_manager.get_company(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company.get_all_reports()


@app.get("/api/company/{company_id}/messages")
async def get_messages(company_id: str, limit: int = 50):
    """Get message bus history."""
    company = company_manager.get_company(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company.message_bus.get_history(company_id=company_id, limit=limit)


# ─── Agent Interaction Endpoints ───

@app.post("/api/company/{company_id}/agent/task")
async def execute_agent_task(company_id: str, request: AgentTaskRequest):
    """Execute a specific task on a specific agent."""
    task = {"type": request.task_type, **request.parameters}
    result = company_manager.execute_agent_task(company_id, request.agent_name, task)
    return MessageResponse(status=result.get("status", "error"), data=result)


@app.post("/api/company/{company_id}/chat")
async def customer_chat(company_id: str, request: CustomerMessageRequest):
    """Handle customer chat interaction through Sales Agent."""
    result = company_manager.execute_agent_task(
        company_id,
        "SalesAgent",
        {"type": "handle_customer", "message": request.message, "context": request.context},
    )
    return MessageResponse(status=result.get("status", "error"), data=result)


# ─── Company Control Endpoints ───

@app.post("/api/company/{company_id}/pause")
async def pause_company(company_id: str):
    """Pause all agents."""
    company = company_manager.get_company(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    company.pause()
    return MessageResponse(status="success", message="Company paused")


@app.post("/api/company/{company_id}/resume")
async def resume_company(company_id: str):
    """Resume all agents."""
    company = company_manager.get_company(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    company.resume()
    return MessageResponse(status="success", message="Company resumed")


# ─── AI Founder Mode ───

from pydantic import BaseModel, Field

class FounderIdeaRequest(BaseModel):
    idea: str = Field(..., description="Business idea in one sentence")

class SimulationRequest(BaseModel):
    days: int = Field(default=30, description="Days to simulate (30, 60, 90)")


@app.post("/api/founder/create")
async def ai_founder_create(request: FounderIdeaRequest):
    """AI Founder Mode: Create a company from a single sentence."""
    def _create():
        return ai_founder.create_from_idea(request.idea)
    
    thread_result = {}
    def _run():
        thread_result.update(_create())
    
    thread = threading.Thread(target=_run)
    thread.start()
    thread.join(timeout=120)
    
    return MessageResponse(status="success", message="AI Founder created company", data=thread_result)


@app.post("/api/founder/create-and-launch")
async def ai_founder_create_and_launch(request: FounderIdeaRequest):
    """AI Founder Mode: Create AND launch a company from a single sentence."""
    result = {}
    
    def _run():
        # Step 1: Generate company from idea
        founder_result = ai_founder.create_from_idea(request.idea)
        company_config = founder_result.get("company", {})
        
        # Step 2: Create company
        config = {
            "company_name": company_config.get("company_name", "AI Company"),
            "product": company_config.get("product", request.idea),
            "audience": company_config.get("audience", "General audience"),
            "budget": company_config.get("budget", "5000"),
            "template": company_config.get("template", "general"),
        }
        create_result = company_manager.create_company(config)
        company_id = create_result["company_id"]
        
        # Step 3: Launch
        launch_result = company_manager.launch_company(company_id)
        
        result.update({
            "founder_output": founder_result,
            "company_id": company_id,
            "launch_result": launch_result,
        })
    
    thread = threading.Thread(target=_run)
    thread.start()
    thread.join(timeout=600)
    
    return MessageResponse(status="success", message="AI company created and launched", data=result)


# ─── Simulation Mode ───

@app.post("/api/company/{company_id}/simulate")
async def simulate_company(company_id: str, request: SimulationRequest):
    """Run a business simulation (sandbox mode)."""
    company = company_manager.get_company(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    config = company_manager.company_configs.get(company_id, {})
    strategies = {}
    for name, reports in company.agent_reports.items():
        if reports:
            strategies[name] = reports[-1].get("content", {})
    
    def _simulate():
        return simulation_engine.simulate(config, strategies, request.days)
    
    sim_result = {}
    def _run():
        sim_result.update(_simulate())
    
    thread = threading.Thread(target=_run)
    thread.start()
    thread.join(timeout=180)
    
    return MessageResponse(status="success", message=f"{request.days}-day simulation complete", data=sim_result)


# ─── Utility Endpoints ───

@app.get("/api/companies")
async def list_companies():
    """List all companies."""
    return company_manager.list_companies()


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.VERSION,
        "llm_provider": settings.llm.PROVIDER,
        "llm_model": settings.llm.OLLAMA_MODEL,
    }


# ─── WebSocket for Real-Time Updates ───

@app.websocket("/ws/company/{company_id}/live")
async def websocket_endpoint(websocket: WebSocket, company_id: str):
    """Real-time agent activity stream via WebSocket."""
    await websocket.accept()
    logger.info(f"WebSocket connected for company {company_id}")
    
    message_queue = asyncio.Queue()
    
    def on_message(msg: dict):
        """Callback when message bus has a new message."""
        try:
            asyncio.run_coroutine_threadsafe(
                message_queue.put(msg), asyncio.get_event_loop()
            )
        except Exception:
            pass
    
    # Register callback with message bus
    bus = company_manager.get_message_bus(company_id)
    if bus:
        bus.register_ws_callback(on_message)
    
    try:
        while True:
            try:
                # Wait for messages with timeout
                msg = await asyncio.wait_for(message_queue.get(), timeout=30)
                await websocket.send_json(msg)
            except asyncio.TimeoutError:
                # Send heartbeat
                await websocket.send_json({"type": "heartbeat", "status": "alive"})
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for company {company_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        if bus:
            bus.unregister_ws_callback(on_message)


# ─── Serve Frontend (production) ───

frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "dist")
if os.path.isdir(frontend_dir):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dir, "assets")), name="assets")
    
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """Serve the React frontend."""
        file_path = os.path.join(frontend_dir, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dir, "index.html"))
