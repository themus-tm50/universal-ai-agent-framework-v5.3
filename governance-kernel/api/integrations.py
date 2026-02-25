"""
Integration Helpers for Enterprise Governance API
Version: 8.1.0
Description: Integration utilities for Jira, ServiceNow, Slack, Teams, and CI/CD
"""

import aiohttp
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime
import json

class IntegrationBase:
    """Base class for all integrations"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.enabled = config.get("enabled", True)
        self.base_url = config.get("base_url", "")
    
    async def health_check(self) -> Dict[str, Any]:
        """Check if integration is healthy"""
        return {"status": "unknown", "timestamp": datetime.utcnow()}

class JiraIntegration(IntegrationBase):
    """Jira Integration for issue tracking and project management"""
    
    async def create_issue(self, project_key: str, issue_type: str, summary: str, 
                          description: str = "", priority: str = "Medium") -> Dict[str, Any]:
        """Create a Jira issue"""
        if not self.enabled:
            return {"success": False, "error": "Integration disabled"}
        
        url = f"{self.base_url}/rest/api/3/issue"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.get('api_token', '')}"
        }
        
        payload = {
            "fields": {
                "project": {"key": project_key},
                "issuetype": {"name": issue_type},
                "summary": summary,
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [{
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description}]
                    }]
                },
                "priority": {"name": priority}
            }
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers) as resp:
                    if resp.status == 201:
                        data = await resp.json()
                        return {"success": True, "issue_key": data.get("key"), "issue_id": data.get("id")}
                    return {"success": False, "error": f"HTTP {resp.status}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def transition_issue(self, issue_key: str, transition_id: str) -> Dict[str, Any]:
        """Transition a Jira issue"""
        if not self.enabled:
            return {"success": False, "error": "Integration disabled"}
        
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.get('api_token', '')}"
        }
        
        payload = {"transition": {"id": transition_id}}
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers) as resp:
                    return {"success": resp.status == 204, "status": resp.status}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def add_comment(self, issue_key: str, comment: str) -> Dict[str, Any]:
        """Add comment to Jira issue"""
        if not self.enabled:
            return {"success": False, "error": "Integration disabled"}
        
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/comment"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.get('api_token', '')}"
        }
        
        payload = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [{
                    "type": "paragraph",
                    "content": [{"type": "text", "text": comment}]
                }]
            }
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers) as resp:
                    return {"success": resp.status == 201, "status": resp.status}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def health_check(self) -> Dict[str, Any]:
        """Check Jira connection"""
        if not self.enabled:
            return {"status": "disabled", "timestamp": datetime.utcnow()}
        
        url = f"{self.base_url}/rest/api/3/myself"
        headers = {"Authorization": f"Bearer {self.config.get('api_token', '')}"}
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as resp:
                    if resp.status == 200:
                        return {"status": "healthy", "timestamp": datetime.utcnow()}
                    return {"status": "unhealthy", "code": resp.status, "timestamp": datetime.utcnow()}
        except Exception as e:
            return {"status": "error", "error": str(e), "timestamp": datetime.utcnow()}

class SlackIntegration(IntegrationBase):
    """Slack Integration for notifications"""
    
    async def send_message(self, channel: str, message: str, 
                          blocks: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Send message to Slack channel"""
        if not self.enabled:
            return {"success": False, "error": "Integration disabled"}
        
        url = self.config.get("webhook_url", "")
        if not url:
            return {"success": False, "error": "Webhook URL not configured"}
        
        payload = {
            "channel": channel,
            "text": message,
        }
        
        if blocks:
            payload["blocks"] = blocks
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload) as resp:
                    return {"success": resp.status == 200, "status": resp.status}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def send_review_notification(self, review_id: str, title: str, 
                                     priority: str, deadline_minutes: int) -> Dict[str, Any]:
        """Send review notification to Slack"""
        priority_emoji = {
            "CRITICAL": "🔴",
            "HIGH": "🟠", 
            "MEDIUM": "🟡",
            "LOW": "🟢"
        }
        
        emoji = priority_emoji.get(priority, "⚪")
        
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"{emoji} AI Decision Requires Human Review"
                }
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Title:*\n{title}"},
                    {"type": "mrkdwn", "text": f"*Priority:*\n{priority}"},
                    {"type": "mrkdwn", "text": f"*Deadline:*\n{deadline_minutes} minutes"},
                    {"type": "mrkdwn", "text": f"*Review ID:*\n{review_id}"}
                ]
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Review Now"},
                        "url": f"{self.config.get('dashboard_url', '')}/reviews/{review_id}",
                        "style": "primary"
                    }
                ]
            }
        ]
        
        channel = self.config.get("default_channel", "#ai-governance")
        return await self.send_message(channel, f"Review Required: {title}", blocks)

class ServiceNowIntegration(IntegrationBase):
    """ServiceNow Integration for incident management"""
    
    async def create_incident(self, short_description: str, description: str,
                             impact: int = 2, urgency: int = 2,
                             category: str = "software") -> Dict[str, Any]:
        """Create a ServiceNow incident"""
        if not self.enabled:
            return {"success": False, "error": "Integration disabled"}
        
        url = f"{self.base_url}/api/now/table/incident"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.get('api_token', '')}"
        }
        
        payload = {
            "short_description": short_description,
            "description": description,
            "impact": impact,
            "urgency": urgency,
            "category": category
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers) as resp:
                    if resp.status == 201:
                        data = await resp.json()
                        result = data.get("result", {})
                        return {
                            "success": True, 
                            "incident_number": result.get("number"),
                            "incident_id": result.get("sys_id")
                        }
                    return {"success": False, "error": f"HTTP {resp.status}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def update_incident(self, incident_id: str, 
                            updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update a ServiceNow incident"""
        if not self.enabled:
            return {"success": False, "error": "Integration disabled"}
        
        url = f"{self.base_url}/api/now/table/incident/{incident_id}"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.get('api_token', '')}"
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.patch(url, json=updates, headers=headers) as resp:
                    return {"success": resp.status == 200, "status": resp.status}
        except Exception as e:
            return {"success": False, "error": str(e)}

class TeamsIntegration(IntegrationBase):
    """Microsoft Teams Integration for notifications"""
    
    async def send_webhook(self, message: str, 
                          details: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send message via Teams webhook"""
        if not self.enabled:
            return {"success": False, "error": "Integration disabled"}
        
        url = self.config.get("webhook_url", "")
        if not url:
            return {"success": False, "error": "Webhook URL not configured"}
        
        payload = {
            "@type": "MessageCard",
            "@context": "http://schema.org/extensions",
            "themeColor": "0076D7",
            "summary": message,
            "sections": [{
                "activityTitle": message,
                "facts": [
                    {"name": k, "value": str(v)} 
                    for k, v in (details or {}).items()
                ]
            }]
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload) as resp:
                    return {"success": resp.status == 200, "status": resp.status}
        except Exception as e:
            return {"success": False, "error": str(e)}

class CICDIntegration(IntegrationBase):
    """CI/CD Integration for deployment triggers"""
    
    async def trigger_build(self, project: str, branch: str = "main",
                          parameters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Trigger a CI/CD build"""
        if not self.enabled:
            return {"success": False, "error": "Integration disabled"}
        
        url = f"{self.base_url}/api/v1/projects/{project}/trigger"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.get('api_token', '')}"
        }
        
        payload = {
            "branch": branch,
            "parameters": parameters or {}
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers) as resp:
                    if resp.status in [200, 201]:
                        data = await resp.json()
                        return {"success": True, "build_id": data.get("id")}
                    return {"success": False, "error": f"HTTP {resp.status}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_build_status(self, build_id: str) -> Dict[str, Any]:
        """Get CI/CD build status"""
        if not self.enabled:
            return {"success": False, "error": "Integration disabled"}
        
        url = f"{self.base_url}/api/v1/builds/{build_id}"
        headers = {"Authorization": f"Bearer {self.config.get('api_token', '')}"}
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return {
                            "success": True,
                            "status": data.get("status"),
                            "result": data.get("result")
                        }
                    return {"success": False, "error": f"HTTP {resp.status}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

class IntegrationManager:
    """Manager for all integrations"""
    
    def __init__(self):
        self.jira: Optional[JiraIntegration] = None
        self.slack: Optional[SlackIntegration] = None
        self.servicenow: Optional[ServiceNowIntegration] = None
        self.teams: Optional[TeamsIntegration] = None
        self.cicd: Optional[CICDIntegration] = None
    
    def configure(self, config: Dict[str, Any]):
        """Configure all integrations from config"""
        if config.get("jira"):
            self.jira = JiraIntegration(config["jira"])
        
        if config.get("slack"):
            self.slack = SlackIntegration(config["slack"])
        
        if config.get("servicenow"):
            self.servicenow = ServiceNowIntegration(config["servicenow"])
        
        if config.get("teams"):
            self.teams = TeamsIntegration(config["teams"])
        
        if config.get("cicd"):
            self.cicd = CICDIntegration(config["cicd"])
    
    async def health_check_all(self) -> Dict[str, Any]:
        """Check health of all integrations"""
        results = {}
        
        if self.jira:
            results["jira"] = await self.jira.health_check()
        if self.slack:
            results["slack"] = await self.slack.health_check()
        if self.servicenow:
            results["servicenow"] = await self.servicenow.health_check()
        if self.teams:
            results["teams"] = await self.teams.health_check()
        if self.cicd:
            results["cicd"] = await self.cicd.health_check()
        
        return results

# Example usage
async def main():
    # Configure integrations
    manager = IntegrationManager()
    manager.configure({
        "slack": {
            "enabled": True,
            "webhook_url": "https://hooks.slack.com/services/xxx",
            "dashboard_url": "https://governance.example.com",
            "default_channel": "#ai-governance"
        },
        "jira": {
            "enabled": True,
            "base_url": "https://your-domain.atlassian.net",
            "api_token": "your-token"
        }
    })
    
    # Send notification
    if manager.slack:
        result = await manager.slack.send_review_notification(
            review_id="REV-123",
            title="Payment System Change Approval",
            priority="HIGH",
            deadline_minutes=30
        )
        print(result)

if __name__ == "__main__":
    asyncio.run(main())
