"""
Agent 5: Insights Generator - Provides analytics and insights
"""
import google.generativeai as genai
from typing import Dict, Any, List
from datetime import datetime, timedelta
import json

class InsightsGenerator:
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.receipt_history = []  # this would be a database
    
    def add_to_history(self, receipt_data: Dict[str, Any]):
        # Add processed receipt to history for insights
        self.receipt_history.append({
            **receipt_data,
            "timestamp": datetime.now().isoformat()
        })
    
    def generate_spending_insights(self, timeframe_days: int = 30) -> Dict[str, Any]:
        # Generate spending pattern insights
        try:
            recent_receipts = self._get_recent_receipts(timeframe_days)
            
            if not recent_receipts:
                return {"message": "Not enough data for insights"}
            
            prompt = f"""
            Analyze these recent receipts and provide insights:
            {json.dumps(recent_receipts, indent=2)}
            
            Provide:
            1. Spending trends by category
            2. Most frequent merchants
            3. Average spending per category
            4. Budget recommendations
            5. Unusual spending patterns
            
            Be specific and actionable.
            """
            
            response = self.model.generate_content(prompt)
            
            return {
                "insights": response.text,
                "data_points": len(recent_receipts),
                "timeframe": f"Last {timeframe_days} days"
            }
            
        except Exception as e:
            return {"error": f"Insights generation failed: {str(e)}"}
    
    def generate_travel_insights(self) -> Dict[str, Any]:
        # Generate travel-specific insights
        travel_receipts = [r for r in self.receipt_history if r.get("type") == "travel"]
        
        if not travel_receipts:
            return {"message": "No travel data available"}
        
        try:
            prompt = f"""
            Analyze travel spending patterns:
            {json.dumps(travel_receipts, indent=2)}
            
            Provide:
            1. Most expensive travel categories
            2. Seasonal patterns
            3. Money-saving opportunities
            4. Travel budget optimization
            """
            
            response = self.model.generate_content(prompt)
            return {"travel_insights": response.text}
            
        except Exception as e:
            return {"error": str(e)}
    
    def generate_recipe_insights(self) -> Dict[str, Any]:
        # Generate food/recipe insights
        recipe_receipts = [r for r in self.receipt_history if r.get("type") == "recipe"]
        
        if not recipe_receipts:
            return {"message": "No food purchase data available"}
        
        try:
            prompt = f"""
            Analyze food shopping patterns:
            {json.dumps(recipe_receipts, indent=2)}
            
            Provide:
            1. Most purchased food categories
            2. Nutritional balance assessment
            3. Cost per meal estimates
            4. Meal planning suggestions
            5. Budget-friendly alternatives
            """
            
            response = self.model.generate_content(prompt)
            return {"recipe_insights": response.text}
            
        except Exception as e:
            return {"error": str(e)}
    
    def generate_comprehensive_report(self) -> Dict[str, Any]:
        # Generate comprehensive financial insights
        return {
            "spending_insights": self.generate_spending_insights(),
            "travel_insights": self.generate_travel_insights(),
            "recipe_insights": self.generate_recipe_insights(),
            "summary": {
                "total_receipts": len(self.receipt_history),
                "categories": list(set(r.get("type", "unknown") for r in self.receipt_history)),
                "report_date": datetime.now().isoformat()
            }
        }
    
    def _get_recent_receipts(self, days: int) -> List[Dict[str, Any]]:
        # Get receipts from the last N days
        cutoff_date = datetime.now() - timedelta(days=days)
        recent = []
        
        for receipt in self.receipt_history:
            try:
                receipt_date = datetime.fromisoformat(receipt["timestamp"])
                if receipt_date >= cutoff_date:
                    recent.append(receipt)
            except:
                continue
                
        return recent
    
    def get_quick_stats(self) -> Dict[str, Any]:
        # Get quick statistics
        if not self.receipt_history:
            return {"message": "No data available"}
        
        categories = {}
        for receipt in self.receipt_history:
            cat = receipt.get("type", "unknown")
            categories[cat] = categories.get(cat, 0) + 1
        
        return {
            "total_receipts": len(self.receipt_history),
            "categories_breakdown": categories,
            "most_active_category": max(categories, key=categories.get) if categories else "none"
        }