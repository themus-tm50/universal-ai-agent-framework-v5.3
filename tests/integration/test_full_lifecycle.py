#!/usr/bin/env python3
"""
Full Lifecycle Integration Tests
Governance OS v9.0 - End-to-End Validation

Tests the complete flow:
Control → Approve → Activate → Violation → Remediation → Audit → Telemetry
"""

import pytest
import asyncio
import aiohttp
import asyncpg
import aiokafka
import redis.asyncio as redis
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

# Test Configuration
API_BASE_URL = "http://localhost:8000"
KAFKA_BOOTSTRAP = "localhost:9092"
POSTGRES_DSN = "postgresql://governance_user:governance_pass@localhost:5432/governance_os"
REDIS_URL = "redis://localhost:6379"
OPA_URL = "http://localhost:8181/v1/data/governance/decision"

class TestFullLifecycle:
    """Test complete governance entity lifecycle"""
    
    @pytest.fixture
    async def api_client(self):
        """Create aiohttp session"""
        async with aiohttp.ClientSession() as session:
            yield session
    
    @pytest.fixture
    async def db_pool(self):
        """Create database connection pool"""
        pool = await asyncpg.create_pool(POSTGRES_DSN)
        yield pool
        await pool.close()
    
    @pytest.fixture
    async def redis_client(self):
        """Create Redis client"""
        client = redis.from_url(REDIS_URL, decode_responses=True)
        yield client
        await client.close()
    
    @pytest.fixture
    async def kafka_consumer(self):
        """Create Kafka consumer for event verification"""
        consumer = aiokafka.AIOKafkaConsumer(
            'governance.events',
            'governance.audit',
            bootstrap_servers=KAFKA_BOOTSTRAP,
            group_id='test-consumer',
            auto_offset_reset='earliest'
        )
        await consumer.start()
        yield consumer
        await consumer.stop()
    
    @pytest.mark.asyncio
    async def test_control_full_lifecycle(self, api_client, db_pool, redis_client, kafka_consumer):
        """
        Test complete control lifecycle:
        1. Create control (Draft)
        2. Approve control
        3. Activate control
        4. Trigger violation
        5. Auto-remediation
        6. Verify audit trail
        7. Verify telemetry update
        """
        control_id = f"CTRL-TEST-{int(time.time())}"
        
        # Step 1: Create Control in Draft state
        print(f"\n[TEST] Creating control {control_id}...")
        control_data = {
            "control_id": control_id,
            "control_name": "Test Access Control",
            "control_type": "Preventive",
            "control_category": "Security",
            "description": "Test control for integration testing",
            "owner": {
                "user_id": "user-001",
                "name": "Test User",
                "email": "test@example.com",
                "role": "Security_Champion"
            },
            "status": "Draft",
            "test_frequency": "Daily",
            "automation_level": "Fully-Automated"
        }
        
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls",
            json=control_data
        ) as resp:
            assert resp.status == 201
            result = await resp.json()
            assert result["control_id"] == control_id
            assert result["status"] == "Draft"
            print(f"[PASS] Control created in Draft state")
        
        # Step 2: Approve Control
        print(f"[TEST] Approving control {control_id}...")
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls/{control_id}/transition",
            json={
                "target_state": "Approved",
                "reason": "Integration test approval",
                "approved_by": "architect-001"
            }
        ) as resp:
            assert resp.status == 200
            result = await resp.json()
            assert result["status"] == "Approved"
            print(f"[PASS] Control approved")
        
        # Step 3: Activate Control
        print(f"[TEST] Activating control {control_id}...")
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls/{control_id}/transition",
            json={
                "target_state": "Active",
                "reason": "Ready for production",
                "activated_by": "architect-001"
            }
        ) as resp:
            assert resp.status == 200
            result = await resp.json()
            assert result["status"] == "Active"
            print(f"[PASS] Control activated")
        
        # Step 4: Trigger Violation (simulate control test failure)
        print(f"[TEST] Triggering violation for {control_id}...")
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls/{control_id}/violation",
            json={
                "violation_type": "control_test_failed",
                "severity": "High",
                "description": "Control test failed - unauthorized access detected",
                "detected_by": "automated_scanner"
            }
        ) as resp:
            assert resp.status == 200
            result = await resp.json()
            assert result["status"] == "Violated"
            print(f"[PASS] Violation triggered, control now Violated")
        
        # Step 5: Verify Auto-Remediation Triggered
        print(f"[TEST] Waiting for auto-remediation...")
        await asyncio.sleep(2)  # Wait for remediation workflow
        
        # Check if remediation was triggered via Kafka
        async with api_client.get(
            f"{API_BASE_URL}/api/v1/controls/{control_id}/remediation-status"
        ) as resp:
            assert resp.status == 200
            result = await resp.json()
            assert result["remediation_status"] in ["In Progress", "Completed"]
            print(f"[PASS] Auto-remediation triggered")
        
        # Step 6: Verify Audit Trail
        print(f"[TEST] Verifying audit trail...")
        async with db_pool.acquire() as conn:
            audit_records = await conn.fetch(
                "SELECT * FROM audit_trail WHERE entity_id = $1 ORDER BY created_at DESC",
                control_id
            )
            assert len(audit_records) >= 4  # Create, Approve, Activate, Violation
            
            events = [r["event_type"] for r in audit_records]
            assert "CONTROL_CREATED" in events
            assert "STATE_TRANSITION" in events
            assert "VIOLATION_DETECTED" in events
            print(f"[PASS] Audit trail verified ({len(audit_records)} events)")
        
        # Step 7: Verify Telemetry Update
        print(f"[TEST] Verifying telemetry update...")
        
        # Check Redis cache
        telemetry_key = f"telemetry:control:{control_id}"
        cached_data = await redis_client.get(telemetry_key)
        assert cached_data is not None
        telemetry = json.loads(cached_data)
        assert telemetry["status"] == "Violated"
        print(f"[PASS] Telemetry updated in Redis")
        
        # Check WebSocket broadcast (via API)
        async with api_client.get(
            f"{API_BASE_URL}/api/v1/telemetry/controls/{control_id}"
        ) as resp:
            assert resp.status == 200
            result = await resp.json()
            assert result["current_status"] == "Violated"
            print(f"[PASS] Telemetry API reflects current state")
        
        # Step 8: Verify Kafka Events
        print(f"[TEST] Verifying Kafka events...")
        events_found = {
            "CONTROL_CREATED": False,
            "STATE_TRANSITION": False,
            "VIOLATION_DETECTED": False
        }
        
        # Consume messages for 5 seconds
        try:
            async for msg in kafka_consumer:
                event = json.loads(msg.value)
                event_type = event.get("event_type")
                if event_type in events_found and event.get("entity_id") == control_id:
                    events_found[event_type] = True
                    print(f"[INFO] Found Kafka event: {event_type}")
                
                # Break if all events found
                if all(events_found.values()):
                    break
                    
                # Timeout after consuming some messages
                if msg.offset > 100:
                    break
        except Exception as e:
            print(f"[WARN] Kafka verification: {e}")
        
        # At least some events should be found
        assert any(events_found.values()), "No Kafka events found"
        print(f"[PASS] Kafka events verified")
        
        print(f"\n[✅] Full lifecycle test PASSED for {control_id}")
    
    @pytest.mark.asyncio
    async def test_risk_approval_workflow(self, api_client, db_pool):
        """
        Test risk approval workflow with executive approval gate
        """
        risk_id = f"RISK-TEST-{int(time.time())}"
        
        print(f"\n[TEST] Creating critical risk {risk_id}...")
        
        # Create critical risk
        risk_data = {
            "risk_id": risk_id,
            "risk_name": "Critical Data Breach Risk",
            "risk_category": "Security",
            "description": "Test critical risk requiring executive approval",
            "risk_owner": {
                "user_id": "risk-manager-001",
                "name": "Risk Manager",
                "email": "risk@example.com"
            },
            "probability": 4,
            "impact": 5,
            "risk_level": "Critical",
            "status": "Draft",
            "mitigation_plan": {
                "strategy": "Mitigate",
                "actions": [
                    {
                        "action_id": "ACT-001",
                        "description": "Implement encryption",
                        "owner": "security-team",
                        "due_date": (datetime.now() + timedelta(days=30)).isoformat(),
                        "status": "Planned"
                    }
                ]
            }
        }
        
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/risks",
            json=risk_data
        ) as resp:
            assert resp.status == 201
        
        # Try to accept without executive approval (should fail)
        print(f"[TEST] Attempting to accept without executive approval...")
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/risks/{risk_id}/transition",
            json={
                "target_state": "Accepted",
                "reason": "Risk accepted without executive approval"
            }
        ) as resp:
            # Should be blocked by OPA policy
            assert resp.status == 403
            result = await resp.json()
            assert "executive" in result.get("detail", "").lower()
            print(f"[PASS] OPA blocked unauthorized risk acceptance")
        
        # Now accept WITH executive approval
        print(f"[TEST] Accepting with executive approval...")
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/risks/{risk_id}/transition",
            json={
                "target_state": "Accepted",
                "reason": "Risk accepted with CRO approval",
                "executive_approval": {
                    "approver_id": "cro-001",
                    "approver_role": "CRO",
                    "approved_at": datetime.now().isoformat(),
                    "comments": "Risk accepted with mitigation plan"
                }
            }
        ) as resp:
            assert resp.status == 200
            result = await resp.json()
            assert result["status"] == "Accepted"
            print(f"[PASS] Risk accepted with executive approval")
        
        print(f"\n[✅] Risk approval workflow test PASSED")
    
    @pytest.mark.asyncio
    async def test_ai_model_deployment_gates(self, api_client, db_pool):
        """
        Test AI model deployment with all required gates
        """
        model_id = f"MODEL-TEST-{int(time.time())}"
        
        print(f"\n[TEST] Creating AI model {model_id}...")
        
        model_data = {
            "model_id": model_id,
            "model_name": "Test Credit Scoring Model",
            "model_version": "1.0.0",
            "model_type": "Classification",
            "description": "Test model with high risk tier",
            "owner": {
                "user_id": "data-scientist-001",
                "name": "Data Scientist",
                "email": "ds@example.com",
                "team": "AI Team"
            },
            "risk_tier": "Critical",
            "approval_status": "In Review",
            "approval_workflow": {
                "required_approvers": [
                    {"role": "AI_Governance_Board", "user_id": "board-001", "approved": False},
                    {"role": "CRO", "user_id": "cro-001", "approved": False}
                ]
            },
            "bias_testing": {
                "tested": False
            }
        }
        
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/models",
            json=model_data
        ) as resp:
            assert resp.status == 201
        
        # Try to deploy without approvals (should fail)
        print(f"[TEST] Attempting deployment without approvals...")
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/models/{model_id}/deploy",
            json={"environment": "Production"}
        ) as resp:
            assert resp.status == 403
            print(f"[PASS] Deployment blocked - missing approvals")
        
        # Try to deploy without bias testing (should fail)
        print(f"[TEST] Updating with approvals but no bias test...")
        model_data["approval_workflow"]["required_approvers"][0]["approved"] = True
        model_data["approval_workflow"]["required_approvers"][1]["approved"] = True
        
        async with api_client.put(
            f"{API_BASE_URL}/api/v1/models/{model_id}",
            json=model_data
        ) as resp:
            assert resp.status == 200
        
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/models/{model_id}/deploy",
            json={"environment": "Production"}
        ) as resp:
            assert resp.status == 403
            result = await resp.json()
            assert "bias" in result.get("detail", "").lower()
            print(f"[PASS] Deployment blocked - missing bias testing")
        
        # Now add bias testing and deploy
        print(f"[TEST] Adding bias testing and deploying...")
        model_data["bias_testing"] = {
            "tested": True,
            "test_date": datetime.now().isoformat(),
            "test_results": {
                "fairness_score": 95.5,
                "bias_detected": False,
                "mitigation_applied": False
            }
        }
        
        async with api_client.put(
            f"{API_BASE_URL}/api/v1/models/{model_id}",
            json=model_data
        ) as resp:
            assert resp.status == 200
        
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/models/{model_id}/deploy",
            json={"environment": "Production"}
        ) as resp:
            assert resp.status == 200
            result = await resp.json()
            assert result["deployment_info"]["environment"] == "Production"
            print(f"[PASS] Model deployed successfully with all gates passed")
        
        print(f"\n[✅] AI model deployment gates test PASSED")

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
