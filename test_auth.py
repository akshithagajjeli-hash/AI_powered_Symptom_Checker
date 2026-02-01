#!/usr/bin/env python3
"""
Test script for authentication endpoints
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_login_valid():
    """Test login with valid credentials"""
    print("Testing login with valid credentials...")
    
    # Test data - adjust based on what exists in your database
    login_data = {
        "email": "test@example.com",
        "password": "password123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Login successful! Token: {data.get('access_token', 'No token found')}")
            return True
        else:
            print(f"✗ Login failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Login test failed with error: {e}")
        return False

def test_login_invalid():
    """Test login with invalid credentials"""
    print("\nTesting login with invalid credentials...")
    
    login_data = {
        "email": "wrong@example.com",
        "password": "wrongpassword"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 401:
            print("✓ Invalid login correctly rejected")
            return True
        else:
            print(f"✗ Expected 401, got {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Invalid login test failed with error: {e}")
        return False

def test_register():
    """Test registration"""
    print("\nTesting registration...")
    
    # Generate unique email for testing
    import time
    timestamp = int(time.time())
    register_data = {
        "email": f"testuser{timestamp}@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✓ Registration successful!")
            return True
        else:
            print(f"✗ Registration failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Registration test failed with error: {e}")
        return False

if __name__ == "__main__":
    print("Starting authentication tests...")
    print(f"Testing against: {BASE_URL}")
    print("=" * 50)
    
    # Test invalid login first (should work regardless of database state)
    test_login_invalid()
    
    # Test registration (creates a new user)
    test_register()
    
    # Test valid login (requires existing user)
    test_login_valid()
    
    print("\n" + "=" * 50)
    print("Authentication tests completed!")