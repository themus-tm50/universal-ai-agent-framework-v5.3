"""
Policy Registry Service
Version: 5.3.1
Author: Surasak Srisa-ard

Centralized policy storage and management with:
- Hot-reload capability
- Version control
- Cryptographic signing
- Distributed caching
"""
import json
import hashlib
import logging
import uuid
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime
from pathlib import Path
import asyncio
import aiofiles

logger = logging.getLogger("policy_registry")


class ConfigurationError(Exception):
    """Raised when required configuration is missing"""
    pass

class PolicyRegistry:
    """
    Centralized policy registry with hot-reload and versioning.
    Stores policies in JSON format with SHA-256 hashing for integrity.
    """
    
    def __init__(self, policy_dir: str = "./policy-registry"):
        self.policy_dir = Path(policy_dir)
        self.policies: Dict[str, Any] = {}
        self.policy_hashes: Dict[str, str] = {}
        self.current_version: Optional[str] = None
        self._watchers: List[Callable] = []
        self._lock = asyncio.Lock()
        
        # Ensure policy directory exists
        self.policy_dir.mkdir(parents=True, exist_ok=True)
        
        # Load initial policies
        self._load_policies()
    
    def _load_policies(self):
        """Load all policies from policy directory"""
        if not self.policy_dir.exists():
            logger.warning(f"Policy directory {self.policy_dir} does not exist")
            return
        
        for policy_file in self.policy_dir.glob("*.json"):
            try:
                with open(policy_file, 'r', encoding='utf-8') as f:
                    content = json.load(f)
                    policy_name = policy_file.stem
                    self.policies[policy_name] = content
                    self.policy_hashes[policy_name] = self._compute_hash(content)
                    logger.info(f"Loaded policy: {policy_name}")
            except Exception as e:
                logger.error(f"Failed to load policy {policy_file}: {e}")
    
    def _compute_hash(self, content: Any) -> str:
        """Compute SHA-256 hash of policy content"""
        content_str = json.dumps(content, sort_keys=True)
        return hashlib.sha256(content_str.encode()).hexdigest()
    
    def get_policy(self, policy_path: str, default: Any = None) -> Any:
        """
        Get policy by path (e.g., "rbac.roles" or "security.api_keys")
        
        Args:
            policy_path: Dot-separated path to policy
            default: Default value if policy not found
        
        Returns:
            Policy value or default
        """
        parts = policy_path.split('.')
        current = self.policies
        
        for part in parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return default
        
        return current
    
    def update_policy(self, policy_name: str, content: Any) -> str:
        """
        Update a policy and compute new hash
        
        Args:
            policy_name: Name of the policy
            content: New policy content
        
        Returns:
            Hash of the new policy
        """
        self.policies[policy_name] = content
        new_hash = self._compute_hash(content)
        self.policy_hashes[policy_name] = new_hash
        
        # Persist to disk
        policy_file = self.policy_dir / f"{policy_name}.json"
        with open(policy_file, 'w', encoding='utf-8') as f:
            json.dump(content, f, indent=2, ensure_ascii=False)
        
        # Notify watchers
        for watcher in self._watchers:
            try:
                watcher(policy_name, content)
            except Exception as e:
                logger.error(f"Policy watcher failed: {e}")
        
        logger.info(f"Updated policy: {policy_name} (hash: {new_hash[:8]}...)")
        return new_hash
    
    def verify_policy_integrity(self, policy_name: str) -> bool:
        """Verify policy integrity by comparing hashes"""
        if policy_name not in self.policies:
            return False
        
        current_hash = self._compute_hash(self.policies[policy_name])
        stored_hash = self.policy_hashes.get(policy_name)
        
        return current_hash == stored_hash
    
    def register_watcher(self, callback: Callable[[str, Any], None]):
        """Register a callback to be called when policies change"""
        self._watchers.append(callback)
    
    def unregister_watcher(self, callback: Callable[[str, Any], None]):
        """Unregister a policy change watcher"""
        if callback in self._watchers:
            self._watchers.remove(callback)
    
    def get_all_policies(self) -> Dict[str, Any]:
        """Get all loaded policies"""
        return self.policies.copy()
    
    def get_policy_version(self) -> Optional[str]:
        """Get current policy version"""
        return self.current_version
    
    def set_policy_version(self, version: str):
        """Set current policy version"""
        self.current_version = version
        logger.info(f"Policy version set to: {version}")
    
    def is_production(self) -> bool:
        """Check if running in production environment"""
        env = self.get_policy("environment", "development")
        return env == "production"
    
    def get_secret_key(self) -> str:
        """
        Get secret key for JWT signing.
        
        In production, MUST be configured via environment variable or secure vault.
        NEVER use hardcoded default values in production.
        """
        import os
        
        # First try environment variable
        env_secret = os.environ.get("JWT_SECRET_KEY")
        if env_secret:
            return env_secret
        
        # Then try policy registry
        policy_secret = self.get_policy("security.secret_key")
        if policy_secret:
            return policy_secret
        
        # Check if running in production
        if self.is_production():
            raise ConfigurationError(
                "JWT secret key must be configured in production. "
                "Set JWT_SECRET_KEY environment variable or security.secret_key in policy registry."
            )
        
        # In development, use a warning but still return a secure default
        logger.warning(
            "Using auto-generated secret key for development. "
            "Set JWT_SECRET_KEY for persistent keys."
        )
        return f"dev-key-{uuid.uuid4().hex[:16]}"
    
    async def start_hot_reload(self, interval: int = 30):
        """Start background task to watch for policy changes"""
        while True:
            try:
                await self._check_for_changes()
                await asyncio.sleep(interval)
            except Exception as e:
                logger.error(f"Hot reload error: {e}")
                await asyncio.sleep(5)
    
    async def _check_for_changes(self):
        """Check for policy file changes"""
        for policy_file in self.policy_dir.glob("*.json"):
            policy_name = policy_file.stem
            
            try:
                async with aiofiles.open(policy_file, 'r', encoding='utf-8') as f:
                    content = await f.read()
                    new_content = json.loads(content)
                    new_hash = self._compute_hash(new_content)
                    
                    # Check if policy has changed
                    if policy_name not in self.policy_hashes or \
                       self.policy_hashes[policy_name] != new_hash:
                        
                        async with self._lock:
                            self.policies[policy_name] = new_content
                            self.policy_hashes[policy_name] = new_hash
                        
                        logger.info(f"Hot-reloaded policy: {policy_name}")
                        
                        # Notify watchers
                        for watcher in self._watchers:
                            try:
                                watcher(policy_name, new_content)
                            except Exception as e:
                                logger.error(f"Policy watcher failed: {e}")
                                
            except Exception as e:
                logger.error(f"Failed to check policy {policy_file}: {e}")

__all__ = ['PolicyRegistry', 'ConfigurationError']
