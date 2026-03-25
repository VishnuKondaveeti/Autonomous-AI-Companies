"""
Sales Agent — Customer interaction, lead scoring, sales scripts, and conversion tracking.
"""

import json
from agents.base_agent import BaseAgent


class SalesAgent(BaseAgent):
    """AI Sales Director: Lead management, customer engagement, conversion optimization."""
    
    @property
    def role_description(self) -> str:
        return (
            "You are the Sales Director of an AI-automated company. You handle customer "
            "interactions, score and prioritize leads, create persuasive sales scripts, "
            "manage the sales pipeline, and optimize conversion rates. Think like a top "
            "sales closer who builds genuine relationships."
        )
    
    @property
    def capabilities(self) -> list[str]:
        return [
            "Lead scoring and qualification",
            "Customer conversation handling",
            "Sales script creation",
            "Objection handling",
            "Pipeline management",
            "Conversion optimization",
            "Customer relationship management",
        ]
    
    def execute(self, task: dict) -> dict:
        """Execute sales task based on type."""
        task_type = task.get("type", "sales_strategy")
        
        if task_type == "sales_strategy":
            return self._create_sales_strategy(task)
        elif task_type == "handle_customer":
            return self._handle_customer(task)
        elif task_type == "score_lead":
            return self._score_lead(task)
        elif task_type == "sales_scripts":
            return self._create_sales_scripts(task)
        elif task_type == "pipeline_report":
            return self._pipeline_report(task)
        else:
            return self._create_sales_strategy(task)
    
    def _create_sales_strategy(self, task: dict) -> dict:
        """Create comprehensive sales strategy."""
        product = task.get("product", "")
        audience = task.get("audience", "")
        company_name = task.get("company_name", "Our Company")
        
        prompt = f"""
Create a comprehensive sales strategy for:
Company: {company_name}
Product/Service: {product}
Target Audience: {audience}

Respond with JSON:
{{
    "sales_approach": "Overall sales methodology (consultative/challenger/solution/etc)",
    "ideal_customer_profile": {{
        "demographics": "description",
        "pain_points": ["pain1", "pain2", "pain3"],
        "buying_triggers": ["trigger1", "trigger2"],
        "objections": ["objection1", "objection2", "objection3"]
    }},
    "sales_funnel": [
        {{"stage": "Awareness", "actions": ["action1"], "conversion_target": "percentage"}},
        {{"stage": "Interest", "actions": ["action1"], "conversion_target": "percentage"}},
        {{"stage": "Decision", "actions": ["action1"], "conversion_target": "percentage"}},
        {{"stage": "Action", "actions": ["action1"], "conversion_target": "percentage"}}
    ],
    "pricing_strategy": {{
        "model": "subscription/one-time/freemium",
        "tiers": [{{"name": "tier", "price": number, "features": ["feat1"]}}],
        "recommended_entry_price": number
    }},
    "scripts": {{
        "cold_outreach": "Full cold email/message script",
        "discovery_call": "Full discovery call script",
        "closing": "Full closing script",
        "objection_handling": {{"objection": "response"}}
    }},
    "kpis": [
        {{"metric": "name", "target": "value"}}
    ],
    "30_day_targets": {{
        "leads_generated": number,
        "conversations": number,
        "demos_booked": number,
        "deals_closed": number,
        "revenue_target": number
    }}
}}
"""
        
        strategy = self.think_json(prompt)
        
        self.remember(
            f"Sales Strategy: {json.dumps(strategy)}",
            {"type": "sales_strategy", "company": company_name}
        )
        
        # Report to CEO
        self.communicate("CEOAgent", "REPORT", {
            "department": "Sales",
            "type": "strategy_complete",
            "summary": f"Sales strategy created with {strategy.get('sales_approach', 'N/A')} methodology",
            "targets": strategy.get("30_day_targets", {}),
        })
        
        self._log_activity("Created comprehensive sales strategy")
        
        return {
            "status": "success",
            "type": "sales_strategy",
            "strategy": strategy,
        }
    
    def _handle_customer(self, task: dict) -> dict:
        """Handle a customer interaction/inquiry."""
        customer_message = task.get("message", "")
        customer_context = task.get("context", "")
        
        # Recall relevant product and sales info
        memories = self.recall(f"product info sales strategy {customer_message}", n_results=3)
        knowledge = "\n".join(memories) if memories else "Standard product information."
        
        prompt = f"""
A potential customer has reached out. Respond professionally and persuasively.

Customer Message: "{customer_message}"
Customer Context: {customer_context}
Product Knowledge: {knowledge}

Provide a helpful, friendly response that:
1. Addresses their question/concern directly
2. Highlights relevant product benefits
3. Moves them toward a purchase decision
4. Includes a clear call-to-action

Also score this lead (1-100) and classify their buying stage.

Respond as JSON: {{"response": "text", "lead_score": number, "buying_stage": "awareness/interest/decision/action", "follow_up_action": "next step"}}
"""
        
        result = self.think_json(prompt)
        return {"status": "success", "type": "customer_response", "result": result}
    
    def _score_lead(self, task: dict) -> dict:
        """Score and qualify a lead."""
        lead_info = task.get("lead", {})
        
        prompt = f"""
Score this lead and provide qualification assessment:
Lead Info: {json.dumps(lead_info, indent=2)}

Respond as JSON: {{"score": 1-100, "qualification": "hot/warm/cold", "reasoning": "why", "recommended_action": "what to do", "estimated_deal_value": number}}
"""
        result = self.think_json(prompt)
        return {"status": "success", "type": "lead_score", "result": result}
    
    def _create_sales_scripts(self, task: dict) -> dict:
        """Generate sales scripts for different scenarios."""
        product = task.get("product", "")
        audience = task.get("audience", "")
        
        prompt = f"""
Create sales scripts for these scenarios for selling {product} to {audience}:

1. Cold email outreach
2. LinkedIn DM approach
3. Discovery call opening
4. Product demo walkthrough
5. Closing the deal
6. Follow-up after no response

Respond as JSON with key "scripts" containing list of: {{"scenario": "name", "script": "full script text", "tips": ["tip"]}}
"""
        result = self.think_json(prompt)
        return {"status": "success", "type": "sales_scripts", "scripts": result}
    
    def _pipeline_report(self, task: dict) -> dict:
        """Generate sales pipeline report."""
        prompt = """
Generate a mock sales pipeline report showing:
- Total leads in pipeline
- Leads by stage (awareness, interest, decision, action)
- Conversion rates between stages
- Estimated pipeline value
- Top opportunities
- Bottlenecks and recommendations

Respond as JSON with keys: pipeline_summary, leads_by_stage, conversion_rates, pipeline_value, top_opportunities, recommendations.
"""
        result = self.think_json(prompt)
        
        self.communicate("CEOAgent", "REPORT", {
            "department": "Sales",
            "type": "pipeline_report",
            "data": result,
        })
        
        return {"status": "success", "type": "pipeline_report", "report": result}
