# Quick Installation Guide

This guide will help you get the Vulnerability Scanner up and running in minutes.

## Prerequisites

- **Docker** and **Docker Compose** installed
- **Git** (to clone the repository)
- At least **2GB RAM** and **5GB disk space**

## Installation Steps

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/vulnerability-scanner.git
cd vulnerability-scanner
```

### 2. Initial Setup
```bash
# Make the deployment script executable (optional)
chmod +x docker/scripts/deploy.sh

# Run initial setup
./docker/scripts/deploy.sh --setup
```

### 3. Configure Environment
```bash
# Copy the example environment file
cp .env.example .env

# Edit the configuration (recommended for production)
nano .env
```

**Important settings to change:**
- `SECRET_KEY` - Generate a strong 32+ character secret key
- `POSTGRES_PASSWORD` - Use a strong database password
- `CORS_ORIGINS` - Set to your domain for production

### 4. Deploy the Application
```bash
# Start all services
docker-compose up -d

# Or use the deployment script for advanced options
./docker/scripts/deploy.sh -e production
```

### 5. Verify Installation
```bash
# Check service status
docker-compose ps

# Check application health
curl http://localhost/api/health
```

### 6. Access the Application
- **Web Interface**: http://localhost
- **API Documentation**: http://localhost/api/docs
- **Admin Panel**: http://localhost/admin (if admin user)

## Default Login

- **Admin**: admin@localhost / admin123
- **User**: test@localhost / test123

**⚠️ Change these passwords immediately after first login!**

## Quick Commands

```bash
# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Restart services
docker-compose restart

# Update application
docker-compose pull
docker-compose up -d

# Check status
./docker/scripts/deploy.sh --status
```

## Troubleshooting

### Port Conflicts
If ports 80, 443, 8000, or 5432 are in use:
```bash
# Edit docker-compose.yml and change port mappings
# Example: Change "8000:8000" to "8001:8000"
```

### Database Issues
```bash
# Reset database
docker-compose down -v
docker-compose up -d database
```

### Memory Issues
```bash
# Check available memory
docker system df

# Clean up unused images/containers
docker system prune -f
```

## Next Steps

1. **Create your first admin user** after deployment
2. **Configure SSL certificates** for production
3. **Set up monitoring and logging**
4. **Review and customize** scan configurations
5. **Read the full documentation** in README.md

## Support

- 📖 **Documentation**: See README.md
- 🐛 **Issues**: GitHub Issues
- 💬 **Discussions**: GitHub Discussions
- 🔒 **Security**: security@yourdomain.com

---

**Need help?** Check the troubleshooting section in README.md or open an issue on GitHub.