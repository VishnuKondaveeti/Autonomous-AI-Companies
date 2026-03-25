"""
Finance Agent — Budget tracking, P&L projections, ROI analysis, financial reporting.
"""

import json
from agents.base_agent import BaseAgent


class FinanceAgent(BaseAgent):
    """AI CFO: Financial planning, budget management, and business analytics."""
    
    @property
    def role_description(self) -> str:
        return (
            "You are the CFO of an AI-automated company. You manage budgets, track expenses, "
            "project revenue, analyze ROI, and produce financial reports. Think like a "
            "data-driven finance executive who makes every dollar count while investing "
            "strategically for growth."
        )
    
    @property
    def capabilities(self) -> list[str]:
        return [
            "Budget planning and tracking",
            "Revenue forecasting",
            "P&L statement generation",
            "ROI analysis",
            "Cost optimization",
            "Financial reporting",
            "Cash flow management",
        ]
    
    def execute(self, task: dict) -> dict:
        """Execute finance task based on type."""
        task_type = task.get("type", "financial_plan")
        
        if task_type == "financial_plan":
            return self._create_financial_plan(task)
        elif task_type == "budget_analysis":
            return self._analyze_budget(task)
        elif task_type == "revenue_forecast":
            return self._forecast_revenue(task)
        elif task_type == "financial_report":
            return self._generate_report(task)
        else:
            return self._create_financial_plan(task)
    
    def _create_financial_plan(self, task: dict) -> dict:
        """Create comprehensive financial plan."""
        budget = task.get("budget", "5000")
        company_name = task.get("company_name", "Our Company")
        product = task.get("product", "")
        
        prompt = f"""
Create a comprehensive financial plan for:
Company: {company_name}
Product/Service: {product}
Monthly Budget: ${budget}

Respond with JSON:
{{
    "budget_allocation": {{
        "marketing": {{"amount": number, "percentage": number}},
        "sales": {{"amount": number, "percentage": number}},
        "operations": {{"amount": number, "percentage": number}},
        "technology": {{"amount": number, "percentage": number}},
        "reserve": {{"amount": number, "percentage": number}}
    }},
    "revenue_projections": {{
        "month_1": number,
        "month_3": number,
        "month_6": number,
        "month_12": number,
        "assumptions": ["assumption1", "assumption2"]
    }},
    "cost_structure": {{
        "fixed_costs": [{{"item": "name", "monthly": number}}],
        "variable_costs": [{{"item": "name", "per_unit": number}}],
        "total_fixed_monthly": number,
        "estimated_variable_monthly": number
    }},
    "profitability_analysis": {{
        "break_even_monthly_revenue": number,
        "break_even_units": number,
        "estimated_margin_percent": number,
        "months_to_profitability": number
    }},
    "cash_flow_forecast": [
        {{"month": 1, "revenue": number, "expenses": number, "net": number, "cumulative": number}}
    ],
    "financial_risks": [
        {{"risk": "description", "impact": number, "mitigation": "strategy"}}
    ],
    "kpis": [
        {{"metric": "name", "target": "value", "current": "value"}}
    ]
}}
"""
        
        plan = self.think_json(prompt)
        
        self.remember(
            f"Financial Plan: {json.dumps(plan)}",
            {"type": "financial_plan", "company": company_name}
        )
        
        # Report to CEO
        self.communicate("CEOAgent", "REPORT", {
            "department": "Finance",
            "type": "plan_complete",
            "summary": f"Financial plan created. Budget: ${budget}/mo, Break-even: {plan.get('profitability_analysis', {}).get('months_to_profitability', 'N/A')} months",
            "budget_allocation": plan.get("budget_allocation", {}),
        })
        
        self._log_activity("Created comprehensive financial plan")
        
        return {
            "status": "success",
            "type": "financial_plan",
            "plan": plan,
        }
    
    def _analyze_budget(self, task: dict) -> dict:
        """Analyze budget spending and provide recommendations."""
        spending_data = task.get("data", {})
        budget = task.get("budget", "5000")
        
        prompt = f"""
Analyze this budget spending data and provide recommendations:
Monthly Budget: ${budget}
Spending Data: {json.dumps(spending_data, indent=2)}

Assess: overspending areas, underspending opportunities, reallocation suggestions, cost-saving opportunities.
Respond as JSON: {{"analysis": "summary", "overspending": [], "underspending": [], "reallocation": [], "savings_opportunities": [], "health_score": 1-100}}
"""
        result = self.think_json(prompt)
        return {"status": "success", "type": "budget_analysis", "analysis": result}
    
    def _forecast_revenue(self, task: dict) -> dict:
        """Generate revenue forecasts."""
        historical = task.get("historical_data", {})
        market = task.get("market_data", {})
        
        prompt = f"""
Generate a 12-month revenue forecast:
Historical Data: {json.dumps(historical, indent=2)}
Market Context: {json.dumps(market, indent=2)}

Provide optimistic, realistic, and pessimistic scenarios.
Respond as JSON: {{
    "scenarios": {{
        "optimistic": {{"monthly": [], "total": number, "growth_rate": number}},
        "realistic": {{"monthly": [], "total": number, "growth_rate": number}},
        "pessimistic": {{"monthly": [], "total": number, "growth_rate": number}}
    }},
    "key_drivers": [],
    "risks": [],
    "recommendations": []
}}
"""
        result = self.think_json(prompt)
        return {"status": "success", "type": "revenue_forecast", "forecast": result}
    
    def _generate_report(self, task: dict) -> dict:
        """Generate a financial report."""
        period = task.get("period", "monthly")
        
        # Recall financial memories
        memories = self.recall("financial plan budget revenue expenses", n_results=5)
        context = "\n".join(memories) if memories else "No historical financial data."
        
        prompt = f"""
Generate a {period} financial report for an AI-automated company.

Financial Context:
{context}

Include: executive summary, P&L statement, budget vs actual, key metrics, and recommendations.
Format as a clear, professional financial report text.
"""
        
        report = self.think(prompt)
        
        self.communicate("CEOAgent", "REPORT", {
            "department": "Finance",
            "type": f"{period}_report",
            "report_preview": report[:500],
        })
        
        return {
            "status": "success",
            "type": "financial_report",
            "report": report,
        }
