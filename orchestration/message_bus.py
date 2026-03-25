"""
Event-driven message bus for inter-agent communication.
Supports pub/sub pattern with message history for audit trail.
"""

import uuid
from datetime import datetime
from typing import Callable, Optional
from collections import defaultdict
from logs.logger import get_logger

logger = get_logger("MessageBus")


class Message:
    """A message in the agent communication bus."""
    
    def __init__(self, msg_type: str, source: str, content: dict,
                 target: str = "broadcast", company_id: str = ""):
        self.id = str(uuid.uuid4())[:8]
        self.type = msg_type
        self.source = source
        self.target = target
        self.content = content
        self.company_id = company_id
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.type,
            "source": self.source,
            "target": self.target,
            "content": self.content,
            "company_id": self.company_id,
            "timestamp": self.timestamp,
        }


class MessageBus:
    """
    Pub/sub message bus for AI agent coordination.
    
    Message Types:
    - TASK:         Work assignment from one agent to another
    - REPORT:       Status/results report from agent to CEO/Orchestrator
    - ALERT:        Urgent notification requiring attention
    - DECISION:     Strategic decision made by CEO
    - DATA_REQUEST: Request for data from another agent
    - ACTIVITY:     Real-time activity update (for dashboard)
    """
    
    VALID_TYPES = {"TASK", "REPORT", "ALERT", "DECISION", "DATA_REQUEST", "ACTIVITY"}
    
    def __init__(self):
        self._subscribers: dict[str, list[Callable]] = defaultdict(list)
        self._message_history: list[dict] = []
        self._ws_callbacks: list[Callable] = []  # WebSocket callbacks for real-time UI
        logger.info("Message Bus initialized")
    
    def subscribe(self, agent_name: str, callback: Callable):
        """Subscribe an agent to receive messages targeted at them."""
        self._subscribers[agent_name].append(callback)
        logger.info(f"Agent '{agent_name}' subscribed to message bus")
    
    def subscribe_all(self, callback: Callable):
        """Subscribe to ALL messages (for orchestrator/dashboard)."""
        self._subscribers["__all__"].append(callback)
    
    def register_ws_callback(self, callback: Callable):
        """Register a WebSocket callback for real-time UI updates."""
        self._ws_callbacks.append(callback)
        logger.info("WebSocket callback registered")
    
    def unregister_ws_callback(self, callback: Callable):
        """Remove a WebSocket callback."""
        if callback in self._ws_callbacks:
            self._ws_callbacks.remove(callback)
    
    def publish(self, message: dict):
        """Publish a message to the bus."""
        msg_type = message.get("type", "UNKNOWN")
        source = message.get("source", "Unknown")
        target = message.get("target", "broadcast")
        
        # Create message record
        msg = Message(
            msg_type=msg_type,
            source=source,
            content=message.get("content", message.get("data", {})),
            target=target,
            company_id=message.get("company_id", ""),
        )
        
        msg_dict = msg.to_dict()
        self._message_history.append(msg_dict)
        
        # Log the message
        if msg_type != "ACTIVITY":  # Don't spam activity logs
            logger.info(f"📨 [{msg_type}] {source} → {target}")
        
        # Deliver to target subscribers
        if target != "broadcast" and target in self._subscribers:
            for callback in self._subscribers[target]:
                try:
                    callback(msg_dict)
                except Exception as e:
                    logger.error(f"Subscriber error ({target}): {e}")
        
        # Deliver to broadcast subscribers
        for callback in self._subscribers.get("__all__", []):
            try:
                callback(msg_dict)
            except Exception as e:
                logger.error(f"Broadcast subscriber error: {e}")
        
        # Send to WebSocket clients (for real-time dashboard)
        for ws_callback in self._ws_callbacks:
            try:
                ws_callback(msg_dict)
            except Exception as e:
                logger.error(f"WebSocket callback error: {e}")
    
    def get_history(
        self,
        company_id: Optional[str] = None,
        msg_type: Optional[str] = None,
        source: Optional[str] = None,
        limit: int = 50,
    ) -> list[dict]:
        """Get message history with optional filters."""
        history = self._message_history
        
        if company_id:
            history = [m for m in history if m.get("company_id") == company_id]
        if msg_type:
            history = [m for m in history if m.get("type") == msg_type]
        if source:
            history = [m for m in history if m.get("source") == source]
        
        return history[-limit:]
    
    def get_stats(self) -> dict:
        """Get message bus statistics."""
        type_counts = defaultdict(int)
        agent_counts = defaultdict(int)
        
        for msg in self._message_history:
            type_counts[msg.get("type", "UNKNOWN")] += 1
            agent_counts[msg.get("source", "Unknown")] += 1
        
        return {
            "total_messages": len(self._message_history),
            "by_type": dict(type_counts),
            "by_agent": dict(agent_counts),
            "subscribers": list(self._subscribers.keys()),
            "ws_connections": len(self._ws_callbacks),
        }
