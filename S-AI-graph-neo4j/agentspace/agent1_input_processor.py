"""
Agent 1: Input Processor - Handles image input and basic processing
"""
from multiprocessing.dummy import Process
from typing import Dict, Any
import google.generativeai as genai

class InputProcessor:
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def process_image(self, image_data: bytes) -> Dict[str, Any]:
        # Process uploaded image and extract basic receipt information
        try:
            # Convert image to format Gemini can handle
            import PIL.Image as Image
            import io
            
            image = Image.open(io.BytesIO(image_data))
            
            prompt = """
            Analyze this receipt image and extract the following information:
            1. Merchant/Store name
            2. Date of purchase
            3. Total amount
            4. List of items with prices
            5. Receipt type (grocery, restaurant, gas, retail, etc.)
            
            Return the information in a structured format.
            """
            
            response = self.model.generate_content([prompt, image])
            
            return {
                "status": "success",
                "raw_text": response.text,
                "processed": True
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "processed": False
            }
    
    def validate_input(self, data: Dict[str, Any]) -> bool:
        # Validate if the input is a valid receipt
        required_fields = ["raw_text", "processed"]
        return all(field in data for field in required_fields)