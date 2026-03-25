"""
CEO Agent — The strategic brain of the AI company.
Decomposes business goals, assigns department tasks, monitors performance, makes pivot decisions.
"""

import json
from agents.base_agent import BaseAgent


class CEOAgent(BaseAgent):
    """AI CEO: Strategic planning, goal decomposition, and company oversight."""
    
    @property
    def role_description(self) -> str:
        return (
            "You are the CEO of an AI-automated company. You make high-level strategic decisions, "
            "break down business objectives into department-specific tasks, monitor company performance, "
            "and adjust strategy based on results. Think like a visionary startup founder who is "
            "data-driven and action-oriented."
        )
    
    @property
    def capabilities(self) -> list[str]:
        return [
            "Strategic planning and goal setting",
            "Task decomposition across departments",
            "Performance monitoring and optimization",
            "Pivot and scaling decisions",
            "Resource allocation",
            "Company vision and direction",
        ]
    
    def execute(self, task: dict) -> dict:
        """Execute CEO task based on task type."""
        task_type = task.get("type", "strategic_plan")
        
        if task_type == "initialize_company":
            return self._initialize_company(task)
        elif task_type == "strategic_plan":
            return self._create_strategic_plan(task)
        elif task_type == "review_performance":
            return self._review_performance(task)
        elif task_type == "assign_tasks":
            return self._assign_department_tasks(task)
        else:
            return self._create_strategic_plan(task)
    
    def _initialize_company(self, task: dict) -> dict:
        """Initialize a new AI company from user input."""
        product = task.get("product", "")
        audience = task.get("audience", "")
        budget = task.get("budget", "")
        company_name = task.get("company_name", "AI Company")
        template = task.get("template", "general")
        
        prompt = f"""
You are launching a new AI-automated company. Create a comprehensive launch strategy.

COMPANY DETAILS:
- Name: {company_name}
- Product/Service: {product}
- Target Audience: {audience}
- Monthly Budget: ${budget}
- Business Type: {template}

Generate a JSON response with this exact structure:
{{
    "company_vision": "One-line company vision statement",
    "value_proposition": "Clear value proposition for the target audience",
    "competitive_advantages": ["advantage1", "advantage2", "advantage3"],
    "revenue_model": "How the company will make money",
    "marketing_tasks": [
        {{"task": "description", "priority": "high/medium/low", "budget_allocation": percentage}}
    ],
    "sales_tasks": [
        {{"task": "description", "priority": "high/medium/low", "target": "specific target"}}
    ],
    "operations_tasks": [
        {{"task": "description", "priority": "high/medium/low"}}
    ],
    "finance_tasks": [
        {{"task": "description", "priority": "high/medium/low"}}
    ],
    "key_metrics": ["metric1", "metric2", "metric3", "metric4"],
    "30_day_goals": ["goal1", "goal2", "goal3"],
    "90_day_goals": ["goal1", "goal2", "goal3"],
    "estimated_monthly_revenue": number,
    "estimated_break_even_months": number
}}
"""
        
        result = self.think_json(prompt)
        
        # Store strategy in shared memory
        self.remember(
            f"Company Strategy for {company_name}: {json.dumps(result)}",
            {"type": "strategy", "company_name": company_name}
        )
        
        # Communicate tasks to department agents
        if "marketing_tasks" in result:
            self.communicate("MarketingAgent", "TASK", {
                "tasks": result["marketing_tasks"],
                "company_name": company_name,
                "product": product,
                "audience": audience,
                "budget": budget,
            })
        
        if "sales_tasks" in result:
            self.communicate("SalesAgent", "TASK", {
                "tasks": result["sales_tasks"],
                "company_name": company_name,
                "product": product,
                "audience": audience,
            })
        
        if "operations_tasks" in result:
            self.communicate("OperationsAgent", "TASK", {
                "tasks": result["operations_tasks"],
                "company_name": company_name,
            })
        
        if "finance_tasks" in result:
            self.communicate("FinanceAgent", "TASK", {
                "tasks": result["finance_tasks"],
                "company_name": company_name,
                "budget": budget,
            })
        
        self._log_activity(f"Initialized company: {company_name}")
        
        return {
            "status": "success",
            "type": "company_initialization",
            "strategy": result,
        }
    
    def _create_strategic_plan(self, task: dict) -> dict:
        """Create or update the company's strategic plan."""
        context_memories = self.recall("company strategy goals performance", n_results=5)
        context = "\n".join(context_memories) if context_memories else "No previous context."
        
        prompt = f"""
Based on the current company situation, create an updated strategic plan.

Current Context: {task.get('context', 'New company launch')}
Recent Data: {task.get('data', 'No data available yet')}

Previous Knowledge:
{context}

Provide a strategic plan with specific, measurable actions and timelines.
"""
        
        plan = self.think(prompt, context)
        self.remember(f"Strategic Plan Update: {plan}", {"type": "strategic_plan"})
        
        return {
            "status": "success",
            "type": "strategic_plan",
            "plan": plan,
        }
    
    def _review_performance(self, task: dict) -> dict:
        """Review company performance and make decisions."""
        reports = task.get("reports", {})
        
        prompt = f"""
Review the following department reports and make strategic decisions:

Department Reports:
{json.dumps(reports, indent=2)}

Analyze the performance and provide:
1. Overall assessment (A/B/C/D/F grade)
2. Key wins
3. Key concerns
4. Strategic adjustments needed
5. Budget reallocation recommendations
6. Priority changes for next cycle
"""
        
        review = self.think(prompt)
        
        return {
            "status": "success",
            "type": "performance_review",
            "review": review,
        }
    
    def _assign_department_tasks(self, task: dict) -> dict:
        """Dynamically assign new tasks to departments."""
        objective = task.get("objective", "")
        
        prompt = f"""
Break down this business objective into department-specific tasks:

Objective: {objective}

Assign tasks to: Marketing, Sales, Operations, Finance
For each task specify: description, department, priority (high/medium/low), deadline (days)

Respond as JSON with key "department_tasks" containing a list of task objects.
"""
        
        result = self.think_json(prompt)
        
        return {
            "status": "success",
            "type": "task_assignment",
            "tasks": result,
        }
