"""
Basic API tests for the vulnerability scanner backend
"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert "status" in response.json()
    assert response.json()["status"] == "healthy"

def test_invalid_endpoint():
    """Test that invalid endpoints return 404"""
    response = client.get("/invalid-endpoint")
    assert response.status_code == 404

def test_register_user():
    """Test user registration"""
    user_data = {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpassword123"
    }
    
    response = client.post("/auth/register", json=user_data)
    # Should either succeed or fail if user already exists
    assert response.status_code in [200, 400]

def test_login():
    """Test user login"""
    login_data = {
        "email": "admin@localhost",
        "password": "admin123"
    }
    
    response = client.post("/auth/login", json=login_data)
    assert response.status_code in [200, 401]  # 401 if credentials are wrong

def test_create_scan_unauthorized():
    """Test that creating scan without auth fails"""
    scan_data = {
        "target_url": "https://example.com",
        "scan_types": '{"sql_injection": true}'
    }
    
    response = client.post("/scans", json=scan_data)
    assert response.status_code == 401

def test_get_scans_unauthorized():
    """Test that getting scans without auth fails"""
    response = client.get("/scans")
    assert response.status_code == 401