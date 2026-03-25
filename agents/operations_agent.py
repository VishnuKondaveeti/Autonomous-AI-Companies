"""
Operations Agent — Workflow management, inter-agent coordination, system health monitoring.
"""

import json
from agents.base_agent import BaseAgent


class OperationsAgent(BaseAgent):
    """AI Operations Manager: Workflows, coordination, system health, efficiency."""
    
    @property
    def role_description(self) -> str:
        return (
            "You are the Operations Manager of an AI-automated company. You manage workflows, "
            "coordinate between departments, monitor system health, optimize processes, and "
            "ensure smooth day-to-day operations. Think like a Six Sigma black belt who "
            "obsesses over efficiency and quality."
        )
    
    @property
    def capabilities(self) -> list[str]:
        return [
            "Workflow design and optimization",
            "Inter-department coordination",
            "Process automation",
            "Quality assurance",
            "Resource allocation",
            "Operational reporting",
            "Risk management",
        ]
    
    def execute(self, task: dict) -> dict:
        """Execute operations task based on type."""
        task_type = task.get("type", "operations_plan")
        
        if task_type == "operations_plan":
            return self._create_operations_plan(task)
        elif task_type == "workflow":
            return self._design_workflow(task)
        elif task_type == "health_check":
            return self._system_health_check(task)
        elif task_type == "optimize":
            return self._optimize_operations(task)
        else:
            return self._create_operations_plan(task)
    
    def _create_operations_plan(self, task: dict) -> dict:
        """Create comprehensive operations plan for the company."""
        company_name = task.get("company_name", "Our Company")
        product = task.get("product", "")
        
        prompt = f"""
Create a comprehensive operations plan for an AI-automated company:
Company: {company_name}
Product/Service: {product}

Respond with JSON:
{{
    "operational_framework": "Description of the operational framework",
    "workflows": [
        {{
            "name": "Workflow Name",
            "description": "What it does",
            "trigger": "What triggers it",
            "steps": [
                {{"step": 1, "action": "description", "responsible_agent": "AgentName", "duration_minutes": number}}
            ],
            "frequency": "how often it runs",
            "priority": "high/medium/low"
        }}
    ],
    "automation_opportunities": [
        {{"process": "name", "current_state": "manual/semi-auto", "proposed_automation": "how to automate", "time_saved_hours": number}}
    ],
    "quality_metrics": [
        {{"metric": "name", "target": "value", "measurement_method": "how"}}
    ],
    "risk_register": [
        {{"risk": "description", "probability": "high/medium/low", "impact": "high/medium/low", "mitigation": "plan"}}
    ],
    "resource_allocation": {{
        "marketing_capacity": "percentage",
        "sales_capacity": "percentage",
        "development_capacity": "percentage",
        "support_capacity": "percentage"
    }},
    "daily_operations_schedule": [
        {{"time": "HH:MM", "task": "description", "responsible": "agent/department"}}
    ]
}}
"""
        
        plan = self.think_json(prompt)
        
        self.remember(
            f"Operations Plan: {json.dumps(plan)}",
            {"type": "operations_plan", "company": company_name}
        )
        
        # Report to CEO
        self.communicate("CEOAgent", "REPORT", {
            "department": "Operations",
            "type": "plan_complete",
            "summary": f"Operations plan created with {len(plan.get('workflows', []))} workflows",
            "risks": len(plan.get("risk_register", [])),
        })
        
        self._log_activity("Created comprehensive operations plan")
        
        return {
            "status": "success",
            "type": "operations_plan",
            "plan": plan,
        }
    
    def _design_workflow(self, task: dict) -> dict:
        """Design a specific workflow."""
        workflow_name = task.get("workflow_name", "")
        description = task.get("description", "")
        
        prompt = f"""
Design a detailed workflow:
Name: {workflow_name}
Description: {description}

Include: trigger conditions, step-by-step process, responsible agents, decision points, error handling, success criteria.
Respond as JSON with key "workflow" containing the complete workflow definition.
"""
        result = self.think_json(prompt)
        return {"status": "success", "type": "workflow", "workflow": result}
    
    def _system_health_check(self, task: dict) -> dict:
        """Generate system health check report."""
        agent_statuses = task.get("agent_statuses", {})
        
        prompt = f"""
Generate a system health report based on:
Agent Statuses: {json.dumps(agent_statuses, indent=2)}

Assess: overall system health, agent performance, bottlenecks, recommendations.
Respond as JSON: {{"overall_health": "healthy/degraded/critical", "score": 1-100, "agent_health": {{}}, "bottlenecks": [], "recommendations": [], "alerts": []}}
"""
        result = self.think_json(prompt)
        return {"status": "success", "type": "health_check", "report": result}
    
    def _optimize_operations(self, task: dict) -> dict:
        """Analyze and optimize current operations."""
        current_data = task.get("data", {})
        
        prompt = f"""
Analyze current operations and provide optimization recommendations:
Current Data: {json.dumps(current_data, indent=2)}

Focus on: process efficiency, cost reduction, quality improvement, speed optimization.
Respond as JSON: {{"optimizations": [{{"area": "name", "current": "state", "proposed": "improvement", "expected_impact": "description", "effort": "low/medium/high"}}], "priority_order": [], "estimated_savings_percent": number}}
"""
        result = self.think_json(prompt)
        return {"status": "success", "type": "optimization", "recommendations": result}
