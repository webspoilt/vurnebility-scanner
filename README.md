<div align="center">

# Web Application Vulnerability Scanner

<img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
<img src="https://img.shields.io/badge/FastAPI-0.104-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
<img src="https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React"/>
<img src="https://img.shields.io/badge/PostgreSQL-15-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL"/>
<img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"/>
<img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License"/>

<br/>

**A comprehensive, production-ready web application vulnerability scanner for detecting OWASP Top 10 vulnerabilities**

[Features](#-features) · [Quick Start](#-quick-start) · [Documentation](#-api-documentation) · [Architecture](#-architecture) · [Contributing](#-contributing)

</div>

---

## Table of Contents

- [About The Project](#about-the-project)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Quick Start](#-quick-start)
- [Project Structure](#-project-structure)
- [Environment Variables](#-environment-variables)
- [API Documentation](#-api-documentation)
- [Database Schema](#-database-schema)
- [Usage Guide](#-usage-guide)
- [Security Considerations](#-security-considerations)
- [Deployment](#-deployment)
- [Troubleshooting](#-troubleshooting)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)

---

## About The Project

**Web Application Vulnerability Scanner** is a professional-grade security assessment tool designed to detect OWASP Top 10 vulnerabilities in web applications. Built with modern technologies including FastAPI, React, and PostgreSQL, it provides comprehensive scanning capabilities with an intuitive user interface.

### Who Is This For?

| User Type | Use Case |
|-----------|----------|
| **Security Professionals** | Conduct authorized penetration testing and vulnerability assessments |
| **Development Teams** | Integrate security testing into CI/CD pipelines |
| **System Administrators** | Regular security audits of web infrastructure |
| **Security Researchers** | Study and analyze common web vulnerabilities |
| **Educational Institutions** | Teaching web security concepts and practices |

### Why This Scanner?

- **Comprehensive Coverage** - Detects SQL Injection, XSS, CSRF, and more
- **Professional Reports** - Generate detailed PDF reports with remediation guidance
- **Modern Architecture** - Async processing, real-time progress, scalable design
- **Easy Deployment** - Docker-ready with production configurations
- **Open Source** - Fully customizable and extensible

---

## Features

### Security Scanning Capabilities

| Feature | Description | Severity Detection |
|---------|-------------|-------------------|
| **SQL Injection** | Tests for SQL injection in GET/POST parameters | Critical/High |
| **Cross-Site Scripting (XSS)** | Detects reflected and stored XSS vulnerabilities | High/Medium |
| **Cross-Site Request Forgery (CSRF)** | Checks for missing CSRF protection | Medium |
| **Directory Traversal** | Tests for path traversal vulnerabilities | High |
| **Security Headers Analysis** | Analyzes HTTP security headers configuration | Low/Medium |
| **SSL/TLS Configuration** | Checks certificate validity and protocol security | High |

### User Interface Features

| Feature | Description | Status |
|---------|-------------|--------|
| **Modern React Dashboard** | Responsive dark theme with real-time updates | Ready |
| **Live Scan Progress** | Real-time progress bars and status updates | Ready |
| **Detailed Reports** | Comprehensive findings with remediation advice | Ready |
| **PDF Export** | Professional downloadable reports | Ready |
| **Scan History** | Search, filter, and review previous scans | Ready |
| **Admin Panel** | User management and system statistics | Ready |

### Backend & API Features

| Feature | Description | Status |
|---------|-------------|--------|
| **FastAPI Backend** | High-performance async API with auto-documentation | Ready |
| **JWT Authentication** | Secure token-based authentication | Ready |
| **Background Processing** | Async scan processing with progress tracking | Ready |
| **Rate Limiting** | Protection against API abuse | Ready |
| **Role-Based Access** | Admin and user role separation | Ready |
| **Audit Logging** | Complete scan and activity logging | Ready |

### Security Features

| Feature | Description | Status |
|---------|-------------|--------|
| **Password Hashing** | bcrypt-based secure password storage | Ready |
| **Input Validation** | Comprehensive request validation with Pydantic | Ready |
| **CORS Protection** | Configurable cross-origin policies | Ready |
| **SQL Injection Prevention** | Parameterized queries via SQLAlchemy ORM | Ready |

---

## Tech Stack

### Frontend

| Technology | Purpose | Version |
|------------|---------|---------|
| **React** | UI component library | 18.x |
| **Tailwind CSS** | Utility-first CSS framework | 3.x |
| **React Query** | Server state management | 3.x |
| **React Router** | Client-side routing | 6.x |
| **Lucide React** | Icon library | Latest |
| **Axios** | HTTP client | Latest |
| **date-fns** | Date formatting | Latest |
| **react-hot-toast** | Toast notifications | Latest |

### Backend

| Technology | Purpose | Version |
|------------|---------|---------|
| **Python** | Programming language | 3.11+ |
| **FastAPI** | Web framework | 0.104.1 |
| **SQLAlchemy** | ORM and database toolkit | 2.0.23 |
| **Pydantic** | Data validation | 2.5.0 |
| **python-jose** | JWT token handling | 3.3.0 |
| **passlib** | Password hashing | 1.7.4 |
| **ReportLab** | PDF generation | 4.0.7 |
| **BeautifulSoup4** | HTML parsing | 4.12.2 |
| **Requests** | HTTP client | 2.31.0 |

### Database & Infrastructure

| Technology | Purpose | Version |
|------------|---------|---------|
| **PostgreSQL** | Primary database | 15+ |
| **Redis** | Caching and sessions | 7.x (optional) |
| **Docker** | Containerization | 20+ |
| **Nginx** | Reverse proxy | Latest |

---

## Architecture

### System Overview

```
+-----------------------------------------------------------------------------+
|                              LOAD BALANCER                                   |
|                               (Nginx)                                        |
+----------------------------------+------------------------------------------+
                                   |
                   +---------------+---------------+
                   |                               |
                   v                               v
       +-------------------+           +-------------------+
       |   REACT FRONTEND  |           |   REACT FRONTEND  |
       |                   |           |   (Scaled)        |
       |  - Dashboard      |           |                   |
       |  - Scan Config    |           |                   |
       |  - Results View   |           |                   |
       |  - Admin Panel    |           |                   |
       +---------+---------+           +---------+---------+
                 |                               |
                 +---------------+---------------+
                                 |
                                 v
                   +-----------------------------+
                   |         FASTAPI BACKEND     |
                   |                             |
                   |  - REST API Endpoints       |
                   |  - JWT Authentication       |
                   |  - Background Processing    |
                   |  - Report Generation        |
                   +-------------+---------------+
                                 |
                 +---------------+---------------+
                 |               |               |
                 v               v               v
       +-----------------+ +-----------------+ +-----------------+
       |   POSTGRESQL    | |  SCANNER ENGINE | |     REDIS       |
       |                 | |                 | |   (Optional)    |
       |  - Users        | |  - SQL Injection| |  - Sessions     |
       |  - Scans        | |  - XSS          | |  - Cache        |
       |  - Vulns        | |  - CSRF         | |                 |
       |  - Audit Logs   | |  - Headers      | |                 |
       +-----------------+ |  - SSL/TLS      | +-----------------+
                           +-----------------+
```

### Data Flow

```
+------------------------------------------------------------------------------+
|                              SCAN WORKFLOW                                    |
+------------------------------------------------------------------------------+
|                                                                              |
|  1. User Input           2. Validation          3. Queue Scan               |
|  +---------+            +-------------+        +-------------+              |
|  |  User   | ---------> |   FastAPI   | -----> |  Background |              |
|  | Browser |   URL +    |  Endpoint   |        |    Task     |              |
|  +---------+  Options   +-------------+        +------+------+              |
|                                                       |                      |
|  6. View Results         5. Store Results     4. Execute Scans              |
|  +---------+            +-------------+        +------v------+              |
|  |  User   | <--------- |  PostgreSQL | <----- |   Scanner   |              |
|  | Browser |            |   Database  |        |   Engine    |              |
|  +---------+            +-------------+        +-------------+              |
|                                                                              |
+------------------------------------------------------------------------------+
```

---

## Quick Start

### Prerequisites

| Requirement | Minimum Version | Check Command |
|-------------|-----------------|---------------|
| Docker | 20.0.0 | `docker --version` |
| Docker Compose | 2.0.0 | `docker compose version` |
| Node.js (dev) | 18.0.0 | `node --version` |
| Python (dev) | 3.11.0 | `python --version` |

### Installation

#### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/vulnerability-scanner.git
cd vulnerability-scanner
```

#### Step 2: Set Up Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit with your configuration
nano .env
```

#### Step 3: Start with Docker (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

#### Step 4: Access the Application

| Service | URL |
|---------|-----|
| Web Interface | http://localhost |
| API Documentation | http://localhost/api/docs |
| Health Check | http://localhost/api/health |

#### Step 5: Default Credentials

| Account | Email | Password |
|---------|-------|----------|
| Admin | admin@localhost | admin123 |
| Test User | test@localhost | test123 |

> **Important**: Change these passwords immediately in production!

---

## Project Structure

```
vulnerability-scanner/
|
+-- backend/                          # FastAPI Backend Application
|   +-- main.py                       # Application entry point & routes
|   +-- database.py                   # Database connection configuration
|   +-- models.py                     # SQLAlchemy ORM models
|   +-- schemas.py                    # Pydantic validation schemas
|   +-- requirements.txt              # Python dependencies
|   |
|   +-- services/                     # Business Logic Services
|       +-- auth.py                   # JWT authentication logic
|       +-- background.py             # Background task processing
|       +-- report.py                 # PDF report generation
|
+-- scanner/                          # Vulnerability Scanner Engine
|   +-- engine.py                     # Core scanning logic
|
+-- frontend/                         # React Frontend Application
|   +-- public/                       # Static assets
|   +-- src/
|       +-- App.js                    # Main application component
|       +-- components/               # Reusable Components
|       +-- contexts/                 # React Contexts
|       +-- pages/                    # Page Components
|       +-- services/                 # API Services
|
+-- database/                         # Database Scripts
|   +-- init.sql                      # Initialization SQL
|
+-- docker/                           # Docker Configurations
|   +-- backend/Dockerfile
|   +-- frontend/Dockerfile
|   +-- nginx/
|
+-- tests/                            # Test Suites
|
+-- docker-compose.yml                # Production Docker setup
+-- docker-compose.dev.yml            # Development Docker setup
+-- .env.example                      # Environment template
+-- README.md                         # This file
```

---

## Environment Variables

### Required Variables

```bash
# DATABASE CONFIGURATION
POSTGRES_DB=vulnerability_scanner
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password_here
DATABASE_URL=postgresql://postgres:your_password@database:5432/vulnerability_scanner

# SECURITY CONFIGURATION
SECRET_KEY=your-super-secret-key-minimum-32-characters-long
ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_ALGORITHM=HS256

# APPLICATION CONFIGURATION
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO
```

### Optional Variables

```bash
# CORS CONFIGURATION
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com

# REDIS CONFIGURATION
REDIS_URL=redis://redis:6379/0

# EMAIL CONFIGURATION
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# RATE LIMITING
RATE_LIMIT_PER_MINUTE=100
RATE_LIMIT_PER_HOUR=1000
```

---

## API Documentation

### Base URL

```
Development: http://localhost:8000
Production:  https://your-domain.com/api
```

### Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/auth/register` | Register a new user | No |
| `POST` | `/auth/login` | Login and get JWT token | No |
| `GET` | `/auth/profile` | Get current user profile | Yes |
| `PUT` | `/auth/profile` | Update user profile | Yes |

#### Example: Register User

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "securityuser",
    "password": "SecurePassword123"
  }'
```

#### Example: Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123"
  }'
```

### Scan Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/scans` | List all user scans | Yes |
| `POST` | `/scans` | Create new scan | Yes |
| `GET` | `/scans/{id}` | Get scan details | Yes |
| `GET` | `/scans/{id}/vulnerabilities` | Get scan vulnerabilities | Yes |
| `POST` | `/scans/{id}/stop` | Stop running scan | Yes |
| `GET` | `/scans/{id}/report/pdf` | Download PDF report | Yes |

#### Example: Create Scan

```bash
curl -X POST http://localhost:8000/scans \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "target_url": "https://example.com",
    "scan_types": "{\"sql_injection\": true, \"xss\": true, \"csrf\": true}"
  }'
```

### Admin Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/users` | List all users | Admin |
| `GET` | `/stats` | Get system statistics | Admin |

### Health Endpoint

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |

---

## Database Schema

### User Model

```
User {
    id: Integer (PK)
    email: String (unique)
    username: String (unique)
    hashed_password: String
    is_admin: Boolean (default: False)
    is_active: Boolean (default: True)
    created_at: DateTime
    last_login: DateTime (nullable)
}
```

### Scan Model

```
Scan {
    id: Integer (PK)
    target_url: String
    user_id: Integer (FK -> User)
    status: Enum [PENDING, RUNNING, COMPLETED, FAILED, CANCELLED]
    scan_types: Text (JSON)
    progress: Integer (0-100)
    total_vulnerabilities: Integer
    critical_vulnerabilities: Integer
    high_vulnerabilities: Integer
    medium_vulnerabilities: Integer
    low_vulnerabilities: Integer
    created_at: DateTime
    started_at: DateTime (nullable)
    completed_at: DateTime (nullable)
    scan_duration: Integer (seconds)
    error_message: Text (nullable)
}
```

### Vulnerability Model

```
Vulnerability {
    id: Integer (PK)
    scan_id: Integer (FK -> Scan)
    vulnerability_type: String
    severity: Enum [INFO, LOW, MEDIUM, HIGH, CRITICAL]
    title: String
    description: Text
    proof_of_concept: Text (nullable)
    remediation: Text (nullable)
    url_affected: String (nullable)
    parameter_affected: String (nullable)
    payload_used: Text (nullable)
    confidence_score: Integer (0-100)
    created_at: DateTime
}
```

---

## Usage Guide

### Creating a New Scan

1. **Login** to the application
2. **Navigate** to "New Scan" from the dashboard
3. **Enter** the target URL (must include `http://` or `https://`)
4. **Select** scan types:
   - SQL Injection (recommended)
   - Cross-Site Scripting (XSS)
   - Cross-Site Request Forgery (CSRF)
   - Directory Traversal
   - Security Headers Analysis
   - SSL/TLS Configuration
5. **Review** the legal notice and confirm authorization
6. **Start** the scan and monitor progress

### Understanding Scan Results

#### Vulnerability Severity Levels

| Level | Response Time | Description |
|-------|---------------|-------------|
| **Critical** | Immediate | Severe threat requiring instant action |
| **High** | 24-48 hours | Significant risk, fix immediately |
| **Medium** | 1-2 weeks | Moderate risk, plan remediation |
| **Low** | 1 month | Minor issues, fix as time permits |
| **Info** | No deadline | Informational findings |

---

## Security Considerations

### Legal Compliance

**Important Legal Notice**

- Only scan systems you **own** or have **explicit written permission** to test
- Respect rate limits and server resources
- Follow responsible disclosure practices
- Keep scan results confidential
- Unauthorized scanning may be **illegal** in your jurisdiction

### Production Hardening

1. **Change default credentials** immediately
2. **Use strong SECRET_KEY** (minimum 32 characters)
3. **Enable HTTPS** with valid SSL certificates
4. **Configure firewall** rules appropriately
5. **Enable rate limiting** to prevent abuse
6. **Regular security updates** for all dependencies

---

## Deployment

### Docker Deployment (Recommended)

```bash
# Production deployment
docker-compose up -d

# View logs
docker-compose logs -f

# Scale backend if needed
docker-compose up -d --scale backend=3
```

### Manual Deployment

#### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

#### Frontend Setup

```bash
cd frontend
npm install
npm run build
```

---

## Troubleshooting

### Common Issues

#### Database Connection Errors

```bash
docker-compose exec database psql -U postgres -c "SELECT 1"
docker-compose down -v && docker-compose up -d database
```

#### Frontend Build Issues

```bash
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

---

## Roadmap

### Version 1.0 (Current)

- [x] Core vulnerability scanning (SQL Injection, XSS, CSRF)
- [x] User authentication with JWT
- [x] PDF report generation
- [x] Real-time scan progress
- [x] Admin panel
- [x] Docker deployment

### Version 1.1 (Planned)

- [ ] Password reset functionality
- [ ] Email notifications
- [ ] Scheduled scans
- [ ] More vulnerability checks (SSRF, XXE)

### Version 2.0 (Future)

- [ ] Machine learning for false positive reduction
- [ ] CI/CD pipeline integration
- [ ] Compliance reporting (PCI-DSS, OWASP)

---

## Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Commit Convention

| Type | Description |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation |
| `style` | Formatting |
| `refactor` | Refactoring |
| `test` | Tests |
| `security` | Security fixes |

---

## License

Distributed under the **MIT License**. See `LICENSE` for details.

---

## Disclaimer

This tool is for **educational and legitimate security testing purposes only**. The developers are not responsible for any misuse. Always ensure proper authorization before scanning any system.

---

## Acknowledgments

- **OWASP Foundation** for security guidelines
- **FastAPI** team for the excellent framework
- **React** team for the UI library
- **Security Community** for best practices

---

<div align="center">

**Built with security in mind**

</div>
