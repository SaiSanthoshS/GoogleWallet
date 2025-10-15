"""
Agent 2: Orchestrator - Routes receipt to appropriate processing agent
"""
import google.generativeai as genai
from typing import Dict, Any

class Orchestrator:
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
        self.agent_mapping = {
            "travel": ["hotel", "flight", "taxi", "uber", "gas", "car rental", "train", "bus"],
            "recipe": ["grocery", "supermarket", "food", "restaurant", "cafe", "bakery"],
            "spending": ["retail", "shopping", "clothing", "electronics", "pharmacy", "general"]
        }
    
    def classify_receipt(self, receipt_data: Dict[str, Any]) -> str:
        # Classify receipt type and return appropriate agent
        try:
            raw_text = receipt_data.get("raw_text", "")
            
            prompt = f"""
            Analyze this receipt text and classify it into one of these categories:
            - travel: Hotels, flights, gas stations, car rentals, transportation
            - recipe: Groceries, restaurants, food-related purchases
            - spending: General retail, shopping, other purchases
            
            Receipt text: {raw_text}
            
            Return only the category name: travel, recipe, or spending
            """
            
            response = self.model.generate_content(prompt)
            classification = response.text.strip().lower()
            
            # Validate classification
            if classification in ["travel", "recipe", "spending"]:
                return classification
            else:
                return "spending"  # default fallback
                
        except Exception as e:
            print(f"Classification error: {e}")
            return "spending"  # default fallback
    
    def route_request(self, receipt_data: Dict[str, Any]) -> Dict[str, Any]:
        # Route receipt to appropriate processing agent
        agent_type = self.classify_receipt(receipt_data)
        
        return {
            "agent_type": agent_type,
            "receipt_data": receipt_data,
            "routing_success": True
        }