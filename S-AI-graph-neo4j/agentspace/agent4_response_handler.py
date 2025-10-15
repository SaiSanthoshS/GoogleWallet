"""
Agent 4: Response Handler - Formats and structures final response
"""
import json
from typing import Dict, Any
from datetime import datetime

class ResponseHandler:
    def __init__(self):
        self.response_templates = {
            "travel": self._format_travel_response,
            "recipe": self._format_recipe_response,
            "spending": self._format_spending_response
        }
    
    def _format_travel_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        # Format travel-specific response
        return {
            "type": "travel",
            "summary": "Travel expense processed",
            "data": data.get("processed_data", ""),
            "suggestions": [
                "Track mileage for tax deductions",
                "Save receipts for expense reports",
                "Consider travel rewards programs"
            ]
        }
    
    def _format_recipe_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        # Format recipe-specific response
        return {
            "type": "recipe",
            "summary": "Grocery/food receipt processed",
            "data": data.get("processed_data", ""),
            "suggestions": [
                "Plan meals for the week",
                "Check expiration dates",
                "Consider batch cooking"
            ]
        }
    
    def _format_spending_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        # Format general spending response
        return {
            "type": "spending",
            "summary": "Purchase receipt processed",
            "data": data.get("processed_data", ""),
            "suggestions": [
                "Review budget categories",
                "Track spending patterns",
                "Consider if purchase was necessary"
            ]
        }
    
    def format_response(self, processed_data: Dict[str, Any]) -> Dict[str, Any]:
        # Main method to format final response
        try:
            category = processed_data.get("category", "spending")
            
            if processed_data.get("status") == "error":
                return {
                    "success": False,
                    "error": processed_data.get("error", "Processing failed"),
                    "timestamp": datetime.now().isoformat()
                }
            
            # Use appropriate formatter
            formatter = self.response_templates.get(category, self._format_spending_response)
            formatted_response = formatter(processed_data)
            
            # Add metadata
            formatted_response.update({
                "success": True,
                "timestamp": datetime.now().isoformat(),
                "processing_chain": ["input_processor", "orchestrator", "specialized_processor", "response_handler"]
            })
            
            return formatted_response
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Response formatting failed: {str(e)}",
                "timestamp": datetime.now().isoformat()
            }
    
    def add_user_context(self, response: Dict[str, Any], user_preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        # Add personalized context to response
        if user_preferences:
            response["personalized_tips"] = self._get_personalized_tips(
                response.get("type"), user_preferences
            )
        return response
    
    def _get_personalized_tips(self, receipt_type: str, preferences: Dict[str, Any]) -> list:
        # Generate personalized tips based on user preferences
        tips_map = {
            "travel": ["Set travel budget alerts", "Use travel apps for deals"],
            "recipe": ["Try new healthy recipes", "Plan weekly meals"],
            "spending": ["Review monthly budget", "Compare prices before buying"]
        }
        return tips_map.get(receipt_type, ["Keep track of your expenses"])