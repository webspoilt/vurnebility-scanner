"""
Pydantic schemas for API validation and serialization
"""

from pydantic import BaseModel, EmailStr, field_validator, model_validator
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    is_admin: Optional[bool] = False
    is_active: Optional[bool] = True

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Scan Schemas
class ScanBase(BaseModel):
    target_url: str
    scan_types: Optional[str] = None  # JSON string

class ScanCreate(ScanBase):
    scan_types: Optional[str] = None

class ScanResponse(ScanBase):
    id: int
    user_id: int
    status: str
    progress: int
    total_vulnerabilities: int
    critical_vulnerabilities: Optional[int] = 0
    high_vulnerabilities: int
    medium_vulnerabilities: int
    low_vulnerabilities: int
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    scan_duration: Optional[int] = None
    error_message: Optional[str] = None

    @field_validator('status', mode='before')
    @classmethod
    def convert_enum_to_str(cls, v: Any) -> str:
        """Convert Enum to string value"""
        if hasattr(v, 'value'):
            return v.value
        return str(v)

    class Config:
        from_attributes = True

class ScanUpdate(BaseModel):
    status: Optional[str] = None
    progress: Optional[int] = None
    error_message: Optional[str] = None

# Vulnerability Schemas
class VulnerabilityBase(BaseModel):
    vulnerability_type: str
    severity: str
    title: str
    description: str
    url_affected: Optional[str] = None
    parameter_affected: Optional[str] = None
    payload_used: Optional[str] = None
    confidence_score: Optional[int] = 0
    false_positive: Optional[bool] = False

class VulnerabilityCreate(VulnerabilityBase):
    scan_id: int
    proof_of_concept: Optional[str] = None
    impact: Optional[str] = None
    remediation: Optional[str] = None
    cve_references: Optional[str] = None
    owasp_category: Optional[str] = None

class VulnerabilityResponse(VulnerabilityBase):
    id: int
    scan_id: int
    proof_of_concept: Optional[str] = None
    impact: Optional[str] = None
    remediation: Optional[str] = None
    cve_references: Optional[str] = None
    owasp_category: Optional[str] = None
    created_at: datetime

    @field_validator('severity', mode='before')
    @classmethod
    def convert_severity_enum(cls, v: Any) -> str:
        """Convert Enum to string value"""
        if hasattr(v, 'value'):
            return v.value
        return str(v)

    class Config:
        from_attributes = True

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# Report Schemas
class ReportRequest(BaseModel):
    scan_id: int
    format: Optional[str] = "pdf"

class ReportResponse(BaseModel):
    report_id: str
    download_url: str
    format: str
    generated_at: datetime

# Statistics Schemas
class StatisticsResponse(BaseModel):
    total_users: int
    total_scans: int
    total_vulnerabilities: int
    vulnerability_distribution: dict

# Scan Log Schemas
class ScanLogBase(BaseModel):
    level: str
    message: str

class ScanLogResponse(ScanLogBase):
    id: int
    scan_id: int
    timestamp: datetime

    class Config:
        from_attributes = True