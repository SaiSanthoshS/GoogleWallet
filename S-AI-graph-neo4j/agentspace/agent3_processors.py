"""
Agent 3: Specialized Processors - Different processors for travel/recipe/spending
"""
import google.generativeai as genai
from typing import Dict, Any

class SpecializedProcessor:
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def process_travel(self, receipt_data: Dict[str, Any]) -> Dict[str, Any]:
        # Process travel-related receipts
        raw_text = receipt_data.get("raw_text", "")
        
        prompt = f"""
        Process this travel receipt and extract:
        1. Travel type (hotel, flight, gas, taxi, etc.)
        2. Location/destination
        3. Date and time
        4. Amount spent
        5. Travel category for expense tracking
        6. Any mileage or points earned
        
        Receipt: {raw_text}
        
        Format as JSON with clear categories.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return {
                "category": "travel",
                "processed_data": response.text,
                "status": "success"
            }
        except Exception as e:
            return {"category": "travel", "error": str(e), "status": "error"}
    
    def process_recipe(self, receipt_data: Dict[str, Any]) -> Dict[str, Any]:
        # Process food/grocery receipts
        raw_text = receipt_data.get("raw_text", "")
        
        prompt = f"""
        Process this food/grocery receipt and extract:
        1. Store name and type
        2. List of ingredients/food items with quantities
        3. Nutritional categories (proteins, vegetables, grains, etc.)
        4. Total cost and cost per category
        5. Suggest possible recipes with these ingredients
        6. Dietary information (vegetarian, organic, etc.)
        
        Receipt: {raw_text}
        
        Focus on meal planning and nutrition insights.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return {
                "category": "recipe",
                "processed_data": response.text,
                "status": "success"
            }
        except Exception as e:
            return {"category": "recipe", "error": str(e), "status": "error"}
    
    def process_spending(self, receipt_data: Dict[str, Any]) -> Dict[str, Any]:
        # Process general spending receipts
        raw_text = receipt_data.get("raw_text", "")
        
        prompt = f"""
        Process this general purchase receipt and extract:
        1. Store/merchant information
        2. Purchase category (clothing, electronics, household, etc.)
        3. Individual items with prices
        4. Total amount and taxes
        5. Budget category assignment
        6. Return policy information if available
        
        Receipt: {raw_text}
        
        Focus on expense tracking and budget categorization.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return {
                "category": "spending",
                "processed_data": response.text,
                "status": "success"
            }
        except Exception as e:
            return {"category": "spending", "error": str(e), "status": "error"}
    
    def process_receipt(self, agent_type: str, receipt_data: Dict[str, Any]) -> Dict[str, Any]:
        # Main processing method that routes to specific processor
        if agent_type == "travel":
            return self.process_travel(receipt_data)
        elif agent_type == "recipe":
            return self.process_recipe(receipt_data)
        elif agent_type == "spending":
            return self.process_spending(receipt_data)
        else:
            return {"error": "Unknown agent type", "status": "error"}