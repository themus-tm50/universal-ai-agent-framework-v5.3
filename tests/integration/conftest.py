"""
Pytest Configuration for Integration Tests
Governance OS v9.0
"""

import pytest
import asyncio
from typing import Generator
import os

# Test configuration
def pytest_configure(config):
    """Configure pytest"""
    config.addinivalue_line(
        "markers", "lifecycle: marks tests as full lifecycle tests"
    )
    config.addinivalue_line(
        "markers", "chaos: marks tests as chaos engineering tests"
    )
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )

def pytest_collection_modifyitems(config, items):
    """Modify test collection"""
    # Add markers based on test file
    for item in items:
        if "test_full_lifecycle" in item.nodeid:
            item.add_marker(pytest.mark.lifecycle)
            item.add_marker(pytest.mark.slow)
        elif "test_chaos" in item.nodeid:
            item.add_marker(pytest.mark.chaos)
            item.add_marker(pytest.mark.slow)

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
def test_config():
    """Test configuration"""
    return {
        "api_base_url": os.getenv("API_BASE_URL", "http://localhost:8000"),
        "kafka_bootstrap": os.getenv("KAFKA_BOOTSTRAP", "localhost:9092"),
        "postgres_dsn": os.getenv(
            "POSTGRES_DSN",
            "postgresql://governance_user:governance_pass@localhost:5432/governance_os"
        ),
        "redis_url": os.getenv("REDIS_URL", "redis://localhost:6379"),
        "opa_url": os.getenv("OPA_URL", "http://localhost:8181/v1/data/governance/decision"),
        "test_timeout": int(os.getenv("TEST_TIMEOUT", "60")),
        "chaos_enabled": os.getenv("CHAOS_TESTS_ENABLED", "true").lower() == "true"
    }

@pytest.fixture(scope="function")
async def cleanup_test_data():
    """Cleanup test data after each test"""
    created_entities = []
    
    yield created_entities
    
    # Cleanup after test
    # This would connect to DB and delete test data
    # Implementation depends on your cleanup strategy
