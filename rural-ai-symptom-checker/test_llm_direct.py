#!/usr/bin/env python3
"""
Simple test to verify LLM integration is working
"""

import sys
sys.path.append('backend')

from alternative_llm import generate_llm_response

def test_llm_models():
    """Test the LLM models directly"""
    
    test_symptoms = [
        "I have severe headache and chest pain",
        "My child has high fever and is vomiting",
        "I feel dizzy and have difficulty breathing"
    ]
    
    print("Testing LLM Models Directly")
    print("=" * 50)
    
    for symptoms in test_symptoms:
        print(f"\nTesting: {symptoms}")
        print("-" * 30)
        
        try:
            result = generate_llm_response(symptoms)
            print(f"✅ Success!")
            print(f"Risk Level: {result.get('risk_level', 'N/A')}")
            print(f"Conditions: {', '.join(result.get('conditions', []))}")
            print(f"Triage Advice: {result.get('triage_advice', 'N/A')}")
            print(f"Next Steps: {result.get('next_steps', 'N/A')}")
            print(f"LLM Used: {result.get('llm_used', 'Unknown')}")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("Direct LLM Test Complete!")

if __name__ == "__main__":
    test_llm_models()