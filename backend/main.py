"""
FastAPI Backend for Web Application Vulnerability Scanner
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List, Optional
import os
import asyncio
import logging
from jose import JWTError, jwt
from passlib.context import CryptContext

from database import SessionLocal, engine
import models
from models import User, Scan, Vulnerability, ScanStatus
from schemas import (
    UserCreate, UserResponse, UserLogin,
    ScanCreate, ScanResponse, ScanUpdate,
    VulnerabilityResponse
)
from scanner.engine import VulnerabilityScanner
from services.auth import get_current_user, create_access_token
from services.report import generate_pdf_report
from services.background import process_scan_background

# Create tables
models.Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Vulnerability Scanner API",
    description="Web Application Vulnerability Scanner Backend",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Initialize scanner
scanner = VulnerabilityScanner()

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Authentication Endpoints
@app.post("/auth/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    existing_user = db.query(models.User).filter(
        models.User.email == user_data.email
    ).first()
    
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = pwd_context.hash(user_data.password)
    db_user = models.User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_password,
        is_admin=False
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

@app.post("/auth/login")
def login(user_credentials: UserLogin, db: Session = Depends(get_db)):
    """Authenticate user and return JWT token"""
    user = db.query(models.User).filter(
        models.User.email == user_credentials.email
    ).first()

    if not user or not pwd_context.verify(user_credentials.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Update last login time
    user.last_login = datetime.utcnow()
    db.commit()

    access_token = create_access_token(data={"sub": user.email})

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "is_admin": user.is_admin
        }
    }


@app.get("/auth/profile", response_model=UserResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's profile"""
    return current_user


@app.put("/auth/profile", response_model=UserResponse)
def update_profile(
    username: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user's profile"""
    if username:
        # Check if username is already taken
        existing_user = db.query(models.User).filter(
            models.User.username == username,
            models.User.id != current_user.id
        ).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already taken")
        current_user.username = username

    db.commit()
    db.refresh(current_user)
    return current_user


# Scan Management Endpoints
@app.post("/scans", response_model=ScanResponse)
async def create_scan(
    scan_data: ScanCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new vulnerability scan"""
    # Validate URL format
    target_url = scan_data.target_url.strip()
    if not target_url.startswith(('http://', 'https://')):
        raise HTTPException(
            status_code=400,
            detail="Target URL must start with http:// or https://"
        )

    # Create scan record with proper Enum
    db_scan = models.Scan(
        target_url=target_url,
        user_id=current_user.id,
        status=ScanStatus.PENDING,
        scan_types=scan_data.scan_types,
        created_at=datetime.utcnow()
    )
    db.add(db_scan)
    db.commit()
    db.refresh(db_scan)

    # Start background scan (pass None for db to create a new session in background)
    background_tasks.add_task(
        process_scan_background,
        scan_id=db_scan.id,
        target_url=target_url,
        scan_types=scan_data.scan_types,
        db=None
    )

    return db_scan

@app.get("/scans", response_model=List[ScanResponse])
def get_scans(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get user's scan history"""
    if current_user.is_admin:
        scans = db.query(models.Scan).offset(skip).limit(limit).all()
    else:
        scans = db.query(models.Scan).filter(
            models.Scan.user_id == current_user.id
        ).offset(skip).limit(limit).all()
    
    return scans

@app.get("/scans/{scan_id}", response_model=ScanResponse)
def get_scan(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific scan details"""
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    if scan.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return scan

@app.get("/scans/{scan_id}/vulnerabilities", response_model=List[VulnerabilityResponse])
def get_scan_vulnerabilities(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get vulnerabilities found in a specific scan"""
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    if scan.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")
    
    vulnerabilities = db.query(models.Vulnerability).filter(
        models.Vulnerability.scan_id == scan_id
    ).all()
    
    return vulnerabilities

@app.post("/scans/{scan_id}/stop")
def stop_scan(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Stop a running scan"""
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()

    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    if scan.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    # Compare with Enum values
    if scan.status not in [ScanStatus.PENDING, ScanStatus.RUNNING]:
        raise HTTPException(status_code=400, detail="Scan is not running")

    scan.status = ScanStatus.CANCELLED
    scan.completed_at = datetime.utcnow()
    db.commit()

    return {"message": "Scan stopped successfully"}

# Report Endpoints
@app.get("/scans/{scan_id}/report/pdf")
def download_scan_report(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Download PDF report for a scan"""
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    if scan.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if scan.status != ScanStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Scan not completed")
    
    # Generate PDF report
    report_path = generate_pdf_report(scan_id, db)
    
    if not os.path.exists(report_path):
        raise HTTPException(status_code=404, detail="Report not found")
    
    return FileResponse(
        report_path,
        media_type="application/pdf",
        filename=f"scan_report_{scan_id}.pdf"
    )

# User Management Endpoints (Admin only)
@app.get("/users", response_model=List[UserResponse])
def get_users(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get all users (admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    users = db.query(models.User).offset(skip).limit(limit).all()
    return users

@app.get("/stats")
def get_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get system statistics"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    total_users = db.query(models.User).count()
    total_scans = db.query(models.Scan).count()
    total_vulnerabilities = db.query(models.Vulnerability).count()
    
    # Recent scans
    recent_scans = db.query(models.Scan).order_by(
        models.Scan.created_at.desc()
    ).limit(10).all()
    
    # Vulnerability types distribution
    vuln_types = db.query(
        models.Vulnerability.vulnerability_type,
        func.count(models.Vulnerability.id)
    ).group_by(models.Vulnerability.vulnerability_type).all()
    
    return {
        "total_users": total_users,
        "total_scans": total_scans,
        "total_vulnerabilities": total_vulnerabilities,
        "recent_scans": recent_scans,
        "vulnerability_distribution": dict(vuln_types)
    }

# Health Check
@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)