#!/bin/bash
# Enterprise Setup Script
# Version: 5.3.1
# Author: Surasak Srisa-ard

set -e  # Exit on error
set -u  # Error on undefined variables
set -o pipefail  # Fail on error in pipeline

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Environment variables
export ENVIRONMENT="${ENVIRONMENT:-production}"
export COMPLIANCE_REGION="${COMPLIANCE_REGION:-TH}"

# Directories
BASE_DIR=$(pwd)
CONFIG_DIR="$BASE_DIR/deployment"
POLICY_DIR="$BASE_DIR/policy-registry"
DB_DIR="$BASE_DIR/database"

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

# Check prerequisites
check_prerequisites() {
    log "Checking prerequisites..."
    
    # Check for required tools
    local required_tools=("docker" "docker-compose" "python3" "pip" "envsubst")
    for tool in "${required_tools[@]}"; do
        if ! command -v "$tool" &> /dev/null; then
            error "Required tool not found: $tool"
        fi
    done
    
    # Check Python version
    local python_version=$(python3 --version | awk '{print $2}')
    if [[ "$(printf '%s\n' "3.10" "$python_version" | sort -V | head -n1)" != "3.10" ]]; then
        error "Python 3.10 or higher is required (found $python_version)"
    fi
    
    success "Prerequisites check passed"
}

# Setup environment
setup_environment() {
    log "Setting up environment..."
    
    # Create .env file if not exists
    if [ ! -f ".env" ]; then
        if [ -f "$CONFIG_DIR/.env.example" ]; then
            cp "$CONFIG_DIR/.env.example" .env
            success "Created .env from example file"
        else
            error "Environment example file not found"
        fi
    fi
    
    # Check for required environment variables
    local required_vars=(
        "DB_PASSWORD"
        "JWT_SECRET"
        "SLACK_WEBHOOK_URL"
        "LINE_CHANNEL_TOKEN"
        "EMAIL_SMTP_HOST"
        "GRAFANA_PASSWORD"
    )
    
    for var in "${required_vars[@]}"; do
        if ! grep -q "^$var=" .env; then
            warning "Environment variable $var not set in .env"
        fi
    done
    
    # Generate secure secrets if not set
    if ! grep -q "^DB_PASSWORD=" .env || grep -q "your_secure_password_here" .env; then
        sed -i "s/your_secure_password_here/$(openssl rand -hex 16)/" .env
    fi
    
    if ! grep -q "^JWT_SECRET=" .env || grep -q "your_jwt_secret_min_32_chars" .env; then
        sed -i "s/your_jwt_secret_min_32_chars/$(openssl rand -base64 32 | tr -d '=+/')/" .env
    fi
    
    success "Environment setup completed"
}

# Setup database
setup_database() {
    log "Setting up database..."
    
    # Start database container
    log "Starting PostgreSQL container..."
    docker-compose -f "$CONFIG_DIR/docker-compose.yml" up -d postgres
    
    # Wait for database to be ready
    log "Waiting for database to be ready..."
    MAX_ATTEMPTS=30
    ATTEMPT=0
    until docker-compose -f "$CONFIG_DIR/docker-compose.yml" exec postgres pg_isready -U admin; do
        ATTEMPT=$((ATTEMPT+1))
        if [ $ATTEMPT -ge $MAX_ATTEMPTS ]; then
            error "Database failed to start after $MAX_ATTEMPTS attempts"
        fi
        sleep 2
    done
    
    # Initialize database schema
    log "Initializing database schema..."
    docker-compose -f "$CONFIG_DIR/docker-compose.yml" exec postgres psql -U admin -d governance -f /docker-entrypoint-initdb.d/01-schema.sql
    
    success "Database setup completed"
}

# Setup policy registry
setup_policy_registry() {
    log "Setting up policy registry..."
    
    # Validate policy files
    log "Validating policy files..."
    for policy_file in "$POLICY_DIR"/*.yaml; do
        if ! yamllint "$policy_file" &> /dev/null; then
            warning "Policy file $policy_file has linting issues"
        fi
        
        # Check policy version format
        if ! grep -q "policy_version: [0-9]\{4\}\.[0-9]\{2\}\.[0-9]\{2\}\.[0-9]\{2\}" "$policy_file"; then
            warning "Policy file $policy_file has invalid version format"
        fi
    done
    
    # Check for required policies
    required_policies=(
        "rbac.roles"
        "agent_capabilities"
        "escalation_matrix"
        "gates"
        "rate_limits"
    )
    
    for policy in "${required_policies[@]}"; do
        found=false
        for policy_file in "$POLICY_DIR"/*.yaml; do
            if grep -q "$policy:" "$policy_file"; then
                found=true
                break
            fi
        done
        
        if [ "$found" = false ]; then
            warning "Required policy '$policy' not found in policy registry"
        fi
    done
    
    success "Policy registry setup completed"
}

# Setup monitoring
setup_monitoring() {
    log "Setting up monitoring..."
    
    # Check if Grafana password is set
    if grep -q "GF_SECURITY_ADMIN_PASSWORD=admin" .env; then
        warning "Default Grafana password is still set - please change it"
    fi
    
    # Start monitoring stack
    log "Starting monitoring services..."
    docker-compose -f "$CONFIG_DIR/docker-compose.yml" up -d prometheus grafana jaeger
    
    success "Monitoring setup completed"
}

# Run compliance checks
run_compliance_checks() {
    log "Running compliance checks..."
    
    # Check for PDPA compliance
    if [ "$COMPLIANCE_REGION" = "TH" ]; then
        log "Performing Thai PDPA compliance check..."
        
        # Check audit retention
        retention=$(grep "AUDIT_RETENTION_DAYS" .env | cut -d '=' -f2)
        if [ -z "$retention" ] || [ "$retention" -lt 365 ]; then
            warning "Audit retention should be at least 365 days for PDPA compliance"
        fi
        
        # Check data processing region
        region=$(grep "COMPLIANCE_REGION" .env | cut -d '=' -f2)
        if [ "$region" != "TH" ]; then
            error "COMPLIANCE_REGION must be TH for Thai PDPA compliance"
        fi
    fi
    
    # Check for ISO 27001 compliance
    log "Performing ISO 27001 compliance check..."
    
    # Check for audit trail
    if ! grep -q "AUDIT_ENABLED=true" .env; then
        warning "Audit trail is not enabled - required for ISO 27001"
    fi
    
    # Check for encryption
    if ! grep -q "ENCRYPTION_AT_REST=AES-256" .env; then
        warning "Encryption at rest should be AES-256 for ISO 27001"
    fi
    
    success "Compliance checks completed"
}

# Final verification
verify_setup() {
    log "Verifying setup..."
    
    # Check if all services are running
    log "Checking service status..."
    docker-compose -f "$CONFIG_DIR/docker-compose.yml" ps
    
    # Check API availability
    log "Checking API availability..."
    MAX_ATTEMPTS=10
    ATTEMPT=0
    while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
        if curl -s http://localhost:8080/health/readiness > /dev/null; then
            success "API is available"
            break
        fi
        ATTEMPT=$((ATTEMPT+1))
        sleep 3
    done
    
    if [ $ATTEMPT -eq $MAX_ATTEMPTS ]; then
        warning "API not available after $MAX_ATTEMPTS attempts"
    fi
    
    # Check policy registry
    log "Checking policy registry..."
    if [ -z "$(ls -A $POLICY_DIR)" ]; then
        warning "Policy registry directory is empty"
    else
        success "Found $(ls $POLICY_DIR | wc -l) policy files"
    fi
    
    success "Setup verification completed"
}

# Main execution
main() {
    echo -e "${GREEN}==========================================${NC}"
    echo -e "${GREEN}  Universal AI-Agent Governance Framework${NC}"
    echo -e "${GREEN}           Enterprise Setup Script        ${NC}"
    echo -e "${GREEN}               Version: 5.3.1             ${NC}"
    echo -e "${GREEN}==========================================${NC}"
    echo
    
    log "Starting enterprise setup (Environment: $ENVIRONMENT, Compliance Region: $COMPLIANCE_REGION)"
    
    check_prerequisites
    setup_environment
    setup_database
    setup_policy_registry
    setup_monitoring
    run_compliance_checks
    verify_setup
    
    echo
    success "Enterprise setup completed successfully!"
    echo
    echo -e "Next steps:"
    echo -e "1. Review and customize your .env file"
    echo -e "2. Start the full system: ${YELLOW}docker-compose -f deployment/docker-compose.yml up -d${NC}"
    echo -e "3. Access the API documentation: ${YELLOW}http://localhost:8080/docs${NC}"
    echo -e "4. Access Grafana dashboard: ${YELLOW}http://localhost:3000${NC}"
    echo
    echo -e "For production deployment, ensure:"
    echo -e "- Secrets are stored in a secure vault"
    echo -e "- Database backups are configured"
    echo -e "- Monitoring alerts are set up"
    echo
}

# Run main function
main "$@"
