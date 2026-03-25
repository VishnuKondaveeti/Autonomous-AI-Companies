"""
Base agent class for all AI agents in the Autonomous AI Companies platform.
Provides: LLM thinking, inter-agent communication, ChromaDB memory, state management.
"""

import uuid
import time
from abc import ABC, abstractmethod
from typing import Optional, Any
from datetime import datetime

from agents.llm_client import LLMClient
from logs.logger import get_logger
from config.settings import settings


class AgentState:
    """Tracks the current state of an agent."""
    IDLE = "idle"
    THINKING = "thinking"
    EXECUTING = "executing"
    COMMUNICATING = "communicating"
    WAITING = "waiting"
    ERROR = "error"
    PAUSED = "paused"


class BaseAgent(ABC):
    """
    Abstract base class for all AI agents.
    
    Every agent can:
    - think()      → reason using LLM
    - communicate() → send messages to other agents via message bus
    - remember()   → store knowledge in ChromaDB
    - recall()     → retrieve knowledge from ChromaDB
    - execute()    → perform primary task (subclass implements)
    """
    
    def __init__(self, company_id: str, message_bus=None, memory_store=None):
        self.agent_id = str(uuid.uuid4())[:8]
        self.name = self.__class__.__name__
        self.company_id = company_id
        self.logger = get_logger(self.name)
        self.state = AgentState.IDLE
        self.message_bus = message_bus
        self.memory_store = memory_store
        self.activity_log = []
        self.created_at = datetime.now().isoformat()
        
        # LLM client with agent-specific temperature
        agent_type = self.name.replace("Agent", "").lower()
        self.temperature = settings.agents.TEMPERATURES.get(agent_type, 0.7)
        self.llm = LLMClient()
        
        self.logger.info(f"Agent {self.name} [{self.agent_id}] initialized for company {company_id}")
    
    @property
    @abstractmethod
    def role_description(self) -> str:
        """Return the agent's role description for system prompts."""
        pass
    
    @property
    @abstractmethod
    def capabilities(self) -> list[str]:
        """Return list of agent capabilities."""
        pass
    
    @abstractmethod
    def execute(self, task: dict) -> dict:
        """Execute the agent's primary task. Must be implemented by subclasses."""
        pass
    
    def _set_state(self, state: str):
        """Update agent state and log it."""
        old_state = self.state
        self.state = state
        self._log_activity(f"State: {old_state} → {state}")
    
    def _log_activity(self, activity: str):
        """Add an activity to the agent's log."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.name,
            "agent_id": self.agent_id,
            "activity": activity,
            "state": self.state,
        }
        self.activity_log.append(entry)
        
        # Notify via message bus if available (for real-time UI updates)
        if self.message_bus:
            self.message_bus.publish({
                "type": "ACTIVITY",
                "source": self.name,
                "data": entry,
                "company_id": self.company_id,
            })
    
    def think(self, prompt: str, context: str = "") -> str:
        """Use LLM to reason about a task."""
        self._set_state(AgentState.THINKING)
        self.logger.info(f"Thinking: {prompt[:100]}...")
        
        system_prompt = (
            f"You are the {self.name} of an AI-run company.\n"
            f"Role: {self.role_description}\n"
            f"Capabilities: {', '.join(self.capabilities)}\n\n"
            f"Company Context:\n{context}\n\n"
            f"Respond with clear, actionable, business-relevant output. "
            f"Be specific with numbers, timelines, and strategies."
        )
        
        try:
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=self.temperature,
            )
            self._log_activity(f"Thought about: {prompt[:80]}")
            return response
        except Exception as e:
            self.logger.error(f"Thinking failed: {e}")
            self._set_state(AgentState.ERROR)
            return f"Error during reasoning: {e}"
    
    def think_json(self, prompt: str, context: str = "") -> dict:
        """Use LLM to generate structured JSON output."""
        self._set_state(AgentState.THINKING)
        
        system_prompt = (
            f"You are the {self.name} of an AI-run company.\n"
            f"Role: {self.role_description}\n\n"
            f"Company Context:\n{context}\n\n"
        )
        
        try:
            result = self.llm.generate_json(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=self.temperature,
            )
            self._log_activity(f"Generated structured output for: {prompt[:80]}")
            return result
        except Exception as e:
            self.logger.error(f"JSON thinking failed: {e}")
            return {"error": str(e)}
    
    def communicate(self, target: str, message_type: str, content: Any):
        """Send a message to another agent via the message bus."""
        if not self.message_bus:
            self.logger.warning("No message bus available for communication")
            return
        
        self._set_state(AgentState.COMMUNICATING)
        
        message = {
            "id": str(uuid.uuid4())[:8],
            "type": message_type,
            "source": self.name,
            "target": target,
            "content": content,
            "company_id": self.company_id,
            "timestamp": datetime.now().isoformat(),
        }
        
        self.message_bus.publish(message)
        self._log_activity(f"Sent {message_type} to {target}")
        self.logger.info(f"→ {target}: [{message_type}] {str(content)[:100]}")
    
    def remember(self, content: str, metadata: Optional[dict] = None):
        """Store knowledge in shared memory (ChromaDB)."""
        if not self.memory_store:
            self.logger.warning("No memory store available")
            return
        
        meta = metadata or {}
        meta.update({
            "agent": self.name,
            "company_id": self.company_id,
            "timestamp": datetime.now().isoformat(),
        })
        
        self.memory_store.store(
            content=content,
            metadata=meta,
            collection_name=f"company_{self.company_id}",
        )
        self._log_activity(f"Stored memory: {content[:60]}")
    
    def recall(self, query: str, n_results: int = 5) -> list[str]:
        """Retrieve relevant knowledge from shared memory."""
        if not self.memory_store:
            return []
        
        results = self.memory_store.query(
            query=query,
            collection_name=f"company_{self.company_id}",
            n_results=n_results,
        )
        self._log_activity(f"Recalled {len(results)} memories for: {query[:60]}")
        return results
    
    def safe_execute(self, task: dict) -> dict:
        """Execute with error handling and state management."""
        try:
            self._set_state(AgentState.EXECUTING)
            self.logger.info(f"Executing task: {task.get('description', 'unnamed')[:100]}")
            
            start_time = time.time()
            result = self.execute(task)
            elapsed = round(time.time() - start_time, 2)
            
            result["execution_time"] = elapsed
            result["agent"] = self.name
            result["agent_id"] = self.agent_id
            
            self._set_state(AgentState.IDLE)
            self.logger.info(f"Task completed in {elapsed}s")
            
            return result
            
        except Exception as e:
            self._set_state(AgentState.ERROR)
            self.logger.error(f"Execution failed: {e}")
            return {
                "status": "error",
                "agent": self.name,
                "agent_id": self.agent_id,
                "error": str(e),
            }
    
    def get_status(self) -> dict:
        """Return current agent status for dashboard."""
        return {
            "name": self.name,
            "agent_id": self.agent_id,
            "state": self.state,
            "company_id": self.company_id,
            "recent_activities": self.activity_log[-10:],
            "total_activities": len(self.activity_log),
            "created_at": self.created_at,
        }
