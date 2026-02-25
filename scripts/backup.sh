#!/bin/bash
# Enterprise Backup Script
# Version: 5.3.1
# Author: Surasak Srisa-ard

set -e
set -u
set -o pipefail

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Directories
BACKUP_DIR="${BACKUP_DIR:-/backups}"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
ENCRYPTION_KEY_FILE="${ENCRYPTION_KEY_FILE:-/secrets/backup.key}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"

# Logging function
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

success() {
    echo -e "${GREEN}✓${NC} $1"
}

warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

error() {
    echo -e "${RED}✗${NC} $1"
    exit 1
}

# Create backup directory if not exists
ensure_backup_dir() {
    log "Ensuring backup directory exists..."
    
    if [ ! -d "$BACKUP_DIR" ]; then
        mkdir -p "$BACKUP_DIR"
        chmod 700 "$BACKUP_DIR"
        success "Created backup directory: $BACKUP_DIR"
    fi
    
    # Set proper permissions
    chmod 700 "$BACKUP_DIR"
    
    # Create subdirectories
    mkdir -p "$BACKUP_DIR/database"
    mkdir -p "$BACKUP_DIR/policy"
    mkdir -p "$BACKUP_DIR/audit"
    mkdir -p "$BACKUP_DIR/config"
    
    success "Backup directory structure created"
}

# Backup database
backup_database() {
    log "Starting database backup..."
    
    # Check if PostgreSQL container is running
    if ! docker inspect -f '{{.State.Running}}' ai-governance-db 2>/dev/null | grep -q 'true'; then
        warning "PostgreSQL container is not running - skipping database backup"
        return
    fi
    
    # Create database backup
    BACKUP_FILE="$BACKUP_DIR/database/governance_$TIMESTAMP.sql"
    log "Creating database backup: $BACKUP_FILE"
    
    docker exec ai-governance-db pg_dump -U admin -d governance > "$BACKUP_FILE"
    
    # Compress backup
    gzip "$BACKUP_FILE"
    BACKUP_FILE="${BACKUP_FILE}.gz"
    
    # Encrypt backup
    if [ -f "$ENCRYPTION_KEY_FILE" ]; then
        log "Encrypting database backup..."
        openssl enc -aes-256-cbc -pbkdf2 -in "$BACKUP_FILE" -out "${BACKUP_FILE}.enc" -pass "file:$ENCRYPTION_KEY_FILE"
        rm "$BACKUP_FILE"
        BACKUP_FILE="${BACKUP_FILE}.enc"
    else
        warning "Encryption key file not found - backup will not be encrypted"
    fi
    
    success "Database backup completed: $BACKUP_FILE"
}

# Backup policy registry
backup_policy_registry() {
    log "Starting policy registry backup..."
    
    POLICY_DIR="./policy-registry"
    if [ ! -d "$POLICY_DIR" ]; then
        warning "Policy registry directory not found - skipping policy backup"
        return
    fi
    
    # Create policy backup
    BACKUP_FILE="$BACKUP_DIR/policy/policy-registry_$TIMESTAMP.tar.gz"
    log "Creating policy backup: $BACKUP_FILE"
    
    tar -czf "$BACKUP_FILE" -C ./ policy-registry
    
    # Encrypt backup
    if [ -f "$ENCRYPTION_KEY_FILE" ]; then
        log "Encrypting policy backup..."
        openssl enc -aes-256-cbc -pbkdf2 -in "$BACKUP_FILE" -out "${BACKUP_FILE}.enc" -pass "file:$ENCRYPTION_KEY_FILE"
        rm "$BACKUP_FILE"
        BACKUP_FILE="${BACKUP_FILE}.enc"
    else
        warning "Encryption key file not found - backup will not be encrypted"
    fi
    
    success "Policy registry backup completed: $BACKUP_FILE"
}

# Backup audit logs
backup_audit_logs() {
    log "Starting audit logs backup..."
    
    AUDIT_DIR="./audit"
    if [ ! -d "$AUDIT_DIR" ]; then
        warning "Audit directory not found - skipping audit backup"
        return
    fi
    
    # Create audit backup
    BACKUP_FILE="$BACKUP_DIR/audit/audit-logs_$TIMESTAMP.tar.gz"
    log "Creating audit backup: $BACKUP_FILE"
    
    tar -czf "$BACKUP_FILE" -C ./ audit
    
    # Encrypt backup
    if [ -f "$ENCRYPTION_KEY_FILE" ]; then
        log "Encrypting audit backup..."
        openssl enc -aes-256-cbc -pbkdf2 -in "$BACKUP_FILE" -out "${BACKUP_FILE}.enc" -pass "file:$ENCRYPTION_KEY_FILE"
        rm "$BACKUP_FILE"
        BACKUP_FILE="${BACKUP_FILE}.enc"
    else
        warning "Encryption key file not found - backup will not be encrypted"
    fi
    
    success "Audit logs backup completed: $BACKUP_FILE"
}

# Backup configuration
backup_configuration() {
    log "Starting configuration backup..."
    
    CONFIG_FILES=(".env" "deployment/docker-compose.yml" "deployment/prometheus.yml")
    CONFIG_BACKUP_FILE="$BACKUP_DIR/config/config_$TIMESTAMP.tar.gz"
    
    # Create config backup
    log "Creating configuration backup: $CONFIG_BACKUP_FILE"
    
    # Create temporary directory for config files
    TMP_DIR=$(mktemp -d)
    for file in "${CONFIG_FILES[@]}"; do
        if [ -f "$file" ]; then
            cp "$file" "$TMP_DIR/"
        fi
    done
    
    # Tar the config files
    tar -czf "$CONFIG_BACKUP_FILE" -C "$TMP_DIR" .
    rm -rf "$TMP_DIR"
    
    # Encrypt backup
    if [ -f "$ENCRYPTION_KEY_FILE" ]; then
        log "Encrypting configuration backup..."
        openssl enc -aes-256-cbc -pbkdf2 -in "$CONFIG_BACKUP_FILE" -out "${CONFIG_BACKUP_FILE}.enc" -pass "file:$ENCRYPTION_KEY_FILE"
        rm "$CONFIG_BACKUP_FILE"
        CONFIG_BACKUP_FILE="${CONFIG_BACKUP_FILE}.enc"
    else
        warning "Encryption key file not found - backup will not be encrypted"
    fi
    
    success "Configuration backup completed: $CONFIG_BACKUP_FILE"
}

# Clean old backups
clean_old_backups() {
    log "Cleaning old backups (retention: $RETENTION_DAYS days)..."
    
    # Find and delete backups older than retention period
    find "$BACKUP_DIR" -type f -name "*.gz*" -mtime +"$RETENTION_DAYS" -exec rm {} \;
    find "$BACKUP_DIR" -type f -name "*.sql*" -mtime +"$RETENTION_DAYS" -exec rm {} \;
    
    success "Old backups cleaned up"
}

# Verify backup integrity
verify_backup() {
    log "Verifying backup integrity..."
    
    # Check database backup
    DB_BACKUP=$(find "$BACKUP_DIR/database" -type f -name "governance_$TIMESTAMP*" | head -n 1)
    if [ -n "$DB_BACKUP" ]; then
        if [[ "$DB_BACKUP" == *.enc ]]; then
            # Decrypt for verification
            TMP_FILE=$(mktemp)
            openssl enc -d -aes-256-cbc -pbkdf2 -in "$DB_BACKUP" -out "$TMP_FILE" -pass "file:$ENCRYPTION_KEY_FILE" 2>/dev/null
            if file "$TMP_FILE" | grep -q "gzip"; then
                gzip -t "$TMP_FILE" && success "Database backup integrity verified"
            else
                warning "Database backup verification failed"
            fi
            rm -f "$TMP_FILE"
        else
            if file "$DB_BACKUP" | grep -q "gzip"; then
                gzip -t "$DB_BACKUP" && success "Database backup integrity verified"
            else
                warning "Database backup verification failed"
            fi
        fi
    fi
    
    # Additional verification steps would go here
}

# Main execution
main() {
    echo -e "${GREEN}==========================================${NC}"
    echo -e "${GREEN}  Universal AI-Agent Governance Framework${NC}"
    echo -e "${GREEN}            Enterprise Backup Script      ${NC}"
    echo -e "${GREEN}               Version: 5.3.1             ${NC}"
    echo -e "${GREEN}==========================================${NC}"
    echo
    
    log "Starting enterprise backup (Timestamp: $TIMESTAMP)"
    
    ensure_backup_dir
    backup_database
    backup_policy_registry
    backup_audit_logs
    backup_configuration
    clean_old_backups
    verify_backup
    
    echo
    success "Enterprise backup completed successfully!"
    echo -e "Backup location: ${YELLOW}$BACKUP_DIR${NC}"
    echo -e "Retention period: ${YELLOW}$RETENTION_DAYS days${NC}"
    echo
    
    # Output backup summary
    echo -e "Backup summary:"
    echo -e "- Database: $(find "$BACKUP_DIR/database" -type f -name "governance_$TIMESTAMP*" | wc -l) file(s)"
    echo -e "- Policy: $(find "$BACKUP_DIR/policy" -type f -name "policy-registry_$TIMESTAMP*" | wc -l) file(s)"
    echo -e "- Audit: $(find "$BACKUP_DIR/audit" -type f -name "audit-logs_$TIMESTAMP*" | wc -l) file(s)"
    echo -e "- Configuration: $(find "$BACKUP_DIR/config" -type f -name "config_$TIMESTAMP*" | wc -l) file(s)"
    echo
}

# Run main function
main "$@"
