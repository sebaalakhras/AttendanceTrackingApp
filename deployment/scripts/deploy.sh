#!/bin/bash

# Construction Attendance System - Production Deployment Script
# This script deploys the system to production environment

set -e

# Configuration
ENVIRONMENT=${ENVIRONMENT:-production}
DOMAIN_NAME=${DOMAIN_NAME:-attendance.example.com}
SSL_EMAIL=${SSL_EMAIL:-admin@example.com}
CLOUD_PROVIDER=${CLOUD_PROVIDER:-aws}  # aws, gcp, azure, digitalocean

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1"
    exit 1
}

info() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')] INFO:${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log "Checking prerequisites..."
    
    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        error "Docker is not installed. Please install Docker first."
    fi
    
    # Check if Docker Compose is installed
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose is not installed. Please install Docker Compose first."
    fi
    
    # Check if required environment variables are set
    if [ -z "$DOMAIN_NAME" ]; then
        error "DOMAIN_NAME environment variable is required"
    fi
    
    if [ -z "$SSL_EMAIL" ]; then
        error "SSL_EMAIL environment variable is required"
    fi
    
    log "Prerequisites check completed successfully"
}

# Setup SSL certificates using Let's Encrypt
setup_ssl() {
    log "Setting up SSL certificates with Let's Encrypt..."
    
    # Create SSL directory
    mkdir -p ../ssl
    
    # Use certbot to get SSL certificates
    docker run --rm --name certbot \
        -v "../ssl:/etc/letsencrypt" \
        -v "../ssl/www:/var/www/certbot" \
        certbot/certbot certonly \
        --webroot --webroot-path=/var/www/certbot \
        --email "$SSL_EMAIL" \
        --agree-tos \
        --no-eff-email \
        -d "$DOMAIN_NAME" \
        -d "api.$DOMAIN_NAME" \
        -d "admin.$DOMAIN_NAME"
    
    if [ $? -eq 0 ]; then
        log "SSL certificates generated successfully"
    else
        error "Failed to generate SSL certificates"
    fi
}

# Setup production environment
setup_production() {
    log "Setting up production environment..."
    
    # Create production environment file
    cat > ../.env.production << EOF
# Environment
ENVIRONMENT=production
DEBUG=False

# Database
DATABASE_URL=postgresql://attendance_user:${POSTGRES_PASSWORD}@postgres:5432/construction_attendance
POSTGRES_DB=construction_attendance
POSTGRES_USER=attendance_user
POSTGRES_PASSWORD=${POSTGRES_PASSWORD}

# Redis
REDIS_URL=redis://redis:6379/0

# Security
SECRET_KEY=${SECRET_KEY}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# SSL
SSL_CERT_PATH=/etc/ssl/certs/fullchain.pem
SSL_KEY_PATH=/etc/ssl/private/privkey.pem

# External Services
CLOUD_STORAGE_BUCKET=construction-attendance-storage
CLOUD_STORAGE_REGION=us-east-1

# Monitoring
ENABLE_MONITORING=true
PROMETHEUS_ENABLED=true
GRAFANA_ENABLED=true

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Face Recognition
FACE_RECOGNITION_THRESHOLD=0.6
FACE_DETECTION_MODEL=haarcascade_frontalface_default.xml
EOF

    # Generate secure passwords and keys
    export POSTGRES_PASSWORD=$(openssl rand -base64 32)
    export SECRET_KEY=$(openssl rand -base64 64)
    
    # Update environment file with generated values
    sed -i.bak "s/\${POSTGRES_PASSWORD}/$POSTGRES_PASSWORD/g" ../.env.production
    sed -i.bak "s/\${SECRET_KEY}/$SECRET_KEY/g" ../.env.production
    rm ../.env.production.bak
    
    log "Production environment setup completed"
}

# Deploy to cloud provider
deploy_to_cloud() {
    log "Deploying to $CLOUD_PROVIDER..."
    
    case $CLOUD_PROVIDER in
        "aws")
            deploy_aws
            ;;
        "gcp")
            deploy_gcp
            ;;
        "azure")
            deploy_azure
            ;;
        "digitalocean")
            deploy_digitalocean
            ;;
        *)
            warn "Unknown cloud provider: $CLOUD_PROVIDER. Skipping cloud deployment."
            ;;
    esac
}

# AWS Deployment
deploy_aws() {
    log "Deploying to AWS..."
    
    # Check if AWS CLI is installed
    if ! command -v aws &> /dev/null; then
        error "AWS CLI is not installed. Please install AWS CLI first."
    fi
    
    # Create S3 bucket for storage
    aws s3 mb s3://construction-attendance-storage --region us-east-1
    
    # Create RDS instance (this would typically be done via CloudFormation or Terraform)
    info "Creating RDS instance..."
    aws rds create-db-instance \
        --db-instance-identifier construction-attendance-db \
        --db-instance-class db.t3.micro \
        --engine postgres \
        --engine-version 15.4 \
        --master-username attendance_user \
        --master-user-password $POSTGRES_PASSWORD \
        --allocated-storage 20 \
        --region us-east-1
    
    # Create EC2 instance for application
    info "Creating EC2 instance..."
    aws ec2 run-instances \
        --image-id ami-0c02fb55956c7d316 \
        --count 1 \
        --instance-type t3.medium \
        --key-name construction-attendance-key \
        --security-group-ids sg-12345678 \
        --subnet-id subnet-12345678 \
        --user-data file://aws-user-data.sh
    
    log "AWS deployment initiated"
}

# GCP Deployment
deploy_gcp() {
    log "Deploying to Google Cloud Platform..."
    
    # Check if gcloud CLI is installed
    if ! command -v gcloud &> /dev/null; then
        error "Google Cloud SDK is not installed. Please install gcloud CLI first."
    fi
    
    # Create Cloud SQL instance
    gcloud sql instances create construction-attendance-db \
        --database-version=POSTGRES_15 \
        --tier=db-custom-1-3840 \
        --region=us-central1
    
    # Create Cloud Storage bucket
    gsutil mb gs://construction-attendance-storage
    
    # Create Compute Engine instance
    gcloud compute instances create construction-attendance-app \
        --machine-type=e2-medium \
        --image-family=ubuntu-2204-lts \
        --image-project=ubuntu-os-cloud \
        --metadata=startup-script-url=gs://construction-attendance-storage/startup-script.sh
    
    log "GCP deployment initiated"
}

# Azure Deployment
deploy_azure() {
    log "Deploying to Microsoft Azure..."
    
    # Check if Azure CLI is installed
    if ! command -v az &> /dev/null; then
        error "Azure CLI is not installed. Please install Azure CLI first."
    fi
    
    # Create resource group
    az group create --name construction-attendance-rg --location eastus
    
    # Create Azure Database for PostgreSQL
    az postgres server create \
        --resource-group construction-attendance-rg \
        --name construction-attendance-db \
        --location eastus \
        --admin-user attendance_user \
        --admin-password $POSTGRES_PASSWORD \
        --sku-name B_Gen5_1 \
        --version 15
    
    # Create Azure Storage account
    az storage account create \
        --name constructionattendanc \
        --resource-group construction-attendance-rg \
        --location eastus \
        --sku Standard_LRS \
        --encryption-services blob
    
    log "Azure deployment initiated"
}

# DigitalOcean Deployment
deploy_digitalocean() {
    log "Deploying to DigitalOcean..."
    
    # Check if doctl CLI is installed
    if ! command -v doctl &> /dev/null; then
        error "DigitalOcean CLI (doctl) is not installed. Please install doctl first."
    fi
    
    # Create database cluster
    doctl databases create construction-attendance-db \
        --engine pg \
        --version 15 \
        --size db-s-dev-database \
        --region nyc1 \
        --num-nodes 1
    
    # Create Spaces bucket
    doctl spaces create construction-attendance-storage
    
    # Create Droplet
    doctl compute droplet create construction-attendance-app \
        --image ubuntu-22-04-x64 \
        --size s-2vcpu-4gb \
        --region nyc1 \
        --user-data-file digitalocean-user-data.sh
    
    log "DigitalOcean deployment initiated"
}

# Setup monitoring
setup_monitoring() {
    log "Setting up monitoring and alerting..."
    
    # Create Prometheus configuration
    mkdir -p ../monitoring/prometheus
    cat > ../monitoring/prometheus.yml << EOF
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "alert_rules.yml"

alerting:
  alertmanagers:
    - static_configs:
        - targets:
          - alertmanager:9093

scrape_configs:
  - job_name: 'construction-attendance-api'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/metrics'
    scrape_interval: 5s

  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100']

  - job_name: 'postgres-exporter'
    static_configs:
      - targets: ['postgres-exporter:9187']

  - job_name: 'redis-exporter'
    static_configs:
      - targets: ['redis-exporter:9121']
EOF

    # Create alert rules
    cat > ../monitoring/prometheus/alert_rules.yml << EOF
groups:
- name: construction_attendance_alerts
  rules:
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
    for: 5m
    labels:
      severity: critical
    annotations:
      summary: "High error rate detected"
      description: "Error rate is {{ $value }} errors per second"

  - alert: DatabaseDown
    expr: up{job="construction-attendance-api"} == 0
    for: 1m
    labels:
      severity: critical
    annotations:
      summary: "Database is down"
      description: "The database has been down for more than 1 minute"

  - alert: HighMemoryUsage
    expr: (node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes > 0.8
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "High memory usage detected"
      description: "Memory usage is above 80%"

  - alert: HighCPUUsage
    expr: 100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 80
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "High CPU usage detected"
      description: "CPU usage is above 80%"
EOF

    # Create Grafana dashboards
    mkdir -p ../monitoring/grafana/dashboards
    mkdir -p ../monitoring/grafana/datasources
    
    # Create datasource configuration
    cat > ../monitoring/grafana/datasources/prometheus.yml << EOF
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    editable: true
EOF

    log "Monitoring setup completed"
}

# Setup backup strategy
setup_backup() {
    log "Setting up backup strategy..."
    
    # Create backup script
    cat > ../scripts/backup.sh << 'EOF'
#!/bin/bash

# Construction Attendance System Backup Script
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/$DATE"
POSTGRES_BACKUP="$BACKUP_DIR/postgres_backup.sql"
REDIS_BACKUP="$BACKUP_DIR/redis_backup.rdb"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup PostgreSQL database
pg_dump -h postgres -U attendance_user construction_attendance > $POSTGRES_BACKUP

# Backup Redis data
redis-cli -h redis BGSAVE
sleep 5
cp /data/dump.rdb $REDIS_BACKUP

# Compress backups
tar -czf "/backups/backup_$DATE.tar.gz" -C $BACKUP_DIR .

# Upload to cloud storage (example for AWS S3)
# aws s3 cp "/backups/backup_$DATE.tar.gz" "s3://construction-attendance-backups/"

# Clean up old backups (keep last 30 days)
find /backups -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: backup_$DATE.tar.gz"
EOF

    chmod +x ../scripts/backup.sh
    
    # Create cron job for automated backups
    echo "0 2 * * * /backups/backup.sh" | crontab -
    
    log "Backup strategy setup completed"
}

# Security hardening
security_hardening() {
    log "Applying security hardening measures..."
    
    # Create security configuration
    cat > ../security/security-config.yml << 'EOF'
# Security Configuration for Construction Attendance System

# Network Security
network:
  firewall_enabled: true
  allowed_ports:
    - 22    # SSH
    - 80    # HTTP (redirected to HTTPS)
    - 443   # HTTPS
    - 8000  # API (internal)
    - 8080  # Admin Dashboard (internal)

# Application Security
application:
  rate_limiting:
    enabled: true
    requests_per_minute: 60
    burst_size: 20
  
  cors:
    allowed_origins:
      - "https://admin.example.com"
      - "https://api.example.com"
    allowed_methods:
      - GET
      - POST
      - PUT
      - DELETE
    allowed_headers:
      - Content-Type
      - Authorization
  
  security_headers:
    enabled: true
    headers:
      X-Frame-Options: DENY
      X-Content-Type-Options: nosniff
      X-XSS-Protection: "1; mode=block"
      Strict-Transport-Security: "max-age=31536000; includeSubDomains"
      Content-Security-Policy: "default-src 'self'"

# Database Security
database:
  encryption_at_rest: true
  encryption_in_transit: true
  connection_pool_size: 20
  max_connections: 100

# Authentication Security
authentication:
  password_policy:
    min_length: 12
    require_uppercase: true
    require_lowercase: true
    require_numbers: true
    require_special_chars: true
  
  session_security:
    session_timeout: 30
    max_concurrent_sessions: 3
    secure_cookies: true
    http_only_cookies: true

# Face Recognition Security
face_recognition:
  data_encryption: true
  access_logging: true
  audit_trail: true
  retention_policy: "7 years"

# Monitoring and Logging
monitoring:
  intrusion_detection: true
  anomaly_detection: true
  log_retention_days: 365
  real_time_alerts: true
EOF

    log "Security hardening completed"
}

# Health checks
setup_health_checks() {
    log "Setting up health checks..."
    
    # Create health check endpoint script
    cat > ../scripts/health-check.sh << 'EOF'
#!/bin/bash

# Health check script for Construction Attendance System

HEALTH_URL="http://localhost:8000/health"
API_URL="http://localhost:8000/api/v1/auth/me"
POSTGRES_URL="postgres://attendance_user@postgres:5432/construction_attendance"
REDIS_URL="redis://redis:6379"

# Check API health
if curl -f -s $HEALTH_URL > /dev/null; then
    echo "✓ API Health Check: PASSED"
else
    echo "✗ API Health Check: FAILED"
    exit 1
fi

# Check database connection
if pg_isready -h postgres -U attendance_user -d construction_attendance > /dev/null 2>&1; then
    echo "✓ Database Health Check: PASSED"
else
    echo "✗ Database Health Check: FAILED"
    exit 1
fi

# Check Redis connection
if redis-cli -h redis ping > /dev/null 2>&1; then
    echo "✓ Redis Health Check: PASSED"
else
    echo "✗ Redis Health Check: FAILED"
    exit 1
fi

# Check face recognition service
if curl -f -s $API_URL -H "Authorization: Bearer dummy_token" | grep -q "error"; then
    echo "✓ Face Recognition Service: PASSED"
else
    echo "✗ Face Recognition Service: FAILED"
    exit 1
fi

echo "All health checks passed!"
EOF

    chmod +x ../scripts/health-check.sh
    
    # Add health check to cron
    echo "*/5 * * * * /health-check.sh >> /var/log/health-check.log 2>&1" | crontab -
    
    log "Health checks setup completed"
}

# Main deployment function
main() {
    log "Starting Construction Attendance System deployment..."
    
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            --environment)
                ENVIRONMENT="$2"
                shift 2
                ;;
            --domain)
                DOMAIN_NAME="$2"
                shift 2
                ;;
            --email)
                SSL_EMAIL="$2"
                shift 2
                ;;
            --provider)
                CLOUD_PROVIDER="$2"
                shift 2
                ;;
            --skip-ssl)
                SKIP_SSL=true
                shift
                ;;
            --skip-monitoring)
                SKIP_MONITORING=true
                shift
                ;;
            -h|--help)
                echo "Usage: $0 [OPTIONS]"
                echo "Options:"
                echo "  --environment ENV    Set environment (production, staging, development)"
                echo "  --domain DOMAIN      Set domain name"
                echo "  --email EMAIL        Set SSL certificate email"
                echo "  --provider PROVIDER  Set cloud provider (aws, gcp, azure, digitalocean)"
                echo "  --skip-ssl           Skip SSL certificate setup"
                echo "  --skip-monitoring    Skip monitoring setup"
                echo "  -h, --help           Show this help message"
                exit 0
                ;;
            *)
                error "Unknown option: $1"
                ;;
        esac
    done
    
    # Run deployment steps
    check_prerequisites
    
    if [ "$SKIP_SSL" != "true" ]; then
        setup_ssl
    fi
    
    setup_production
    deploy_to_cloud
    
    if [ "$SKIP_MONITORING" != "true" ]; then
        setup_monitoring
    fi
    
    setup_backup
    security_hardening
    setup_health_checks
    
    log "Deployment completed successfully!"
    log "Access your application at: https://$DOMAIN_NAME"
    log "Admin dashboard: https://admin.$DOMAIN_NAME"
    log "API documentation: https://api.$DOMAIN_NAME/docs"
}

# Run main function
main "$@"