"""
Pydantic models for API requests, responses, and data schemas.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ─── Request Models ───

class CompanyCreateRequest(BaseModel):
    """Request to create a new AI-run company."""
    company_name: str = Field(..., description="Name of the company", min_length=1)
    product: str = Field(..., description="Product or service description")
    audience: str = Field(..., description="Target audience description")
    budget: str = Field(default="5000", description="Monthly budget in USD")
    template: str = Field(default="general", description="Company template: general, ecommerce, saas, agency, consulting, content_creator")


class AgentTaskRequest(BaseModel):
    """Request to execute a specific agent task."""
    agent_name: str = Field(..., description="Target agent name")
    task_type: str = Field(..., description="Type of task to execute")
    parameters: dict = Field(default_factory=dict, description="Task parameters")


class CustomerMessageRequest(BaseModel):
    """Request for AI customer service."""
    message: str = Field(..., description="Customer message")
    context: str = Field(default="", description="Additional context")


# ─── Response Models ───

class AgentStatusResponse(BaseModel):
    """Agent status for dashboard."""
    name: str
    agent_id: str
    state: str
    company_id: str
    recent_activities: list[dict] = []
    total_activities: int = 0
    created_at: str = ""


class CompanyStatusResponse(BaseModel):
    """Company status overview."""
    company_id: str
    company_name: str
    state: str
    created_at: str
    agent_count: int = 5
    total_messages: int = 0


class DashboardResponse(BaseModel):
    """Full dashboard data."""
    company_id: str
    company_name: str
    state: str
    created_at: str
    agents: dict = {}
    message_stats: dict = {}
    recent_messages: list[dict] = []
    execution_log: list[dict] = []
    reports: dict = {}


class MessageResponse(BaseModel):
    """API response wrapper."""
    status: str = "success"
    message: str = ""
    data: Optional[dict] = None
