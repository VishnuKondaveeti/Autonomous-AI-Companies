"""
Master Orchestrator — Coordinates all agents, manages company lifecycle, and routes tasks.
The brain that makes the autonomous company work as a cohesive unit.
"""

import json
import time
import threading
from typing import Optional
from datetime import datetime
from collections import defaultdict

from agents.ceo_agent import CEOAgent
from agents.marketing_agent import MarketingAgent
from agents.sales_agent import SalesAgent
from agents.operations_agent import OperationsAgent
from agents.finance_agent import FinanceAgent
from orchestration.message_bus import MessageBus
from orchestration.memory_store import MemoryStore
from logs.logger import get_logger

logger = get_logger("Orchestrator")


class CompanyState:
    """Company lifecycle states."""
    SETUP = "setup"
    LAUNCHING = "launching"
    RUNNING = "running"
    OPTIMIZING = "optimizing"
    PAUSED = "paused"
    STOPPED = "stopped"


class Orchestrator:
    """
    Master orchestrator for an AI-run company.
    
    Manages:
    - Agent team creation and coordination
    - Company lifecycle (setup → launch → running → optimizing)
    - Task routing and dependency management
    - Output aggregation and reporting
    """
    
    def __init__(self, company_id: str):
        self.company_id = company_id
        self.state = CompanyState.SETUP
        self.created_at = datetime.now().isoformat()
        
        # Core infrastructure
        self.message_bus = MessageBus()
        self.memory_store = MemoryStore()
        
        # Agent team
        self.agents = {}
        self._init_agents()
        
        # Execution state
        self.execution_log = []
        self.agent_reports = defaultdict(list)
        self.company_data = {}
        
        # Subscribe orchestrator to all messages
        self.message_bus.subscribe_all(self._handle_message)
        
        logger.info(f"Orchestrator initialized for company {company_id}")
    
    def _init_agents(self):
        """Initialize the full agent team."""
        self.agents = {
            "CEOAgent": CEOAgent(
                company_id=self.company_id,
                message_bus=self.message_bus,
                memory_store=self.memory_store,
            ),
            "MarketingAgent": MarketingAgent(
                company_id=self.company_id,
                message_bus=self.message_bus,
                memory_store=self.memory_store,
            ),
            "SalesAgent": SalesAgent(
                company_id=self.company_id,
                message_bus=self.message_bus,
                memory_store=self.memory_store,
            ),
            "OperationsAgent": OperationsAgent(
                company_id=self.company_id,
                message_bus=self.message_bus,
                memory_store=self.memory_store,
            ),
            "FinanceAgent": FinanceAgent(
                company_id=self.company_id,
                message_bus=self.message_bus,
                memory_store=self.memory_store,
            ),
        }
        
        logger.info(f"Agent team initialized: {list(self.agents.keys())}")
    
    def _handle_message(self, message: dict):
        """Handle incoming messages from the message bus."""
        msg_type = message.get("type", "")
        source = message.get("source", "")
        
        if msg_type == "REPORT":
            self.agent_reports[source].append(message)
        
        # Log significant events
        if msg_type in ("TASK", "REPORT", "DECISION", "ALERT"):
            self.execution_log.append({
                "timestamp": datetime.now().isoformat(),
                "type": msg_type,
                "source": source,
                "target": message.get("target", ""),
                "preview": str(message.get("content", ""))[:200],
            })
    
    def launch_company(self, company_config: dict) -> dict:
        """
        Launch an AI-run company from user configuration.
        
        This is the main entry point — takes product/audience/budget and
        activates the entire agent team autonomously.
        """
        self.state = CompanyState.LAUNCHING
        self.company_data = company_config
        
        company_name = company_config.get("company_name", "AI Company")
        product = company_config.get("product", "")
        audience = company_config.get("audience", "")
        budget = company_config.get("budget", "5000")
        template = company_config.get("template", "general")
        
        logger.info(f"🚀 Launching company: {company_name}")
        logger.info(f"   Product: {product}")
        logger.info(f"   Audience: {audience}")
        logger.info(f"   Budget: ${budget}/mo")
        
        results = {}
        
        # Phase 1: CEO creates strategy and assigns tasks
        logger.info("📋 Phase 1: CEO creating strategic plan...")
        ceo_result = self.agents["CEOAgent"].safe_execute({
            "type": "initialize_company",
            "company_name": company_name,
            "product": product,
            "audience": audience,
            "budget": budget,
            "template": template,
        })
        results["ceo_strategy"] = ceo_result
        
        # Phase 2: Department agents execute their strategies in parallel
        logger.info("🔨 Phase 2: Department agents executing strategies...")
        
        department_tasks = {
            "MarketingAgent": {
                "type": "full_strategy",
                "product": product,
                "audience": audience,
                "budget": str(int(float(budget) * 0.35)),  # 35% to marketing
                "company_name": company_name,
            },
            "SalesAgent": {
                "type": "sales_strategy",
                "product": product,
                "audience": audience,
                "company_name": company_name,
            },
            "OperationsAgent": {
                "type": "operations_plan",
                "product": product,
                "company_name": company_name,
            },
            "FinanceAgent": {
                "type": "financial_plan",
                "product": product,
                "budget": budget,
                "company_name": company_name,
            },
        }
        
        # Execute agents (sequentially for local LLM, could be parallel with cloud)
        for agent_name, task in department_tasks.items():
            logger.info(f"⚙️  {agent_name} working...")
            result = self.agents[agent_name].safe_execute(task)
            results[agent_name.lower().replace("agent", "")] = result
        
        # Phase 3: CEO reviews all department outputs
        logger.info("📊 Phase 3: CEO reviewing department outputs...")
        review_result = self.agents["CEOAgent"].safe_execute({
            "type": "review_performance",
            "reports": {
                name: result.get("strategy", result.get("plan", result.get("report", {})))
                for name, result in results.items()
                if isinstance(result, dict) and result.get("status") == "success"
            },
        })
        results["ceo_review"] = review_result
        
        self.state = CompanyState.RUNNING
        logger.info(f"✅ Company '{company_name}' is now RUNNING!")
        
        return {
            "status": "success",
            "company_id": self.company_id,
            "company_name": company_name,
            "state": self.state,
            "results": results,
            "message_stats": self.message_bus.get_stats(),
        }
    
    def get_dashboard_data(self) -> dict:
        """Get comprehensive dashboard data for the frontend."""
        agent_statuses = {}
        for name, agent in self.agents.items():
            agent_statuses[name] = agent.get_status()
        
        return {
            "company_id": self.company_id,
            "company_name": self.company_data.get("company_name", "AI Company"),
            "state": self.state,
            "created_at": self.created_at,
            "agents": agent_statuses,
            "message_stats": self.message_bus.get_stats(),
            "recent_messages": self.message_bus.get_history(
                company_id=self.company_id, limit=30
            ),
            "execution_log": self.execution_log[-20:],
            "reports": {
                k: [r.get("content", {}) for r in v[-3:]]
                for k, v in self.agent_reports.items()
            },
        }
    
    def get_agent_status(self, agent_name: str) -> Optional[dict]:
        """Get status of a specific agent."""
        if agent_name in self.agents:
            return self.agents[agent_name].get_status()
        return None
    
    def execute_agent_task(self, agent_name: str, task: dict) -> dict:
        """Execute a specific task on a specific agent."""
        if agent_name not in self.agents:
            return {"status": "error", "error": f"Agent '{agent_name}' not found"}
        
        return self.agents[agent_name].safe_execute(task)
    
    def get_all_reports(self) -> dict:
        """Get all agent reports."""
        reports = {}
        for agent_name, agent_reports in self.agent_reports.items():
            reports[agent_name] = [
                {
                    "type": r.get("type", ""),
                    "content": r.get("content", {}),
                    "timestamp": r.get("timestamp", ""),
                }
                for r in agent_reports
            ]
        return reports
    
    def pause(self):
        """Pause all agents."""
        self.state = CompanyState.PAUSED
        logger.info("Company PAUSED")
    
    def resume(self):
        """Resume all agents."""
        self.state = CompanyState.RUNNING
        logger.info("Company RESUMED")
    
    def stop(self):
        """Stop the company."""
        self.state = CompanyState.STOPPED
        logger.info("Company STOPPED")
