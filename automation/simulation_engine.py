"""
Business Simulation Engine — Sandbox mode for risk-free business testing.
Simulates 30/60/90 day business outcomes based on agent strategies.
"""

import json
import random
from agents.llm_client import LLMClient
from logs.logger import get_logger

logger = get_logger("SimulationEngine")


class SimulationEngine:
    """
    Simulates business outcomes without spending real money.
    Users can test ideas risk-free before committing.
    """
    
    def __init__(self):
        self.llm = LLMClient()
    
    def simulate(self, company_config: dict, strategies: dict, days: int = 30) -> dict:
        """
        Run a full business simulation.
        
        Args:
            company_config: Product, audience, budget info
            strategies: Output from all agents (marketing, sales, finance plans)
            days: Number of days to simulate (30, 60, 90)
        """
        logger.info(f"Running {days}-day business simulation...")
        
        prompt = f"""
You are a business simulation engine. Based on the following company setup and strategies,
simulate realistic business outcomes over {days} days.

COMPANY:
- Product: {company_config.get('product', 'N/A')}
- Audience: {company_config.get('audience', 'N/A')}
- Monthly Budget: ${company_config.get('budget', '5000')}

STRATEGIES DEPLOYED:
{json.dumps(strategies, indent=2, default=str)[:3000]}

Generate a realistic simulation with JSON response:
{{
    "simulation_summary": "2-3 sentence executive summary of simulated outcomes",
    "confidence_level": 75,
    "timeline": [
        {{
            "day": 1,
            "event": "description of what happens",
            "metric_changes": {{"visitors": 0, "leads": 0, "customers": 0, "revenue": 0}}
        }},
        {{
            "day": 7,
            "event": "description",
            "metric_changes": {{"visitors": number, "leads": number, "customers": number, "revenue": number}}
        }},
        {{
            "day": 14,
            "event": "description",
            "metric_changes": {{"visitors": number, "leads": number, "customers": number, "revenue": number}}
        }},
        {{
            "day": {days},
            "event": "description",
            "metric_changes": {{"visitors": number, "leads": number, "customers": number, "revenue": number}}
        }}
    ],
    "cumulative_metrics": {{
        "total_visitors": number,
        "total_leads": number,
        "total_customers": number,
        "total_revenue": number,
        "total_expenses": number,
        "net_profit": number,
        "conversion_rate": number,
        "customer_acquisition_cost": number,
        "roi_percentage": number
    }},
    "scenarios": {{
        "optimistic": {{
            "revenue": number,
            "customers": number,
            "probability": "percentage"
        }},
        "realistic": {{
            "revenue": number,
            "customers": number,
            "probability": "percentage"
        }},
        "pessimistic": {{
            "revenue": number,
            "customers": number,
            "probability": "percentage"
        }}
    }},
    "risk_factors": [
        {{"risk": "description", "probability": "high/medium/low", "impact": "description", "mitigation": "suggestion"}}
    ],
    "pivot_recommendations": [
        {{"trigger": "if this happens", "action": "do this", "expected_outcome": "result"}}
    ],
    "success_probability": number
}}

Be realistic but constructive. Include both wins and challenges.
"""
        
        result = self.llm.generate_json(prompt, temperature=0.6)
        
        if "error" not in result:
            logger.info(f"Simulation complete: {result.get('success_probability', 'N/A')}% success probability")
        
        return {
            "status": "success",
            "simulation_days": days,
            "company": company_config.get("company_name", "AI Company"),
            "results": result,
        }


class AIFounderEngine:
    """
    One-click startup creator — AI Founder Mode.
    Takes a single sentence and creates an entire company plan.
    """
    
    def __init__(self):
        self.llm = LLMClient()
    
    def create_from_idea(self, idea: str) -> dict:
        """
        Create a complete company from a single idea sentence.
        
        Example: "Start a fitness brand for college students"
        → Company name, product, audience, budget, marketing plan, etc.
        """
        logger.info(f"AI Founder Mode: Creating company from idea: {idea}")
        
        prompt = f"""
You are an AI Founder that can create an entire company from a single idea.

IDEA: "{idea}"

Create a complete company setup. Respond with JSON:
{{
    "company_name": "Creative, memorable company name",
    "tagline": "Short catchy tagline",
    "product": "Detailed product/service description (2-3 sentences)",
    "audience": "Detailed target audience description (demographics, psychographics, pain points)",
    "budget": "5000",
    "template": "ecommerce/saas/agency/consulting/content_creator/general",
    "brand_identity": {{
        "tone": "professional/casual/edgy/luxury/friendly",
        "colors": ["primary hex", "secondary hex", "accent hex"],
        "personality_traits": ["trait1", "trait2", "trait3"]
    }},
    "unique_selling_points": ["usp1", "usp2", "usp3"],
    "revenue_streams": ["stream1", "stream2"],
    "initial_products": [
        {{"name": "product name", "price": number, "description": "brief desc"}}
    ],
    "launch_priorities": [
        {{"priority": 1, "task": "description", "department": "marketing/sales/operations/finance"}}
    ],
    "estimated_monthly_revenue": number,
    "elevator_pitch": "30-second pitch for this company"
}}
"""
        
        result = self.llm.generate_json(prompt, temperature=0.8)
        
        if "error" not in result:
            logger.info(f"AI Founder created: {result.get('company_name', 'N/A')}")
        
        return {
            "status": "success",
            "idea": idea,
            "company": result,
        }
