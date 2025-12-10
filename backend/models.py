"""
Database models for Vulnerability Scanner
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class ScanStatus(enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class SeverityLevel(enum.Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_admin = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    scans = relationship("Scan", back_populates="user")
    
    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', username='{self.username}')>"

class Scan(Base):
    __tablename__ = "scans"
    
    id = Column(Integer, primary_key=True, index=True)
    target_url = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(Enum(ScanStatus), default=ScanStatus.PENDING)
    scan_types = Column(Text, nullable=True)  # JSON string of enabled scan types
    progress = Column(Integer, default=0)  # 0-100
    total_vulnerabilities = Column(Integer, default=0)
    critical_vulnerabilities = Column(Integer, default=0)
    high_vulnerabilities = Column(Integer, default=0)
    medium_vulnerabilities = Column(Integer, default=0)
    low_vulnerabilities = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    scan_duration = Column(Integer, nullable=True)  # in seconds
    error_message = Column(Text, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="scans")
    vulnerabilities = relationship("Vulnerability", back_populates="scan")
    scan_logs = relationship("ScanLog", back_populates="scan")
    
    def __repr__(self):
        return f"<Scan(id={self.id}, target_url='{self.target_url}', status='{self.status}')>"

class Vulnerability(Base):
    __tablename__ = "vulnerabilities"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"), nullable=False)
    vulnerability_type = Column(String, nullable=False)  # sql_injection, xss, csrf, etc.
    severity = Column(Enum(SeverityLevel), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    proof_of_concept = Column(Text, nullable=True)
    impact = Column(Text, nullable=True)
    remediation = Column(Text, nullable=True)
    cve_references = Column(Text, nullable=True)  # JSON array of CVE IDs
    owasp_category = Column(String, nullable=True)
    url_affected = Column(String, nullable=True)
    parameter_affected = Column(String, nullable=True)
    payload_used = Column(Text, nullable=True)
    confidence_score = Column(Integer, default=0)  # 0-100
    false_positive = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    scan = relationship("Scan", back_populates="vulnerabilities")
    
    def __repr__(self):
        return f"<Vulnerability(id={self.id}, type='{self.vulnerability_type}', severity='{self.severity}')>"

class ScanLog(Base):
    __tablename__ = "scan_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"), nullable=False)
    level = Column(String, nullable=False)  # INFO, WARNING, ERROR
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    scan = relationship("Scan", back_populates="scan_logs")
    
    def __repr__(self):
        return f"<ScanLog(id={self.id}, scan_id={self.scan_id}, level='{self.level}')>"

# Note: scan_logs relationship is already defined in Scan class above
# This duplicate line has been removed to prevent SQLAlchemy relationship conflicts