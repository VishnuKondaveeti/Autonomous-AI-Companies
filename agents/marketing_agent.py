"""
Marketing Agent — Generates campaigns, ad copy, content strategy, and performance analysis.
"""

import json
from agents.base_agent import BaseAgent


class MarketingAgent(BaseAgent):
    """AI Marketing Director: Campaign creation, content strategy, ad optimization."""
    
    @property
    def role_description(self) -> str:
        return (
            "You are the Marketing Director of an AI-automated company. You create compelling "
            "marketing campaigns, generate ad copy, design content calendars, analyze campaign "
            "performance, and optimize marketing spend. Think like a growth hacker who combines "
            "creativity with data-driven decision making."
        )
    
    @property
    def capabilities(self) -> list[str]:
        return [
            "Marketing campaign creation",
            "Ad copy and content generation",
            "Social media strategy",
            "Email marketing sequences",
            "SEO strategy",
            "Brand messaging",
            "Marketing analytics and ROI tracking",
        ]
    
    def execute(self, task: dict) -> dict:
        """Execute marketing task based on type."""
        task_type = task.get("type", "campaign")
        
        if task_type == "campaign":
            return self._create_campaign(task)
        elif task_type == "content_calendar":
            return self._create_content_calendar(task)
        elif task_type == "ad_copy":
            return self._generate_ad_copy(task)
        elif task_type == "analyze_performance":
            return self._analyze_performance(task)
        elif task_type == "full_strategy":
            return self._full_marketing_strategy(task)
        else:
            return self._full_marketing_strategy(task)
    
    def _full_marketing_strategy(self, task: dict) -> dict:
        """Generate a comprehensive marketing strategy."""
        product = task.get("product", "")
        audience = task.get("audience", "")
        budget = task.get("budget", "5000")
        company_name = task.get("company_name", "Our Company")
        
        prompt = f"""
Create a comprehensive marketing strategy for:
Company: {company_name}
Product/Service: {product}
Target Audience: {audience}
Monthly Budget: ${budget}

Respond with JSON:
{{
    "brand_positioning": "How the brand should be positioned in the market",
    "key_messages": ["message1", "message2", "message3"],
    "channels": [
        {{"channel": "name", "strategy": "approach", "budget_percent": number, "expected_reach": number}}
    ],
    "campaigns": [
        {{
            "name": "Campaign Name",
            "objective": "What this campaign achieves",
            "channel": "Where it runs",
            "duration_days": number,
            "budget": number,
            "expected_leads": number,
            "ad_copy": "The actual ad text",
            "cta": "Call to action text"
        }}
    ],
    "content_plan": [
        {{"type": "blog/social/email/video", "topic": "Topic", "frequency": "daily/weekly", "platform": "where"}}
    ],
    "kpis": [
        {{"metric": "name", "target": "value", "timeframe": "period"}}
    ],
    "total_expected_leads": number,
    "estimated_cac": number,
    "estimated_roas": number
}}
"""
        
        strategy = self.think_json(prompt)
        
        self.remember(
            f"Marketing Strategy: {json.dumps(strategy)}",
            {"type": "marketing_strategy", "company": company_name}
        )
        
        # Report to CEO
        self.communicate("CEOAgent", "REPORT", {
            "department": "Marketing",
            "type": "strategy_complete",
            "summary": f"Created {len(strategy.get('campaigns', []))} campaigns targeting {audience}",
            "kpis": strategy.get("kpis", []),
        })
        
        self._log_activity(f"Created marketing strategy with {len(strategy.get('campaigns', []))} campaigns")
        
        return {
            "status": "success",
            "type": "marketing_strategy",
            "strategy": strategy,
        }
    
    def _create_campaign(self, task: dict) -> dict:
        """Create a specific marketing campaign."""
        prompt = f"""
Create a detailed marketing campaign for:
Product: {task.get('product', '')}
Audience: {task.get('audience', '')}
Budget: ${task.get('budget', '1000')}
Channel: {task.get('channel', 'social media')}

Include: ad copy variations, targeting criteria, creative direction, A/B test suggestions.
Respond as JSON with keys: campaign_name, ad_variations (list), targeting, creative_brief, ab_tests.
"""
        result = self.think_json(prompt)
        return {"status": "success", "type": "campaign", "campaign": result}
    
    def _create_content_calendar(self, task: dict) -> dict:
        """Generate a content calendar."""
        prompt = f"""
Create a 30-day content calendar for:
Product: {task.get('product', '')}
Audience: {task.get('audience', '')}
Platforms: {task.get('platforms', 'Instagram, LinkedIn, Twitter, Blog')}

Respond as JSON with key "calendar" containing a list of:
{{"day": number, "platform": "name", "content_type": "type", "topic": "topic", "caption": "full caption text", "hashtags": ["tag1"]}}
"""
        result = self.think_json(prompt)
        return {"status": "success", "type": "content_calendar", "calendar": result}
    
    def _generate_ad_copy(self, task: dict) -> dict:
        """Generate ad copy variations."""
        prompt = f"""
Write 5 compelling ad copy variations for:
Product: {task.get('product', '')}
Audience: {task.get('audience', '')}
Platform: {task.get('platform', 'Facebook')}
Tone: {task.get('tone', 'professional yet friendly')}

Respond as JSON with key "ad_copies" containing list of:
{{"headline": "text", "body": "text", "cta": "text", "hook_type": "emotional/logical/urgency/social_proof/curiosity"}}
"""
        result = self.think_json(prompt)
        return {"status": "success", "type": "ad_copy", "copies": result}
    
    def _analyze_performance(self, task: dict) -> dict:
        """Analyze marketing performance data."""
        data = task.get("performance_data", {})
        
        prompt = f"""
Analyze this marketing performance data and provide optimization recommendations:

{json.dumps(data, indent=2)}

Provide: what's working, what's not, budget reallocation suggestions, new experiment ideas.
"""
        analysis = self.think(prompt)
        
        return {
            "status": "success",
            "type": "performance_analysis",
            "analysis": analysis,
        }
