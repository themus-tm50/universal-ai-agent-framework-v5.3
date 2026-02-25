"""
Agent Orchestrator
Version: 5.3.1
Author: Surasak Srisa-ard

Multi-agent orchestration with:
- Message routing
- Task delegation
- Agent discovery
- Conflict resolution
"""
import asyncio
import logging
from typing import Dict, Any, List, Optional, Callable
from enum import Enum
from dataclasses import dataclass
from datetime import datetime

from ..core.policy_registry import PolicyRegistry
from ..core.audit_logger import AuditLogger
from ..core.agent_isolation import AgentIsolationService
from ..core.escalation_service import EscalationService

logger = logging.getLogger("agent_orchestrator")

class MessageType(Enum):
    """Message types for agent communication"""
    TASK = "task"
    EVENT = "event"
    COMMAND = "command"
    RESPONSE = "response"
    HEARTBEAT = "heartbeat"
    ERROR = "error"

class AgentStatus(Enum):
    """Agent status"""
    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"
    ERROR = "error"

@dataclass
class AgentCapability:
    """Agent capability definition"""
    name: str
    version: str
    actions: List[str]
    resources: List[str]

@dataclass
class TaskMessage:
    """Task message for agent communication"""
    message_id: str
    message_type: MessageType
    source_agent: str
    target_agent: Optional[str]
    task_type: str
    payload: Dict[str, Any]
    timestamp: datetime
    correlation_id: Optional[str] = None
    priority: int = 3

@dataclass
class DelegationChain:
    """Task delegation chain"""
    task_id: str
    original_agent: str
    current_agent: str
    delegation_history: List[Dict[str, Any]]
    depth: int = 0

class AgentOrchestrator:
    """
    Multi-agent orchestration service.
    Manages agent registration, message routing, and task delegation.
    """
    
    def __init__(self,
                 policy_registry: PolicyRegistry,
                 audit_logger: AuditLogger,
                 isolation_service: AgentIsolationService,
                 escalation_service: EscalationService):
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.isolation_service = isolation_service
        self.escalation_service = escalation_service
        
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.message_handlers: Dict[str, Callable] = {}
        self.running = False
        self.delegation_chains: Dict[str, DelegationChain] = {}
        self.recent_tasks: List[Dict] = []
        self.max_recent_tasks = 100
    
    def register_agent(self,
                      agent_id: str,
                      agent_type: str,
                      capabilities: List[AgentCapability],
                      message_handler: Callable[[TaskMessage], None]):
        """
        Register an agent with the orchestrator
        
        Args:
            agent_id: Unique agent identifier
            agent_type: Type of agent
            capabilities: List of agent capabilities
            message_handler: Callback for message handling
        """
        self.agents[agent_id] = {
            "agent_id": agent_id,
            "agent_type": agent_type,
            "capabilities": capabilities,
            "status": AgentStatus.IDLE,
            "message_handler": message_handler,
            "registered_at": datetime.utcnow(),
            "last_heartbeat": datetime.utcnow()
        }
        
        self.message_handlers[agent_id] = message_handler
        
        logger.info(f"Registered agent {agent_id} of type {agent_type}")
    
    def unregister_agent(self, agent_id: str):
        """Unregister an agent"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            del self.message_handlers[agent_id]
            logger.info(f"Unregistered agent {agent_id}")
    
    async def send_message(self, message: TaskMessage) -> bool:
        """
        Send a message to target agent
        
        Args:
            message: Task message to send
        
        Returns:
            bool: True if message was sent successfully
        """
        # Check isolation boundaries
        if message.target_agent:
            can_communicate = self.isolation_service.can_communicate(
                message.source_agent,
                message.target_agent
            )
            
            if not can_communicate:
                logger.warning(
                    f"Communication blocked between {message.source_agent} "
                    f"and {message.target_agent}"
                )
                return False
        
        # Add to message queue
        await self.message_queue.put(message)
        
        # Log message
        await self.audit_logger.log(
            actor_type="AI_AGENT",
            actor_id=message.source_agent,
            action="message_sent",
            action_category="EXECUTE",
            resource_type="agent_message",
            resource_id=message.message_id,
            after_state={
                "message_type": message.message_type.value,
                "target_agent": message.target_agent,
                "task_type": message.task_type
            }
        )
        
        return True
    
    async def route_message(self, message: TaskMessage):
        """Route message to appropriate handler"""
        if message.target_agent and message.target_agent in self.message_handlers:
            # Direct message to specific agent
            handler = self.message_handlers[message.target_agent]
            try:
                await handler(message)
            except Exception as e:
                logger.error(f"Error handling message {message.message_id}: {e}")
                
                # Send error response
                error_message = TaskMessage(
                    message_id=f"ERR-{message.message_id}",
                    message_type=MessageType.ERROR,
                    source_agent="orchestrator",
                    target_agent=message.source_agent,
                    task_type="error",
                    payload={"error": str(e), "original_message": message.message_id},
                    timestamp=datetime.utcnow(),
                    correlation_id=message.message_id
                )
                await self.send_message(error_message)
        else:
            # Broadcast or find suitable agent
            await self._broadcast_message(message)
    
    async def _broadcast_message(self, message: TaskMessage):
        """Broadcast message to all suitable agents"""
        suitable_agents = self._find_suitable_agents(message.task_type)
        
        for agent_id in suitable_agents:
            if agent_id != message.source_agent:
                handler = self.message_handlers.get(agent_id)
                if handler:
                    try:
                        await handler(message)
                    except Exception as e:
                        logger.error(f"Error broadcasting to {agent_id}: {e}")
    
    def _find_suitable_agents(self, task_type: str) -> List[str]:
        """Find agents capable of handling a task type"""
        suitable = []
        
        for agent_id, agent_info in self.agents.items():
            if agent_info["status"] == AgentStatus.OFFLINE:
                continue
            
            for capability in agent_info["capabilities"]:
                if task_type in capability.actions:
                    suitable.append(agent_id)
                    break
        
        return suitable
    
    async def delegate_task(self,
                           task_id: str,
                           source_agent: str,
                           target_agent: str,
                           task_type: str,
                           payload: Dict[str, Any]) -> bool:
        """
        Delegate a task from one agent to another
        
        Args:
            task_id: Unique task identifier
            source_agent: Delegating agent
            target_agent: Target agent for delegation
            task_type: Type of task
            payload: Task payload
        
        Returns:
            bool: True if delegation was successful
        """
        # Check if delegation is allowed
        source_boundary = self.isolation_service.get_agent_boundary(source_agent)
        if not source_boundary or Capability.DELEGATE not in source_boundary.capabilities:
            logger.warning(f"Agent {source_agent} does not have delegation capability")
            return False
        
        # Check isolation boundaries
        can_communicate = self.isolation_service.can_communicate(source_agent, target_agent)
        if not can_communicate:
            logger.warning(f"Delegation blocked: {source_agent} cannot communicate with {target_agent}")
            return False
        
        # Track delegation chain
        if task_id not in self.delegation_chains:
            self.delegation_chains[task_id] = DelegationChain(
                task_id=task_id,
                original_agent=source_agent,
                current_agent=target_agent,
                delegation_history=[],
                depth=0
            )
        
        chain = self.delegation_chains[task_id]
        chain.delegation_history.append({
            "from": source_agent,
            "to": target_agent,
            "at": datetime.utcnow().isoformat()
        })
        chain.current_agent = target_agent
        chain.depth += 1
        
        # Check max delegation depth
        max_depth = self.policy_registry.get_policy("orchestration.max_delegation_depth", 5)
        if chain.depth > max_depth:
            logger.error(f"Max delegation depth exceeded for task {task_id}")
            return False
        
        # Create delegation message
        message = TaskMessage(
            message_id=f"DEL-{task_id}-{chain.depth}",
            message_type=MessageType.TASK,
            source_agent=source_agent,
            target_agent=target_agent,
            task_type=task_type,
            payload={
                **payload,
                "delegation_chain": chain.delegation_history,
                "depth": chain.depth
            },
            timestamp=datetime.utcnow(),
            correlation_id=task_id
        )
        
        # Send message
        success = await self.send_message(message)
        
        if success:
            await self.audit_logger.log(
                actor_type="AI_AGENT",
                actor_id=source_agent,
                action="task_delegated",
                action_category="EXECUTE",
                resource_type="task",
                resource_id=task_id,
                after_state={
                    "target_agent": target_agent,
                    "delegation_depth": chain.depth
                }
            )
        
        return success
    
    async def process_heartbeat(self, agent_id: str, status: AgentStatus):
        """Process agent heartbeat"""
        if agent_id not in self.agents:
            logger.warning(f"Heartbeat from unknown agent: {agent_id}")
            return
        
        self.agents[agent_id]["last_heartbeat"] = datetime.utcnow()
        self.agents[agent_id]["status"] = status
        
        # Check for stale agents
        await self._check_stale_agents()
    
    async def _check_stale_agents(self):
        """Check for and handle stale agents"""
        timeout = self.policy_registry.get_policy("orchestration.agent_timeout", 180)
        now = datetime.utcnow()
        
        for agent_id, agent_info in self.agents.items():
            last_heartbeat = agent_info["last_heartbeat"]
            elapsed = (now - last_heartbeat).total_seconds()
            
            if elapsed > timeout and agent_info["status"] != AgentStatus.OFFLINE:
                logger.warning(f"Agent {agent_id} marked as offline (no heartbeat for {elapsed}s)")
                agent_info["status"] = AgentStatus.OFFLINE
                
                await self.audit_logger.log(
                    actor_type="SYSTEM",
                    actor_id="orchestrator",
                    action="agent_offline",
                    action_category="UPDATE",
                    resource_type="agent",
                    resource_id=agent_id,
                    after_state={"last_heartbeat": last_heartbeat.isoformat()}
                )
    
    async def start(self):
        """Start the orchestrator"""
        self.running = True
        logger.info("Agent orchestrator started")
        
        # Start message processing loop
        asyncio.create_task(self._message_loop())
        
        # Start heartbeat monitoring
        asyncio.create_task(self._heartbeat_monitor())
    
    async def stop(self):
        """Stop the orchestrator"""
        self.running = False
        logger.info("Agent orchestrator stopped")
    
    async def _message_loop(self):
        """Main message processing loop"""
        while self.running:
            try:
                message = await asyncio.wait_for(
                    self.message_queue.get(),
                    timeout=1.0
                )
                await self.route_message(message)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Error in message loop: {e}")
    
    async def _heartbeat_monitor(self):
        """Monitor agent heartbeats"""
        while self.running:
            try:
                await self._check_stale_agents()
                await asyncio.sleep(30)  # Check every 30 seconds
            except Exception as e:
                logger.error(f"Error in heartbeat monitor: {e}")
    
    async def get_recent_tasks(self, limit: int = 10) -> List[Dict]:
        """Get recent tasks"""
        return self.recent_tasks[-limit:]
    
    def get_agent_status(self, agent_id: str) -> Optional[Dict]:
        """Get status of an agent"""
        if agent_id not in self.agents:
            return None
        
        agent = self.agents[agent_id]
        return {
            "agent_id": agent_id,
            "agent_type": agent["agent_type"],
            "status": agent["status"].value,
            "capabilities": [
                {
                    "name": cap.name,
                    "version": cap.version,
                    "actions": cap.actions
                }
                for cap in agent["capabilities"]
            ],
            "last_heartbeat": agent["last_heartbeat"].isoformat()
        }
    
    def list_agents(self) -> List[Dict]:
        """List all registered agents"""
        return [
            {
                "agent_id": agent_id,
                "agent_type": info["agent_type"],
                "status": info["status"].value,
                "registered_at": info["registered_at"].isoformat()
            }
            for agent_id, info in self.agents.items()
        ]

__all__ = [
    'AgentOrchestrator',
    'AgentCapability',
    'TaskMessage',
    'MessageType',
    'AgentStatus',
    'DelegationChain'
]
