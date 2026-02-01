# Predefined Health AI Model for Rural Healthcare
# This provides medical suggestions without requiring external API calls

import random
from typing import List, Dict
from datetime import datetime

class RuralHealthAI:
    """
    A predefined AI model for rural healthcare symptom analysis.
    Uses evidence-based medical knowledge for common rural health conditions.
    """
    
    def __init__(self):
        self.medical_knowledge = {
            "emergency": {
                "keywords": ["chest pain", "heart attack", "stroke", "unconscious", "severe bleeding", "difficulty breathing", "can't breathe", "choking"],
                "conditions": ["Possible cardiac emergency", "Respiratory distress", "Severe trauma", "Neurological emergency"],
                "advice": "IMMEDIATE referral to emergency department or call emergency services",
                "next_steps": "Keep patient stable, monitor vital signs, prepare for transport"
            },
            "high_risk": {
                "keywords": ["high fever", "severe pain", "persistent vomiting", "dehydration", "infection", "sepsis", "pneumonia"],
                "conditions": ["Severe infection", "Dehydration", "Acute illness requiring immediate care"],
                "advice": "Urgent medical evaluation needed within 2-4 hours",
                "next_steps": "Monitor closely, consider antipyretics, ensure hydration"
            },
            "medium_risk": {
                "keywords": ["mild fever", "cough", "headache", "body aches", "fatigue", "nausea", "diarrhea"],
                "conditions": ["Viral infection", "Common cold", "Gastroenteritis", "Tension headache"],
                "advice": "Medical evaluation within 24-48 hours if symptoms persist",
                "next_steps": "Rest, adequate fluids, over-the-counter symptomatic treatment"
            },
            "low_risk": {
                "keywords": ["mild discomfort", "occasional", "minor", "slight", "mild"],
                "conditions": ["Minor ailment", "Self-limiting condition", "Benign symptoms"],
                "advice": "Monitor symptoms and consider clinic visit if they worsen",
                "next_steps": "Rest and observe. Return if symptoms persist or worsen"
            }
        }
        
        self.rural_specific_conditions = {
            "agricultural": {
                "keywords": ["pesticide", "chemical exposure", "farm", "field work", "insect bite", "snake bite"],
                "conditions": ["Chemical exposure", "Insect/animal bite", "Occupational hazard"],
                "advice": "Assess exposure severity, wash affected area, seek medical care if symptoms develop",
                "next_steps": "Document exposure, monitor for delayed symptoms"
            },
            "water_related": {
                "keywords": ["contaminated water", "dirty water", "stomach pain", "watery diarrhea", "cholera"],
                "conditions": ["Waterborne illness", "Gastrointestinal infection"],
                "advice": "Ensure clean water source, oral rehydration, medical evaluation if severe",
                "next_steps": "Boil water, use oral rehydration salts, monitor hydration status"
            },
            "maternal_child": {
                "keywords": ["pregnant", "pregnancy", "baby", "infant", "child", "fever in child"],
                "conditions": ["Pregnancy-related concerns", "Pediatric illness"],
                "advice": "Specialized evaluation needed - consider maternal/child health services",
                "next_steps": "Monitor temperature, ensure adequate nutrition, seek specialized care"
            }
        }
    
    def analyze_symptoms(self, symptoms: str) -> Dict:
        """
        Analyze symptoms and return structured medical assessment
        """
        symptoms_lower = symptoms.lower()
        
        # Check for emergency conditions first
        risk_level = "Low"
        conditions = []
        triage_advice = "Monitor symptoms and consider clinic visit if they worsen."
        next_steps = "Rest and observe. Return if symptoms persist or worsen."
        
        # Check emergency keywords
        for category, data in self.medical_knowledge.items():
            if any(keyword in symptoms_lower for keyword in data["keywords"]):
                risk_level = category.replace("_", " ").title()
                conditions = data["conditions"]
                triage_advice = data["advice"]
                next_steps = data["next_steps"]
                break
        
        # Check rural-specific conditions
        for category, data in self.rural_specific_conditions.items():
            if any(keyword in symptoms_lower for keyword in data["keywords"]):
                if not conditions:  # Only add if no emergency found
                    conditions.extend(data["conditions"])
                    triage_advice = data["advice"]
                    next_steps = data["next_steps"]
        
        # If no specific conditions found, add general assessment
        if not conditions:
            conditions = ["General symptoms requiring assessment"]
            
        # Add timestamp and confidence
        return {
            "risk_level": risk_level,
            "conditions": conditions[:3],  # Limit to top 3 conditions
            "triage_advice": triage_advice,
            "next_steps": next_steps,
            "confidence": self._calculate_confidence(symptoms_lower),
            "timestamp": datetime.now().isoformat()
        }
    
    def _calculate_confidence(self, symptoms: str) -> float:
        """
        Calculate confidence level based on keyword matches
        """
        all_keywords = []
        for data in {**self.medical_knowledge, **self.rural_specific_conditions}.values():
            all_keywords.extend(data["keywords"])
        
        matches = sum(1 for keyword in all_keywords if keyword in symptoms)
        confidence = min(matches * 0.2 + 0.3, 0.9)  # Base 30% + 20% per match, max 90%
        return round(confidence, 2)

# Global instance
rural_health_ai = RuralHealthAI()

def get_health_suggestions(symptoms: str) -> Dict:
    """
    Main function to get health suggestions without external API
    """
    return rural_health_ai.analyze_symptoms(symptoms)