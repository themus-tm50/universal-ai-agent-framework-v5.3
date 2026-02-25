# ============================================
# Vault Configuration
# Secrets Management for Governance OS
# ============================================

# Storage backend
storage "file" {
  path = "/vault/data"
}

# Listener configuration
listener "tcp" {
  address     = "0.0.0.0:8200"
  tls_disable = "true"  # Enable TLS in production
  
  # TLS configuration for production
  # tls_cert_file = "/vault/certs/vault.crt"
  # tls_key_file  = "/vault/certs/vault.key"
}

# API address
api_addr = "http://vault:8200"
cluster_addr = "http://vault:8201"

# UI configuration
ui = true

# Default lease TTL
default_lease_ttl = "768h"  # 32 days
max_lease_ttl = "8760h"     # 1 year

# Plugin directory
plugin_directory = "/vault/plugins"

# Telemetry
telemetry {
  prometheus_retention_time = "30s"
  disable_hostname = false
}

# Seal configuration (use auto-unseal in production with cloud KMS)
# seal "awskms" {
#   region     = "us-east-1"
#   kms_key_id = "arn:aws:kms:us-east-1:123456789:key/governance-vault"
# }

# Audit device
audit "file" {
  path = "/vault/logs/audit.log"
}

# Enable audit logging
audit "stdout" {
  description = "Enable audit logging to stdout for container environments"
}
