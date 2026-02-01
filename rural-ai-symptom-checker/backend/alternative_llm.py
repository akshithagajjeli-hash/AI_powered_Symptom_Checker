# Alternative LLM Integration for Rural Healthcare
# This provides multiple LLM options when Groq API is not available

import json
import requests
import os
from typing import Dict, Optional
from datetime import datetime

class AlternativeLLM:
    """
    Alternative LLM integrations for when Groq API is not available
    """
    
    def __init__(self):
        # Try to get API keys from environment
        self.huggingface_token = os.getenv("HUGGINGFACE_API_KEY")
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        
        # Hugging Face model endpoints
        self.huggingface_models = [
            "microsoft/DialoGPT-medium",
            "facebook/blenderbot-400M-distill",
            "google/flan-t5-base"
        ]
        
        # Local model simulation for development
        self.local_models = {
            "medical_assistant": self._simulate_medical_llm
        }
    
    def try_huggingface(self, symptoms: str) -> Optional[Dict]:
        """
        Try Hugging Face Inference API
        """
        if not self.huggingface_token:
            return None
        
        for model in self.huggingface_models:
            try:
                api_url = f"https://api-inference.huggingface.co/models/{model}"
                headers = {"Authorization": f"Bearer {self.huggingface_token}"}
                
                prompt = f"As a medical AI assistant, analyze these symptoms for rural healthcare: {symptoms}. Provide risk level, possible conditions, triage advice, and next steps in JSON format."
                
                response = requests.post(
                    api_url,
                    headers=headers,
                    json={"inputs": prompt, "parameters": {"max_length": 500, "temperature": 0.3}}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result and len(result) > 0:
                        generated_text = result[0].get("generated_text", "")
                        # Try to extract JSON from generated text
                        return self._extract_json_from_text(generated_text)
                
            except Exception as e:
                print(f"Hugging Face {model} error: {e}")
                continue
        
        return None
    
    def try_openai_gpt3(self, symptoms: str) -> Optional[Dict]:
        """
        Try OpenAI GPT-3.5 (more affordable than GPT-4)
        """
        if not self.openai_key:
            return None
        
        try:
            headers = {
                "Authorization": f"Bearer {self.openai_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": "You are a medical AI assistant for rural healthcare workers. Analyze symptoms and respond with JSON containing: risk_level (Emergency/High/Medium/Low), conditions (array), triage_advice, next_steps."},
                    {"role": "user", "content": f"Analyze these symptoms: {symptoms}"}
                ],
                "temperature": 0.3,
                "max_tokens": 500
            }
            
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                return self._extract_json_from_text(content)
            
        except Exception as e:
            print(f"OpenAI GPT-3.5 error: {e}")
        
        return None
    
    def try_anthropic_claude(self, symptoms: str) -> Optional[Dict]:
        """
        Try Anthropic Claude (if available)
        """
        if not self.anthropic_key:
            return None
        
        try:
            headers = {
                "x-api-key": self.anthropic_key,
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "claude-instant-1",
                "prompt": f"Human: You are a medical AI assistant for rural healthcare. Analyze these symptoms: {symptoms}. Provide JSON response with: risk_level, conditions (array), triage_advice, next_steps.\n\nAssistant:",
                "max_tokens_to_sample": 500,
                "temperature": 0.3
            }
            
            response = requests.post(
                "https://api.anthropic.com/v1/complete",
                headers=headers,
                json=data
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result.get("completion", "")
                return self._extract_json_from_text(content)
            
        except Exception as e:
            print(f"Anthropic Claude error: {e}")
        
        return None
    
    def _simulate_medical_llm(self, symptoms: str) -> Dict:
        """
        Simulate a medical LLM for development/testing
        This provides dynamic responses based on symptom analysis
        """
        symptoms_lower = symptoms.lower()
        
        # Dynamic medical knowledge base
        medical_patterns = {
            "respiratory": {
                "keywords": ["cough", "breathing", "chest", "lungs", "shortness of breath"],
                "conditions": ["Respiratory infection", "Bronchitis", "Pneumonia", "Asthma exacerbation"],
                "base_risk": "Medium"
            },
            "cardiac": {
                "keywords": ["chest pain", "heart", "palpitations", "chest pressure"],
                "conditions": ["Cardiac evaluation needed", "Possible angina", "Arrhythmia"],
                "base_risk": "High"
            },
            "gastrointestinal": {
                "keywords": ["stomach", "nausea", "vomiting", "diarrhea", "abdominal pain"],
                "conditions": ["Gastroenteritis", "Food poisoning", "Peptic ulcer disease", "Gastritis"],
                "base_risk": "Medium"
            },
            "neurological": {
                "keywords": ["headache", "dizziness", "confusion", "weakness", "numbness"],
                "conditions": ["Migraine", "Tension headache", "Viral illness", "Neurological evaluation needed"],
                "base_risk": "High"
            },
            "infectious": {
                "keywords": ["fever", "chills", "infection", "sick", "illness"],
                "conditions": ["Viral infection", "Bacterial infection", "Systemic illness"],
                "base_risk": "Medium"
            }
        }
        
        # Analyze symptoms against patterns
        matched_categories = []
        for category, data in medical_patterns.items():
            if any(keyword in symptoms_lower for keyword in data["keywords"]):
                matched_categories.append(data)
        
        # Generate dynamic response
        if not matched_categories:
            return {
                "risk_level": "Low",
                "conditions": ["General symptoms requiring assessment"],
                "triage_advice": "Monitor symptoms and consider clinic visit if they worsen",
                "next_steps": "Rest, adequate fluids, return if symptoms persist or worsen"
            }
        
        # Determine risk level based on matches
        risk_levels = [cat["base_risk"] for cat in matched_categories]
        if "High" in risk_levels:
            final_risk = "High"
        elif "Medium" in risk_levels:
            final_risk = "Medium"
        else:
            final_risk = "Low"
        
        # Combine conditions from all matched categories
        all_conditions = []
        for cat in matched_categories:
            all_conditions.extend(cat["conditions"])
        
        # Generate contextual advice
        if final_risk == "High":
            advice = "Medical evaluation needed within 2-4 hours"
            next_steps = "Monitor closely, prepare for possible referral"
        elif final_risk == "Medium":
            advice = "Medical evaluation within 24-48 hours if symptoms persist"
            next_steps = "Rest, symptomatic treatment, monitor for changes"
        else:
            advice = "Monitor symptoms and consider clinic visit if they worsen"
            next_steps = "Rest, adequate fluids, return if symptoms persist or worsen"
        
        return {
            "risk_level": final_risk,
            "conditions": list(set(all_conditions))[:3],  # Unique conditions, max 3
            "triage_advice": advice,
            "next_steps": next_steps
        }
    
    def _extract_json_from_text(self, text: str) -> Optional[Dict]:
        """
        Try to extract JSON from text response
        """
        try:
            # Look for JSON-like structure in the text
            import re
            json_pattern = r'\{[^{}]*"risk_level"[^{}]*\}'
            match = re.search(json_pattern, text)
            if match:
                return json.loads(match.group())
            
            # Try to parse the entire text as JSON
            return json.loads(text)
        except:
            return None
    
    def generate_response(self, symptoms: str) -> Dict:
        """
        Main method to generate response using available LLM
        """
        # Try different LLM options in order of preference
        llm_attempts = [
            ("Hugging Face", self.try_huggingface),
            ("OpenAI GPT-3.5", self.try_openai_gpt3),
            ("Anthropic Claude", self.try_anthropic_claude),
            ("Local Simulation", lambda x: self._simulate_medical_llm(x))
        ]
        
        for llm_name, llm_function in llm_attempts:
            try:
                result = llm_function(symptoms)
                if result:
                    print(f"Successfully generated response using {llm_name}")
                    return result
            except Exception as e:
                print(f"{llm_name} failed: {e}")
                continue
        
        # Ultimate fallback - should never reach here
        return {
            "risk_level": "Low",
            "conditions": ["Unable to analyze - seek medical evaluation"],
            "triage_advice": "Manual medical assessment required",
            "next_steps": "Contact healthcare provider for evaluation"
        }

# Global instance
alternative_llm = AlternativeLLM()

def generate_llm_response(symptoms: str) -> Dict:
    """
    Generate dynamic LLM response for symptom analysis
    """
    return alternative_llm.generate_response(symptoms)