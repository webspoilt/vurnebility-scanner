#!/bin/bash

# Deployment Script for Vulnerability Scanner
# This script helps deploy the application in different environments

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
ENVIRONMENT="production"
SKIP_BUILD=false
FORCE_RECREATE=false
VERBOSE=false

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

show_help() {
    cat << EOF
Vulnerability Scanner Deployment Script

Usage: $0 [OPTIONS]

Options:
    -e, --env ENVIRONMENT       Deployment environment (development|production|staging)
    -s, --skip-build           Skip building images
    -f, --force-recreate       Force recreate containers
    -v, --verbose              Verbose output
    -h, --help                 Show this help message
    --setup                    Initial setup and configuration
    --backup                   Create backup before deployment
    --restart                  Restart services
    --status                   Show service status
    --logs                     Show service logs
    --cleanup                  Clean up old images and containers

Examples:
    $0 --setup                     # Initial setup
    $0 -e development             # Deploy to development
    $0 -e production --backup     # Deploy to production with backup
    $0 --status                   # Check status
    $0 --cleanup                  # Clean up

EOF
}

check_requirements() {
    log_info "Checking deployment requirements..."
    
    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check if Docker Compose is installed
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check if .env file exists
    if [ ! -f ".env" ]; then
        log_warning ".env file not found. Copying from .env.example..."
        cp .env.example .env
        log_warning "Please edit .env file with your configuration before continuing."
    fi
    
    log_success "Requirements check passed"
}

setup_environment() {
    log_info "Setting up environment..."
    
    # Create necessary directories
    mkdir -p logs/nginx logs/app reports backups
    
    # Set proper permissions
    chmod 755 logs reports backups
    chmod 644 .env
    
    # Create SSL directory if it doesn't exist
    mkdir -p docker/nginx/ssl
    
    # Check if SSL certificates exist for production
    if [ "$ENVIRONMENT" = "production" ]; then
        if [ ! -f "docker/nginx/ssl/cert.pem" ] || [ ! -f "docker/nginx/ssl/key.pem" ]; then
            log_warning "SSL certificates not found in docker/nginx/ssl/"
            log_warning "Please add your SSL certificates before deploying to production"
            log_warning "Expected files: cert.pem, key.pem"
            
            read -p "Continue without SSL certificates? (y/N): " -n 1 -r
            echo
            if [[ ! $REPLY =~ ^[Yy]$ ]]; then
                log_error "Deployment cancelled. Please add SSL certificates."
                exit 1
            fi
        fi
    fi
    
    log_success "Environment setup completed"
}

create_backup() {
    if [ "$ENVIRONMENT" = "production" ]; then
        log_info "Creating backup before deployment..."
        
        BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
        mkdir -p "$BACKUP_DIR"
        
        # Backup database
        docker-compose exec -T database pg_dump -U postgres vulnerability_scanner > "$BACKUP_DIR/database.sql"
        
        # Backup reports
        cp -r reports "$BACKUP_DIR/" 2>/dev/null || true
        
        # Backup configuration
        cp .env "$BACKUP_DIR/" 2>/dev/null || true
        
        log_success "Backup created in $BACKUP_DIR"
    else
        log_info "Skipping backup for non-production environment"
    fi
}

build_images() {
    if [ "$SKIP_BUILD" = false ]; then
        log_info "Building Docker images..."
        
        if [ "$VERBOSE" = true ]; then
            docker-compose build --no-cache
        else
            docker-compose build --no-cache 2>&1 | grep -E "(Step|ERROR|Successfully|Building)"
        fi
        
        log_success "Images built successfully"
    else
        log_info "Skipping image build"
    fi
}

deploy_services() {
    log_info "Deploying services to $ENVIRONMENT environment..."
    
    COMPOSE_ARGS="-f docker-compose.yml"
    
    if [ "$ENVIRONMENT" = "development" ]; then
        COMPOSE_ARGS="$COMPOSE_ARGS -f docker-compose.dev.yml"
    fi
    
    if [ "$FORCE_RECREATE" = true ]; then
        COMPOSE_ARGS="$COMPOSE_ARGS --force-recreate"
    fi
    
    # Pull latest images
    log_info "Pulling latest images..."
    docker-compose $COMPOSE_ARGS pull
    
    # Start services
    log_info "Starting services..."
    docker-compose $COMPOSE_ARGS up -d
    
    log_success "Services deployed successfully"
}

check_status() {
    log_info "Checking service status..."
    
    docker-compose ps
    
    # Check if services are healthy
    log_info "Checking service health..."
    
    if docker-compose ps | grep -q "unhealthy"; then
        log_error "Some services are unhealthy"
        return 1
    elif docker-compose ps | grep -q "exited"; then
        log_warning "Some services have exited"
        return 1
    else
        log_success "All services are running"
        return 0
    fi
}

show_logs() {
    log_info "Showing service logs..."
    docker-compose logs -f --tail=100
}

cleanup() {
    log_info "Cleaning up old images and containers..."
    
    # Remove stopped containers
    docker container prune -f
    
    # Remove unused images
    docker image prune -f
    
    # Remove unused volumes
    docker volume prune -f
    
    # Remove unused networks
    docker network prune -f
    
    # Remove old backups (keep last 7 days)
    find backups/ -name "*.sql" -mtime +7 -delete 2>/dev/null || true
    
    log_success "Cleanup completed"
}

restart_services() {
    log_info "Restarting services..."
    docker-compose restart
    log_success "Services restarted"
}

# Main script
main() {
    case "${1:-}" in
        --help|-h)
            show_help
            exit 0
            ;;
        --setup)
            check_requirements
            setup_environment
            log_success "Initial setup completed!"
            exit 0
            ;;
        --backup)
            check_requirements
            create_backup
            exit 0
            ;;
        --status)
            check_requirements
            check_status
            exit 0
            ;;
        --logs)
            check_requirements
            show_logs
            exit 0
            ;;
        --cleanup)
            cleanup
            exit 0
            ;;
        --restart)
            check_requirements
            restart_services
            check_status
            exit 0
            ;;
        *)
            # Parse other arguments
            while [[ $# -gt 0 ]]; do
                case $1 in
                    -e|--env)
                        ENVIRONMENT="$2"
                        shift 2
                        ;;
                    -s|--skip-build)
                        SKIP_BUILD=true
                        shift
                        ;;
                    -f|--force-recreate)
                        FORCE_RECREATE=true
                        shift
                        ;;
                    -v|--verbose)
                        VERBOSE=true
                        shift
                        ;;
                    *)
                        log_error "Unknown option: $1"
                        show_help
                        exit 1
                        ;;
                esac
            done
            
            # Execute deployment
            check_requirements
            setup_environment
            
            if [ "$ENVIRONMENT" = "production" ]; then
                create_backup
            fi
            
            build_images
            deploy_services
            
            # Wait for services to be ready
            log_info "Waiting for services to be ready..."
            sleep 10
            
            # Check status
            if check_status; then
                log_success "Deployment completed successfully!"
                
                # Show URLs
                if [ "$ENVIRONMENT" = "production" ]; then
                    log_info "Application URLs:"
                    log_info "  Web Interface: https://localhost"
                    log_info "  API Documentation: https://localhost/api/docs"
                    log_info "  Health Check: https://localhost/api/health"
                else
                    log_info "Application URLs:"
                    log_info "  Web Interface: http://localhost"
                    log_info "  API Documentation: http://localhost/api/docs"
                    log_info "  Health Check: http://localhost/api/health"
                fi
            else
                log_error "Deployment failed. Check logs with: $0 --logs"
                exit 1
            fi
            ;;
    esac
}

# Run main function with all arguments
main "$@"