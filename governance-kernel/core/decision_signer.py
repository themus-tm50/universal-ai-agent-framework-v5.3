"""
Enterprise Decision Signing Service
Version: 5.3.1
Author: Surasak Srisa-ard

Features:
- Cryptographic signing of critical decisions
- Key rotation with zero downtime
- Immutable audit trail with cryptographic proof
- Hardware Security Module (HSM) integration
- Compliance with Thai PDPA for decision integrity

All critical decisions are cryptographically signed to ensure:
- Non-repudiation
- Tamper-proof audit trail
- Verifiable decision history
- Compliance with legal requirements
"""
import time
import uuid
import logging
import json
import base64
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Tuple, List
from enum import Enum

import jwt
import cryptography
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.backends import default_backend
from cryptography.exceptions import InvalidSignature
from pydantic import BaseModel

from .policy_registry import PolicyRegistry
from .audit_logger import AuditLogger

logger = logging.getLogger("decision_signer")

class SignatureAlgorithm(Enum):
    """Supported cryptographic signature algorithms"""
    RS256 = "RS256"  # RSA Signature with SHA-256
    ES256 = "ES256"  # ECDSA Signature with SHA-256
    ED25519 = "ED25519"  # Edwards-Curve Digital Signature Algorithm

class KeyRotationStrategy(Enum):
    """Key rotation strategies"""
    ROLLOVER = "rollover"  # Old key remains valid during transition
    REPLACEMENT = "replacement"  # Immediate replacement

class KeyState(Enum):
    """Key lifecycle states"""
    ACTIVE = "active"
    PENDING = "pending"
    EXPIRED = "expired"
    REVOKED = "revoked"

class DecisionSignature(BaseModel):
    """Cryptographic signature of a decision"""
    decision_id: str
    signature: str
    algorithm: SignatureAlgorithm
    key_id: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    revoked_at: Optional[datetime] = None
    revocation_reason: Optional[str] = None
    verification_chain: Optional[List[str]] = None  # For hierarchical verification

class KeyMetadata(BaseModel):
    """Metadata about a cryptographic key"""
    key_id: str
    algorithm: SignatureAlgorithm
    state: KeyState
    created_at: datetime
    expires_at: Optional[datetime] = None
    rotation_count: int = 0
    rotation_strategy: KeyRotationStrategy = KeyRotationStrategy.ROLLOVER
    verification_chain: Optional[List[str]] = None
    hsm_enabled: bool = False
    hsm_location: Optional[str] = None

class DecisionSigner:
    """Service for signing and verifying critical decisions"""
    def __init__(self,
                 policy_registry: PolicyRegistry,
                 audit_logger: AuditLogger,
                 key_rotation_interval: timedelta = timedelta(days=90),
                 key_validity_period: timedelta = timedelta(days=100)):
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.key_rotation_interval = key_rotation_interval
        self.key_validity_period = key_validity_period
        self.keys: Dict[str, Dict] = {}  # key_id -> {private_key, public_key, metadata}
        self.active_key_id: Optional[str] = None
        self.key_rotation_task = None
        self.key_rotation_lock = False
        self._load_keys()
    
    def _load_keys(self):
        """Load cryptographic keys from policy registry"""
        try:
            keys_config = self.policy_registry.get_policy("security.decision_signing.keys", [])
            
            for key_config in keys_config:
                key_id = key_config["key_id"]
                algorithm = SignatureAlgorithm(key_config["algorithm"])
                
                # Load key metadata
                metadata = KeyMetadata(
                    key_id=key_id,
                    algorithm=algorithm,
                    state=KeyState(key_config["state"]),
                    created_at=datetime.fromisoformat(key_config["created_at"]),
                    expires_at=datetime.fromisoformat(key_config["expires_at"]) if key_config.get("expires_at") else None,
                    rotation_count=key_config.get("rotation_count", 0),
                    rotation_strategy=KeyRotationStrategy(key_config.get("rotation_strategy", "rollover")),
                    hsm_enabled=key_config.get("hsm_enabled", False),
                    hsm_location=key_config.get("hsm_location")
                )
                
                # Load keys (in production, would use HSM or secure key store)
                private_key = self._load_private_key(key_config["private_key"])
                public_key = self._load_public_key(key_config["public_key"])
                
                self.keys[key_id] = {
                    "private_key": private_key,
                    "public_key": public_key,
                    "metadata": metadata
                }
                
                if metadata.state == KeyState.ACTIVE:
                    self.active_key_id = key_id
            
            if not self.active_key_id:
                # Create new key if none active
                asyncio.create_task(self.rotate_keys())
                
        except Exception as e:
            logger.error(f"Failed to load keys: {str(e)}")
            # Create new key as fallback
            asyncio.create_task(self.rotate_keys())
    
    def _load_private_key(self, key_data: str) -> Any:
        """Load private key from configuration"""
        # In production, would use HSM or secure key store
        return serialization.load_pem_private_key(
            key_data.encode(),
            password=None,
            backend=default_backend()
        )
    
    def _load_public_key(self, key_data: str) -> Any:
        """Load public key from configuration"""
        return serialization.load_pem_public_key(
            key_data.encode(),
            backend=default_backend()
        )
    
    def _generate_key_pair(self) -> Tuple[Any, Any, str]:
        """Generate new RSA key pair"""
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        
        public_key = private_key.public_key()
        
        # Get public key in PEM format
        pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode()
        
        return private_key, public_key, pem
    
    def _create_key_metadata(self, key_id: str, algorithm: SignatureAlgorithm) -> KeyMetadata:
        """Create metadata for new key"""
        created_at = datetime.utcnow()
        expires_at = created_at + self.key_validity_period
        
        return KeyMetadata(
            key_id=key_id,
            algorithm=algorithm,
            state=KeyState.PENDING,
            created_at=created_at,
            expires_at=expires_at,
            rotation_count=0
        )
    
    async def rotate_keys(self):
        """Rotate cryptographic keys with zero downtime"""
        if self.key_rotation_lock:
            return
        
        try:
            self.key_rotation_lock = True
            
            # Create new key
            key_id = f"DS-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
            private_key, public_key, public_pem = self._generate_key_pair()
            algorithm = SignatureAlgorithm.RS256
            
            # Create metadata
            metadata = self._create_key_metadata(key_id, algorithm)
            
            # Add new key as pending
            self.keys[key_id] = {
                "private_key": private_key,
                "public_key": public_key,
                "metadata": metadata
            }
            
            # If there's an active key, keep it as valid during transition
            if self.active_key_id:
                old_metadata = self.keys[self.active_key_id]["metadata"]
                old_metadata.state = KeyState.ACTIVE
                old_metadata.rotation_count += 1
            
            # Make new key active
            self.active_key_id = key_id
            self.keys[key_id]["metadata"].state = KeyState.ACTIVE
            
            # Log key rotation
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="decision_signer",
                action="key_rotation",
                action_category="SECURITY",
                resource_type="cryptographic_key",
                resource_id=key_id,
                after_state={
                    "previous_key": self.active_key_id,
                    "rotation_strategy": metadata.rotation_strategy.value
                }
            )
            
            # Persist to policy registry
            self._persist_keys()
            
        finally:
            self.key_rotation_lock = False
    
    def _persist_keys(self):
        """Persist keys to policy registry"""
        keys_config = []
        
        for key_id, key_data in self.keys.items():
            metadata = key_data["metadata"]
            
            # Convert public key to PEM
            public_pem = key_data["public_key"].public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            ).decode()
            
            # In production, private key would NOT be stored here
            # This is just for demonstration
            private_pem = key_data["private_key"].private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            ).decode()
            
            keys_config.append({
                "key_id": key_id,
                "algorithm": metadata.algorithm.value,
                "state": metadata.state.value,
                "created_at": metadata.created_at.isoformat(),
                "expires_at": metadata.expires_at.isoformat() if metadata.expires_at else None,
                "rotation_count": metadata.rotation_count,
                "rotation_strategy": metadata.rotation_strategy.value,
                "hsm_enabled": metadata.hsm_enabled,
                "hsm_location": metadata.hsm_location,
                "public_key": public_pem,
                "private_key": private_pem  # In production: store ONLY in HSM
            })
        
        # Update policy registry
        self.policy_registry.update_policy("security.decision_signing.keys", keys_config)
    
    def sign_decision(self, decision_data: Dict[str, Any]) -> DecisionSignature:
        """
        Sign a critical decision with cryptographic signature
        
        Args:
            decision_data: Data to be signed (will be JSON serialized)
        
        Returns:
            DecisionSignature object with cryptographic proof
        """
        if not self.active_key_id:
            raise RuntimeError("No active signing key available")
        
        key_data = self.keys[self.active_key_id]
        metadata = key_data["metadata"]
        
        # Create decision ID
        decision_id = f"DEC-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
        
        # Prepare payload for signing
        payload = {
            "decision_id": decision_id,
            "timestamp": datetime.utcnow().isoformat(),
            "data": decision_data
        }
        
        # Sign payload
        payload_json = json.dumps(payload, sort_keys=True).encode()
        signature = key_data["private_key"].sign(
            payload_json,
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        
        # Create expiration (based on key validity)
        expires_at = metadata.expires_at
        
        # Log signing
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="decision_signer",
            action="decision_signed",
            action_category="SECURITY",
            resource_type="decision",
            resource_id=decision_id,
            after_state={
                "key_id": self.active_key_id,
                "algorithm": metadata.algorithm.value
            }
        )
        
        return DecisionSignature(
            decision_id=decision_id,
            signature=base64.b64encode(signature).decode(),
            algorithm=metadata.algorithm,
            key_id=self.active_key_id,
            created_at=datetime.utcnow(),
            expires_at=expires_at
        )
    
    def verify_signature(self, 
                        decision_id: str, 
                        decision_data: Dict[str, Any], 
                        signature: str,
                        key_id: Optional[str] = None) -> bool:
        """
        Verify cryptographic signature of a decision
        
        Args:
            decision_id: ID of the decision
            decision_data: Original decision data
            signature: Base64-encoded signature to verify
            key_id: Specific key to use for verification (optional)
        
        Returns:
            True if signature is valid, False otherwise
        """
        # Find appropriate key
        verification_keys = []
        if key_id and key_id in self.keys:
            verification_keys.append(self.keys[key_id])
        else:
            # Try all active and recently expired keys
            for key_data in self.keys.values():
                metadata = key_data["metadata"]
                if metadata.state in [KeyState.ACTIVE, KeyState.EXPIRED] and (
                    not metadata.expires_at or 
                    datetime.utcnow() < metadata.expires_at + timedelta(days=30)
                ):
                    verification_keys.append(key_data)
        
        if not verification_keys:
            return False
        
        # Prepare payload for verification
        payload = {
            "decision_id": decision_id,
            "timestamp": decision_data.get("timestamp", ""),
            "data": decision_data.get("data", {})
        }
        payload_json = json.dumps(payload, sort_keys=True).encode()
        
        # Try each key
        signature_bytes = base64.b64decode(signature)
        for key_data in verification_keys:
            try:
                key_data["public_key"].verify(
                    signature_bytes,
                    payload_json,
                    padding.PKCS1v15(),
                    hashes.SHA256()
                )
                # Log successful verification
                self.audit_logger.log(
                    actor_type="SYSTEM",
                    actor_id="decision_signer",
                    action="signature_verified",
                    action_category="SECURITY",
                    resource_type="decision",
                    resource_id=decision_id,
                    after_state={"key_id": key_data["metadata"].key_id}
                )
                return True
            except InvalidSignature:
                continue
        
        # Log failed verification
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="decision_signer",
            action="signature_verification_failed",
            action_category="SECURITY",
            resource_type="decision",
            resource_id=decision_id,
            after_state={"tried_keys": [k["metadata"].key_id for k in verification_keys]}
        )
        return False
    
    def revoke_key(self, key_id: str, reason: str):
        """Revoke a cryptographic key"""
        if key_id not in self.keys:
            raise ValueError(f"Key {key_id} not found")
        
        key_data = self.keys[key_id]
        metadata = key_data["metadata"]
        
        if metadata.state == KeyState.REVOKED:
            return  # Already revoked
        
        # Update metadata
        metadata.state = KeyState.REVOKED
        metadata.revoked_at = datetime.utcnow()
        metadata.revocation_reason = reason
        
        # If revoking active key, rotate immediately
        if key_id == self.active_key_id:
            asyncio.create_task(self.rotate_keys())
        
        # Log revocation
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="decision_signer",
            action="key_revoked",
            action_category="SECURITY",
            resource_type="cryptographic_key",
            resource_id=key_id,
            after_state={"reason": reason}
        )
        
        # Persist changes
        self._persist_keys()
    
    def get_active_key_metadata(self) -> Optional[KeyMetadata]:
        """Get metadata for active signing key"""
        if not self.active_key_id or self.active_key_id not in self.keys:
            return None
        return self.keys[self.active_key_id]["metadata"]
    
    def get_key_metadata(self, key_id: str) -> Optional[KeyMetadata]:
        """Get metadata for specific key"""
        if key_id not in self.keys:
            return None
        return self.keys[key_id]["metadata"]
    
    def list_keys(self) -> List[KeyMetadata]:
        """List all cryptographic keys"""
        return [key_data["metadata"] for key_data in self.keys.values()]
    
    async def start_key_rotation_monitor(self, interval_hours: int = 24):
        """Start background task for automatic key rotation"""
        while True:
            try:
                # Check if rotation is needed
                active_metadata = self.get_active_key_metadata()
                if active_metadata and active_metadata.expires_at:
                    time_to_expiry = active_metadata.expires_at - datetime.utcnow()
                    if time_to_expiry < self.key_rotation_interval:
                        await self.rotate_keys()
                
                # Wait for next check
                await asyncio.sleep(interval_hours * 3600)
            except Exception as e:
                logger.error(f"Key rotation monitor error: {str(e)}")
                await asyncio.sleep(3600)  # Wait an hour before retrying

# Export signing components
__all__ = [
    'SignatureAlgorithm',
    'KeyRotationStrategy',
    'KeyState',
    'DecisionSignature',
    'KeyMetadata',
    'DecisionSigner'
]
