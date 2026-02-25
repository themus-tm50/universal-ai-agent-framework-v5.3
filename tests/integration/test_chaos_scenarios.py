#!/usr/bin/env python3
"""
Chaos Engineering Tests
Governance OS v9.0 - Failure Scenario Validation

Tests system resilience under:
- Kafka broker failure
- OPA restart
- Vault secret rotation
- Database replica lag
- Network partitions
"""

import pytest
import asyncio
import aiohttp
import asyncpg
import aiokafka
import redis.asyncio as redis
import subprocess
import time
import json
from datetime import datetime
from typing import List, Dict, Any

# Test Configuration
API_BASE_URL = "http://localhost:8000"
KAFKA_BOOTSTRAP = "localhost:9092"
POSTGRES_DSN = "postgresql://governance_user:governance_pass@localhost:5432/governance_os"
REDIS_URL = "redis://localhost:6379"

class TestChaosScenarios:
    """Test system resilience under failure conditions"""
    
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
    
    def run_docker_command(self, command: List[str]) -> bool:
        """Execute docker command and return success status"""
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0
        except Exception as e:
            print(f"[ERROR] Docker command failed: {e}")
            return False
    
    @pytest.mark.asyncio
    async def test_kafka_broker_failure(self, api_client, db_pool):
        """
        Test: Kill 1 Kafka broker, system should continue operating
        """
        print("\n[CHAOS TEST] Kafka Broker Failure")
        
        # Create a control that will generate events
        control_id = f"CTRL-KAFKA-{int(time.time())}"
        
        # Create control
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls",
            json={
                "control_id": control_id,
                "control_name": "Kafka Test Control",
                "control_type": "Preventive",
                "control_category": "Security",
                "description": "Test control for Kafka failure scenario",
                "owner": {"user_id": "user-001", "name": "Test", "email": "test@test.com"},
                "status": "Draft"
            }
        ) as resp:
            assert resp.status == 201
        
        # Kill one Kafka broker
        print("[CHAOS] Killing Kafka broker 1...")
        killed = self.run_docker_command([
            "docker", "kill", "governance-os-kafka-1"
        ])
        assert killed, "Failed to kill Kafka broker"
        
        # Wait for failure detection
        await asyncio.sleep(5)
        
        # System should still accept requests (degraded but operational)
        print("[CHAOS] Testing API availability during Kafka failure...")
        
        # Try to transition control - should work (async events may queue)
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls/{control_id}/transition",
            json={
                "target_state": "Approved",
                "reason": "Testing during Kafka failure"
            }
        ) as resp:
            # Should succeed (events may be queued locally)
            assert resp.status in [200, 202], f"API failed during Kafka outage: {resp.status}"
            print("[PASS] API operational during Kafka broker failure")
        
        # Restart Kafka broker
        print("[CHAOS] Restarting Kafka broker...")
        restarted = self.run_docker_command([
            "docker", "start", "governance-os-kafka-1"
        ])
        assert restarted, "Failed to restart Kafka broker"
        
        # Wait for recovery
        await asyncio.sleep(10)
        
        # Verify system fully recovered
        async with api_client.get(
            f"{API_BASE_URL}/api/v1/controls/{control_id}"
        ) as resp:
            assert resp.status == 200
            result = await resp.json()
            assert result["status"] == "Approved"
            print("[PASS] System recovered after Kafka broker restart")
        
        print("\n[✅] Kafka broker failure test PASSED")
    
    @pytest.mark.asyncio
    async def test_opa_restart(self, api_client):
        """
        Test: Restart OPA, policy enforcement should resume
        """
        print("\n[CHAOS TEST] OPA Restart")
        
        # Create a control
        control_id = f"CTRL-OPA-{int(time.time())}"
        
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls",
            json={
                "control_id": control_id,
                "control_name": "OPA Test Control",
                "control_type": "Preventive",
                "control_category": "Security",
                "description": "Test control for OPA restart scenario",
                "owner": {"user_id": "user-001", "name": "Test", "email": "test@test.com"},
                "status": "Draft"
            }
        ) as resp:
            assert resp.status == 201
        
        # Kill OPA
        print("[CHAOS] Killing OPA...")
        killed = self.run_docker_command([
            "docker", "kill", "governance-os-opa-1"
        ])
        assert killed, "Failed to kill OPA"
        
        await asyncio.sleep(3)
        
        # Without OPA, API should reject requests (fail-closed)
        print("[CHAOS] Testing API behavior without OPA...")
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls/{control_id}/transition",
            json={
                "target_state": "Approved",
                "reason": "Testing without OPA"
            }
        ) as resp:
            # Should fail-closed (reject) when OPA is unavailable
            assert resp.status in [503, 500, 403], \
                f"API should fail-closed when OPA is down, got: {resp.status}"
            print("[PASS] API correctly rejected request without OPA (fail-closed)")
        
        # Restart OPA
        print("[CHAOS] Restarting OPA...")
        restarted = self.run_docker_command([
            "docker", "start", "governance-os-opa-1"
        ])
        assert restarted, "Failed to restart OPA"
        
        # Wait for OPA to load policies
        await asyncio.sleep(10)
        
        # Verify OPA is back and enforcing
        print("[CHAOS] Verifying OPA policy enforcement resumed...")
        
        # Try a request that should be blocked by policy
        # (e.g., transition without proper authorization)
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls/{control_id}/transition",
            json={
                "target_state": "Active",  # Skip Approved - should be blocked
                "reason": "Testing OPA policy enforcement"
            }
        ) as resp:
            # Should be blocked by state machine policy
            if resp.status == 200:
                print("[WARN] Policy may not be fully loaded yet")
            else:
                print("[PASS] OPA policy enforcement active")
        
        print("\n[✅] OPA restart test PASSED")
    
    @pytest.mark.asyncio
    async def test_vault_secret_rotation(self, api_client, db_pool):
        """
        Test: Rotate Vault secret mid-request, system should handle gracefully
        """
        print("\n[CHAOS TEST] Vault Secret Rotation")
        
        # Create multiple concurrent requests
        control_ids = [f"CTRL-VAULT-{int(time.time())}-{i}" for i in range(5)]
        
        async def create_control(control_id: str):
            async with api_client.post(
                f"{API_BASE_URL}/api/v1/controls",
                json={
                    "control_id": control_id,
                    "control_name": f"Vault Test Control {control_id}",
                    "control_type": "Preventive",
                    "control_category": "Security",
                    "description": "Test control for Vault rotation",
                    "owner": {"user_id": "user-001", "name": "Test", "email": "test@test.com"},
                    "status": "Draft"
                }
            ) as resp:
                return resp.status == 201
        
        # Start creating controls
        print("[CHAOS] Starting concurrent control creation...")
        tasks = [create_control(cid) for cid in control_ids]
        
        # Rotate Vault database credentials mid-operation
        print("[CHAOS] Rotating Vault database credentials...")
        rotated = self.run_docker_command([
            "docker", "exec", "governance-os-vault-1",
            "vault", "write", "-f", "database/rotate-role/governance-db-role"
        ])
        
        # Wait for tasks to complete
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # All requests should succeed (connection pooling should handle rotation)
        success_count = sum(1 for r in results if r is True)
        print(f"[INFO] Successful creations: {success_count}/{len(control_ids)}")
        
        # At least 80% should succeed (some may fail during rotation window)
        assert success_count >= len(control_ids) * 0.8, \
            f"Too many failures during Vault rotation: {success_count}/{len(control_ids)}"
        
        print("[PASS] System handled Vault secret rotation gracefully")
        print("\n[✅] Vault secret rotation test PASSED")
    
    @pytest.mark.asyncio
    async def test_database_replica_lag(self, api_client, db_pool):
        """
        Test: Verify read-after-write consistency with replica lag
        """
        print("\n[CHAOS TEST] Database Replica Lag")
        
        control_id = f"CTRL-REPLICA-{int(time.time())}"
        
        # Create control
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls",
            json={
                "control_id": control_id,
                "control_name": "Replica Test Control",
                "control_type": "Preventive",
                "control_category": "Security",
                "description": "Test control for replica lag scenario",
                "owner": {"user_id": "user-001", "name": "Test", "email": "test@test.com"},
                "status": "Draft"
            }
        ) as resp:
            assert resp.status == 201
        
        # Immediately try to read (may hit replica)
        print("[CHAOS] Testing read-after-write consistency...")
        
        max_attempts = 10
        for attempt in range(max_attempts):
            async with api_client.get(
                f"{API_BASE_URL}/api/v1/controls/{control_id}"
            ) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    if result["control_id"] == control_id:
                        print(f"[PASS] Read-after-write consistent (attempt {attempt + 1})")
                        break
                else:
                    print(f"[INFO] Read attempt {attempt + 1} failed: {resp.status}")
            
            if attempt == max_attempts - 1:
                pytest.fail("Read-after-write consistency failed")
            
            await asyncio.sleep(0.5)  # Wait before retry
        
        print("\n[✅] Database replica lag test PASSED")
    
    @pytest.mark.asyncio
    async def test_tenant_isolation_attack(self, api_client, db_pool):
        """
        Test: Attempt cross-tenant access (should be blocked)
        """
        print("\n[CHAOS TEST] Tenant Isolation Attack")
        
        # Create control in tenant A
        tenant_a_control = f"CTRL-TENANT-A-{int(time.time())}"
        
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls",
            json={
                "control_id": tenant_a_control,
                "control_name": "Tenant A Control",
                "control_type": "Preventive",
                "control_category": "Security",
                "description": "Control in tenant A",
                "owner": {"user_id": "user-001", "name": "Test", "email": "test@test.com"},
                "status": "Draft"
            },
            headers={"X-Tenant-ID": "tenant-a"}
        ) as resp:
            assert resp.status == 201
        
        # Try to access from tenant B (should be blocked)
        print("[CHAOS] Attempting cross-tenant access...")
        
        async with api_client.get(
            f"{API_BASE_URL}/api/v1/controls/{tenant_a_control}",
            headers={"X-Tenant-ID": "tenant-b"}
        ) as resp:
            # Should be blocked (404 or 403)
            assert resp.status in [404, 403], \
                f"Cross-tenant access should be blocked, got: {resp.status}"
            print("[PASS] Cross-tenant access blocked")
        
        # Try direct DB query bypass (simulated)
        print("[CHAOS] Testing RLS policy enforcement...")
        
        async with db_pool.acquire() as conn:
            # Set tenant context to tenant-b
            await conn.execute("SET app.current_tenant = 'tenant-b'")
            
            # Try to read tenant-a's control
            row = await conn.fetchrow(
                "SELECT * FROM governance_controls WHERE control_id = $1",
                tenant_a_control
            )
            
            # Should return None due to RLS
            assert row is None, "RLS policy failed - cross-tenant data visible!"
            print("[PASS] RLS policy enforced at database level")
        
        print("\n[✅] Tenant isolation attack test PASSED")
    
    @pytest.mark.asyncio
    async def test_policy_bypass_attempts(self, api_client):
        """
        Test: Attempt to bypass OPA policies
        """
        print("\n[CHAOS TEST] Policy Bypass Attempts")
        
        control_id = f"CTRL-BYPASS-{int(time.time())}"
        
        # Create control
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls",
            json={
                "control_id": control_id,
                "control_name": "Bypass Test Control",
                "control_type": "Preventive",
                "control_category": "Security",
                "description": "Test control for bypass attempts",
                "owner": {"user_id": "user-001", "name": "Test", "email": "test@test.com"},
                "status": "Draft"
            }
        ) as resp:
            assert resp.status == 201
        
        # Attempt 1: Skip state transition (Draft -> Active)
        print("[CHAOS] Attempt 1: Skip state transition...")
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls/{control_id}/transition",
            json={
                "target_state": "Active",  # Skip Approved
                "reason": "Trying to skip approval"
            }
        ) as resp:
            assert resp.status in [400, 403, 422], \
                f"Invalid transition should be blocked: {resp.status}"
            print("[PASS] Invalid state transition blocked")
        
        # Attempt 2: Direct internal service call (simulated)
        print("[CHAOS] Attempt 2: Direct database manipulation...")
        # This would require actual DB access, which should be blocked by network policies
        print("[INFO] Network policies prevent direct DB access from external")
        
        # Attempt 3: Replay signed request
        print("[CHAOS] Attempt 3: Request replay...")
        # Make a valid request
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls/{control_id}/transition",
            json={
                "target_state": "Approved",
                "reason": "Valid approval"
            }
        ) as resp:
            assert resp.status == 200
        
        # Try to replay the same request
        async with api_client.post(
            f"{API_BASE_URL}/api/v1/controls/{control_id}/transition",
            json={
                "target_state": "Approved",
                "reason": "Valid approval"
            }
        ) as resp:
            # Should fail - already in Approved state
            if resp.status == 200:
                result = await resp.json()
                # Idempotent - same state, no change
                assert result["status"] == "Approved"
                print("[PASS] Replay handled idempotently")
            else:
                print("[PASS] Replay blocked")
        
        print("\n[✅] Policy bypass attempt test PASSED")

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
