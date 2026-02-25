"""
Escalation Service
Version: 5.3.1
Author: Surasak Srisa-ard

Enterprise escalation matrix with:
- Time-based escalation paths
- Role-based approvers
- Multi-channel notifications
- SLA tracking
"""
import asyncio
import logging
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass
from datetime import datetime, timedelta

from .policy_registry import PolicyRegistry
from .audit_logger import AuditLogger

logger = logging.getLogger("escalation_service")

class EscalationLevel(Enum):
    """Escalation levels"""
    L1 = 1  # First line
    L2 = 2  # Second line
    L3 = 3  # Third line
    L4 = 4  # Executive
    EMERGENCY = 5  # Emergency

class ReviewStatus(Enum):
    """Human review status"""
    PENDING = "PENDING"
    CLAIMED = "CLAIMED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"
    ESCALATED = "ESCALATED"
    TIMEOUT = "TIMEOUT"

@dataclass
class EscalationPath:
    """Defines an escalation path"""
    name: str
    levels: Dict[int, Dict[str, Any]]  # level -> {roles, max_wait, channels}
    timeout_action: str  # APPROVE, REJECT, or ESCALATE

class EscalationService:
    """
    Enterprise escalation service for human-in-the-loop decisions.
    Manages escalation paths and notification channels.
    """
    
    def __init__(self, policy_registry: PolicyRegistry, audit_logger: AuditLogger):
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.escalation_paths: Dict[str, EscalationPath] = {}
        self.active_escalations: Dict[str, Dict] = {}
        self.review_queue: List[Dict] = []
        self._load_escalation_paths()
    
    def _load_escalation_paths(self):
        """Load escalation paths from policy registry"""
        paths_config = self.policy_registry.get_policy("escalation_matrix.paths", [])
        
        for path_config in paths_config:
            path = EscalationPath(
                name=path_config["name"],
                levels=path_config.get("severity_levels", {}),
                timeout_action=path_config.get("timeout_action", "ESCALATE")
            )
            self.escalation_paths[path.name] = path
    
    async def create_human_review(self,
                                   task_type: str,
                                   priority: int,
                                   title: str,
                                   context: Dict[str, Any],
                                   description: Optional[str] = None) -> str:
        """
        Create a human review request
        
        Args:
            task_type: Type of review (design_approval, code_review, etc.)
            priority: Priority level (1-5, 1 being highest)
            title: Review title
            context: Context information
            description: Optional description
        
        Returns:
            review_id: Unique review identifier
        """
        # Generate review ID
        review_id = f"REV-{datetime.utcnow().strftime('%Y%m%d')}-{len(self.review_queue)+1:04d}"
        
        # Get escalation path
        escalation_path = self.escalation_paths.get(task_type)
        if not escalation_path:
            escalation_path = self.escalation_paths.get("default")
        
        # Calculate deadline based on priority
        deadline = self._calculate_deadline(priority, escalation_path)
        
        # Create review entry
        review = {
            "review_id": review_id,
            "task_type": task_type,
            "priority": priority,
            "title": title,
            "description": description,
            "context": context,
            "status": ReviewStatus.PENDING,
            "escalation_path": task_type,
            "escalation_level": EscalationLevel.L1,
            "created_at": datetime.utcnow(),
            "deadline_at": deadline,
            "claimed_by": None,
            "claimed_at": None,
            "completed_at": None,
            "decision": None,
            "notes": None
        }
        
        self.review_queue.append(review)
        
        # Log creation
        await self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="escalation_service",
            action="review_created",
            action_category="CREATE",
            resource_type="human_review",
            resource_id=review_id,
            after_state={
                "task_type": task_type,
                "priority": priority,
                "deadline": deadline.isoformat()
            }
        )
        
        # Send initial notifications
        await self._send_notifications(review, "created")
        
        return review_id
    
    def _calculate_deadline(self,
                          priority: int,
                          escalation_path: Optional[EscalationPath]) -> datetime:
        """Calculate deadline based on priority"""
        # Default deadlines by priority
        deadline_map = {
            1: timedelta(minutes=15),   # P0 - Critical
            2: timedelta(minutes=30),   # P1 - High
            3: timedelta(hours=2),      # P2 - Medium
            4: timedelta(hours=4),      # P3 - Low
            5: timedelta(hours=8)       # P4 - Lowest
        }
        
        wait_time = deadline_map.get(priority, timedelta(hours=4))
        return datetime.utcnow() + wait_time
    
    async def _send_notifications(self, review: Dict, event: str):
        """Send notifications for review events"""
        # Get notification channels from policy
        channels = self.policy_registry.get_policy("notifications.channels", ["email"])
        
        for channel in channels:
            try:
                if channel == "email":
                    await self._send_email_notification(review, event)
                elif channel == "slack":
                    await self._send_slack_notification(review, event)
                elif channel == "sms":
                    await self._send_sms_notification(review, event)
            except Exception as e:
                logger.error(f"Failed to send {channel} notification: {e}")
    
    async def _send_email_notification(self, review: Dict, event: str):
        """Send email notification"""
        # In production, would integrate with email service
        logger.info(f"Email notification: Review {review['review_id']} {event}")
    
    async def _send_slack_notification(self, review: Dict, event: str):
        """Send Slack notification"""
        # In production, would call Slack webhook
        logger.info(f"Slack notification: Review {review['review_id']} {event}")
    
    async def _send_sms_notification(self, review: Dict, event: str):
        """Send SMS notification"""
        # In production, would integrate with SMS gateway
        logger.info(f"SMS notification: Review {review['review_id']} {event}")
    
    async def claim_review(self, review_id: str, reviewer_id: str) -> bool:
        """Claim a review for processing"""
        review = self._get_review(review_id)
        if not review:
            return False
        
        if review["status"] != ReviewStatus.PENDING:
            return False
        
        review["status"] = ReviewStatus.CLAIMED
        review["claimed_by"] = reviewer_id
        review["claimed_at"] = datetime.utcnow()
        
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=reviewer_id,
            action="review_claimed",
            action_category="UPDATE",
            resource_type="human_review",
            resource_id=review_id,
            after_state={"claimed_at": review["claimed_at"].isoformat()}
        )
        
        return True
    
    async def submit_decision(self,
                              review_id: str,
                              reviewer_id: str,
                              decision: str,
                              notes: Optional[str] = None) -> bool:
        """Submit a decision for a review"""
        review = self._get_review(review_id)
        if not review:
            return False
        
        if review["status"] not in [ReviewStatus.PENDING, ReviewStatus.CLAIMED]:
            return False
        
        review["status"] = ReviewStatus.APPROVED if decision == "APPROVE" else ReviewStatus.REJECTED
        review["decision"] = decision
        review["notes"] = notes
        review["completed_at"] = datetime.utcnow()
        
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=reviewer_id,
            action=f"review_{decision.lower()}d",
            action_category="APPROVE" if decision == "APPROVE" else "REJECT",
            resource_type="human_review",
            resource_id=review_id,
            after_state={
                "decision": decision,
                "notes": notes,
                "completed_at": review["completed_at"].isoformat()
            }
        )
        
        # Send completion notification
        await self._send_notifications(review, f"decided_{decision.lower()}")
        
        return True
    
    async def escalate_review(self, review_id: str, reason: str) -> bool:
        """Manually escalate a review"""
        review = self._get_review(review_id)
        if not review:
            return False
        
        current_level = review["escalation_level"]
        
        # Check if can escalate further
        if current_level.value >= EscalationLevel.EMERGENCY.value:
            logger.warning(f"Review {review_id} already at maximum escalation level")
            return False
        
        # Increment level
        review["escalation_level"] = EscalationLevel(current_level.value + 1)
        review["status"] = ReviewStatus.ESCALATED
        
        # Extend deadline
        review["deadline_at"] = datetime.utcnow() + timedelta(hours=1)
        
        await self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="escalation_service",
            action="review_escalated",
            action_category="UPDATE",
            resource_type="human_review",
            resource_id=review_id,
            after_state={
                "new_level": review["escalation_level"].value,
                "reason": reason,
                "new_deadline": review["deadline_at"].isoformat()
            }
        )
        
        # Send escalation notification
        await self._send_notifications(review, "escalated")
        
        return True
    
    def _get_review(self, review_id: str) -> Optional[Dict]:
        """Get review by ID"""
        for review in self.review_queue:
            if review["review_id"] == review_id:
                return review
        return None
    
    async def get_pending_reviews(self,
                                   task_type: Optional[str] = None,
                                   priority: Optional[int] = None) -> List[Dict]:
        """Get pending reviews with optional filters"""
        pending = [
            r for r in self.review_queue
            if r["status"] == ReviewStatus.PENDING
        ]
        
        if task_type:
            pending = [r for r in pending if r["task_type"] == task_type]
        
        if priority:
            pending = [r for r in pending if r["priority"] == priority]
        
        # Sort by priority (lower number = higher priority) and creation time
        pending.sort(key=lambda r: (r["priority"], r["created_at"]))
        
        return pending
    
    async def process_timeouts(self):
        """Process timed-out reviews"""
        now = datetime.utcnow()
        
        for review in self.review_queue:
            if review["status"] != ReviewStatus.PENDING:
                continue
            
            if review["deadline_at"] > now:
                continue
            
            # Review has timed out
            escalation_path = self.escalation_paths.get(review["escalation_path"])
            timeout_action = escalation_path.timeout_action if escalation_path else "ESCALATE"
            
            if timeout_action == "ESCALATE":
                # Try to escalate
                if review["escalation_level"].value < EscalationLevel.EMERGENCY.value:
                    await self.escalate_review(review["review_id"], "timeout")
                else:
                    # At max level, auto-reject
                    review["status"] = ReviewStatus.REJECTED
                    review["decision"] = "REJECT"
                    review["notes"] = "Automatically rejected due to timeout"
                    review["completed_at"] = now
            elif timeout_action == "APPROVE":
                review["status"] = ReviewStatus.APPROVED
                review["decision"] = "APPROVE"
                review["notes"] = "Automatically approved due to timeout"
                review["completed_at"] = now
            elif timeout_action == "REJECT":
                review["status"] = ReviewStatus.REJECTED
                review["decision"] = "REJECT"
                review["notes"] = "Automatically rejected due to timeout"
                review["completed_at"] = now
            
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="escalation_service",
                action="review_timeout",
                action_category="UPDATE",
                resource_type="human_review",
                resource_id=review["review_id"],
                after_state={
                    "timeout_action": timeout_action,
                    "new_status": review["status"].value,
                    "processed_at": now.isoformat()
                }
            )
    
    async def start_timeout_monitor(self, check_interval: int = 60):
        """Start background task to monitor timeouts"""
        while True:
            try:
                await self.process_timeouts()
                await asyncio.sleep(check_interval)
            except Exception as e:
                logger.error(f"Timeout monitor error: {e}")
                await asyncio.sleep(check_interval)
    
    def get_escalation_statistics(self) -> Dict[str, Any]:
        """Get escalation statistics"""
        stats = {
            "total_reviews": len(self.review_queue),
            "pending": 0,
            "claimed": 0,
            "approved": 0,
            "rejected": 0,
            "escalated": 0,
            "timeout": 0,
            "by_priority": {i: 0 for i in range(1, 6)},
            "average_resolution_time": 0
        }
        
        resolution_times = []
        
        for review in self.review_queue:
            status = review["status"]
            if status == ReviewStatus.PENDING:
                stats["pending"] += 1
            elif status == ReviewStatus.CLAIMED:
                stats["claimed"] += 1
            elif status == ReviewStatus.APPROVED:
                stats["approved"] += 1
            elif status == ReviewStatus.REJECTED:
                stats["rejected"] += 1
            elif status == ReviewStatus.ESCALATED:
                stats["escalated"] += 1
            elif status == ReviewStatus.TIMEOUT:
                stats["timeout"] += 1
            
            stats["by_priority"][review["priority"]] += 1
            
            # Calculate resolution time
            if review["completed_at"] and review["created_at"]:
                resolution_time = (review["completed_at"] - review["created_at"]).total_seconds()
                resolution_times.append(resolution_time)
        
        if resolution_times:
            stats["average_resolution_time"] = sum(resolution_times) / len(resolution_times)
        
        return stats

__all__ = [
    'EscalationService',
    'EscalationLevel',
    'ReviewStatus',
    'EscalationPath'
]
