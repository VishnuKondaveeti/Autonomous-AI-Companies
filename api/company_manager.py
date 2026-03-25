"""
Company Manager — Manages company instances, creates agent teams, handles state persistence.
"""

import json
import os
import uuid
from typing import Optional
from datetime import datetime
from orchestration.orchestrator import Orchestrator
from config.settings import settings
from logs.logger import get_logger

logger = get_logger("CompanyManager")


class CompanyManager:
    """Manages multiple AI company instances."""
    
    def __init__(self):
        self.companies: dict[str, Orchestrator] = {}
        self.company_configs: dict[str, dict] = {}
        self.data_dir = settings.storage.COMPANIES_DATA_DIR
        os.makedirs(self.data_dir, exist_ok=True)
        logger.info("Company Manager initialized")
    
    def create_company(self, config: dict) -> dict:
        """Create a new AI-run company."""
        company_id = str(uuid.uuid4())[:8]
        
        # Store config
        config["company_id"] = company_id
        config["created_at"] = datetime.now().isoformat()
        self.company_configs[company_id] = config
        
        # Create orchestrator (this initializes all agents)
        orchestrator = Orchestrator(company_id=company_id)
        self.companies[company_id] = orchestrator
        
        logger.info(f"Company created: {config.get('company_name', 'unnamed')} [{company_id}]")
        
        return {
            "company_id": company_id,
            "company_name": config.get("company_name", "AI Company"),
            "state": orchestrator.state,
            "created_at": config["created_at"],
        }
    
    def launch_company(self, company_id: str) -> dict:
        """Launch the company — activates all agents."""
        if company_id not in self.companies:
            return {"status": "error", "error": "Company not found"}
        
        orchestrator = self.companies[company_id]
        config = self.company_configs.get(company_id, {})
        
        # Launch the orchestrator (this triggers the full agent pipeline)
        result = orchestrator.launch_company(config)
        
        # Persist results
        self._save_company_data(company_id, result)
        
        return result
    
    def get_company(self, company_id: str) -> Optional[Orchestrator]:
        """Get an orchestrator by company ID."""
        return self.companies.get(company_id)
    
    def get_company_status(self, company_id: str) -> dict:
        """Get company status."""
        if company_id not in self.companies:
            return {"status": "error", "error": "Company not found"}
        
        orch = self.companies[company_id]
        config = self.company_configs.get(company_id, {})
        
        return {
            "company_id": company_id,
            "company_name": config.get("company_name", "AI Company"),
            "state": orch.state,
            "created_at": config.get("created_at", ""),
            "agent_count": len(orch.agents),
            "total_messages": orch.message_bus.get_stats().get("total_messages", 0),
        }
    
    def get_dashboard(self, company_id: str) -> dict:
        """Get full dashboard data."""
        if company_id not in self.companies:
            return {"status": "error", "error": "Company not found"}
        
        return self.companies[company_id].get_dashboard_data()
    
    def list_companies(self) -> list[dict]:
        """List all companies."""
        companies = []
        for cid, config in self.company_configs.items():
            orch = self.companies.get(cid)
            companies.append({
                "company_id": cid,
                "company_name": config.get("company_name", "AI Company"),
                "state": orch.state if orch else "unknown",
                "created_at": config.get("created_at", ""),
            })
        return companies
    
    def execute_agent_task(self, company_id: str, agent_name: str, task: dict) -> dict:
        """Execute a task on a specific agent."""
        if company_id not in self.companies:
            return {"status": "error", "error": "Company not found"}
        
        return self.companies[company_id].execute_agent_task(agent_name, task)
    
    def get_message_bus(self, company_id: str):
        """Get the message bus for a company (for WebSocket registration)."""
        if company_id in self.companies:
            return self.companies[company_id].message_bus
        return None
    
    def _save_company_data(self, company_id: str, data: dict):
        """Persist company data to disk."""
        try:
            company_dir = os.path.join(self.data_dir, company_id)
            os.makedirs(company_dir, exist_ok=True)
            
            filepath = os.path.join(company_dir, "launch_results.json")
            
            # Make data JSON serializable
            clean_data = self._clean_for_json(data)
            
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(clean_data, f, indent=2, default=str)
            
            logger.info(f"Company data saved: {filepath}")
        except Exception as e:
            logger.error(f"Failed to save company data: {e}")
    
    def _clean_for_json(self, obj):
        """Recursively clean data for JSON serialization."""
        if isinstance(obj, dict):
            return {k: self._clean_for_json(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._clean_for_json(item) for item in obj]
        elif isinstance(obj, (str, int, float, bool)) or obj is None:
            return obj
        else:
            return str(obj)
