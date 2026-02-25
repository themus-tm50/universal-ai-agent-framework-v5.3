"""
Enterprise Configuration Settings
Version: 5.3.1

Centralized configuration management using Pydantic with:
- Environment variable support
- Type validation
- Secret management integration
- Compliance policy enforcement
- Multi-environment configuration

All settings comply with Thai PDPA requirements for data processing
and ISO 27001 security standards.
"""
from typing import List, Dict, Optional, Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import (
    AnyHttpUrl, 
    PostgresDsn, 
    RedisDsn,
    SecretStr,
    field_validator
)
import os
from pathlib import Path

class Settings(BaseSettings):
    """Application settings with enterprise validation"""
    
    # Basic configuration
    APP_NAME: str = "Universal AI-Agent Governance Framework"
    APP_VERSION: str = "5.3.1"
    ENVIRONMENT: Literal["development", "staging", "production"] = "production"
    DEBUG: bool = False
    
    # Compliance settings
    COMPLIANCE_REGION: Literal["TH", "SG", "US", "EU"] = "TH"
    PDPA_ENABLED: bool = True
    GDPR_ENABLED: bool = False
    ISO_27001_ENABLED: bool = True
    AUDIT_RETENTION_DAYS: int = 365
    
    # Database configuration
    POSTGRES_SERVER: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: SecretStr
    POSTGRES_DB: str
    POSTGRES_PORT: int = 5432
    SQLALCHEMY_DATABASE_URI: Optional[PostgresDsn] = None
    
    # Redis configuration
    REDIS_URL: RedisDsn
    
    # Kafka configuration
    KAFKA_BOOTSTRAP_SERVERS: str
    
    # Security configuration
    SECRET_KEY: SecretStr
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    API_KEYS: List[SecretStr] = []
    
    # Policy configuration
    POLICY_REGISTRY_PATH: str = "./policy-registry"
    POLICY_HOT_RELOAD: bool = True
    POLICY_VERSION: str = "2026.02.18.01"
    
    # Escalation configuration
    ESCALATION_DEFAULT_TIMEOUT: int = 30  # minutes
    EXECUTIVE_ESCALATION_ENABLED: bool = True
    EXECUTIVE_ESCALATION_CHANNELS: List[str] = ["sms", "phone_call"]
    
    # Agent configuration
    AGENT_HEARTBEAT_INTERVAL: int = 30  # seconds
    AGENT_TIMEOUT: int = 180  # seconds
    
    # Notification configuration
    SLACK_WEBHOOK_URL: Optional[SecretStr] = None
    EMAIL_SMTP_HOST: Optional[str] = None
    EMAIL_SMTP_PORT: Optional[int] = 587
    EMAIL_FROM_ADDRESS: Optional[str] = "ai-governance@enterprise.com"
    LINE_CHANNEL_TOKEN: Optional[SecretStr] = None
    PAGERDUTY_INTEGRATION_KEY: Optional[SecretStr] = None
    
    # Monitoring configuration
    METRICS_ENABLED: bool = True
    TRACE_ENABLED: bool = True
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    
    # Path configuration
    BASE_DIR: Path = Path(__file__).parent.parent
    AUDIT_LOG_DIR: Path = BASE_DIR / "audit"
    POLICY_REGISTRY_DIR: Path = BASE_DIR / "policy-registry"
    DATABASE_SCHEMA_DIR: Path = BASE_DIR / "database"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    @field_validator("SQLALCHEMY_DATABASE_URI", mode="before")
    @classmethod
    def assemble_db_connection(cls, v, values):
        if isinstance(v, str):
            return v
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=values.data.get("POSTGRES_USER"),
            password=values.data.get("POSTGRES_PASSWORD").get_secret_value(),
            host=values.data.get("POSTGRES_SERVER"),
            port=values.data.get("POSTGRES_PORT"),
            path=f"/{values.data.get('POSTGRES_DB') or ''}",
        )
    
    @field_validator("PDPA_ENABLED", mode="after")
    def validate_pdpa_compliance(cls, v, values):
        if v and values.data.get("COMPLIANCE_REGION") != "TH":
            raise ValueError("PDPA can only be enabled for Thailand region")
        return v
    
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.ENVIRONMENT == "production"
    
    def is_compliance_mode(self) -> bool:
        """Check if compliance mode is enabled"""
        return self.PDPA_ENABLED or self.GDPR_ENABLED

# Create settings instance
settings = Settings()

# Ensure audit directory exists
if not settings.AUDIT_LOG_DIR.exists():
    settings.AUDIT_LOG_DIR.mkdir(parents=True, exist_ok=True)
