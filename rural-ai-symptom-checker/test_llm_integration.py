#!/usr/bin/env python3
"""
Test script for LLM integration in the Rural AI Symptom Checker
"""

import requests
import json

def test_llm_integration():
    """Test the LLM integration with various symptom inputs"""
    
    base_url = "http://127.0.0.1:8000"
    
    # Test symptoms
    test_cases = [
        "I have severe headache and chest pain",
        "My child has high fever and is vomiting",
        "I feel dizzy and have difficulty breathing",
        "I have mild stomach pain and nausea"
    ]
    
    print("Testing LLM Integration for Rural AI Symptom Checker")
    print("=" * 60)
    
    for i, symptoms in enumerate(test_cases, 1):
        print(f"\nTest Case {i}: {symptoms}")
        print("-" * 40)
        
        try:
            # Test the symptom analysis endpoint directly
            response = requests.post(
                f"{base_url}/chat/symptom-check",
                json={"symptoms": symptoms},
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Success!")
                print(f"Risk Level: {result.get('risk_level', 'N/A')}")
                print(f"Conditions: {', '.join(result.get('conditions', []))}")
                print(f"Triage Advice: {result.get('triage_advice', 'N/A')}")
                print(f"Next Steps: {result.get('next_steps', 'N/A')}")
            else:
                print(f"❌ Failed with status code: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("LLM Integration Test Complete!")

def test_with_auth():
    """Test LLM with proper authentication"""
    
    base_url = "http://127.0.0.1:8000"
    
    # First, register/login to get a token
    print("\nTesting with Authentication...")
    
    try:
        # Try to login with a test user
        login_data = {
            "email": "test@example.com",
            "password": "test123"
        }
        
        login_response = requests.post(
            f"{base_url}/auth/login",
            json=login_data
        )
        
        if login_response.status_code == 200:
            token_data = login_response.json()
            token = token_data.get("access_token")
            print(f"✅ Login successful, token: {token[:20]}...")
            
            # Test symptom analysis with token
            symptom_data = {"symptoms": "I have severe chest pain and difficulty breathing"}
            
            auth_response = requests.post(
                f"{base_url}/chat/symptom-check",
                json=symptom_data,
                headers={"Authorization": f"Bearer {token}"}
            )
            
            if auth_response.status_code == 200:
                result = auth_response.json()
                print(f"✅ Authenticated LLM test successful!")
                print(f"Risk Level: {result.get('risk_level', 'N/A')}")
                print(f"Conditions: {', '.join(result.get('conditions', []))}")
            else:
                print(f"❌ Authenticated test failed: {auth_response.status_code}")
                print(f"Response: {auth_response.text}")
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            print("Please register a test user first")
            
    except Exception as e:
        print(f"❌ Authentication test error: {e}")

if __name__ == "__main__":
    test_llm_integration()
    test_with_auth()