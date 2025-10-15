"""
Test Client for Receipt Processing System
Run this after starting flask_server.py
"""
import requests
import json
import time
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

def create_sample_receipt_image():
    """Create a sample receipt image for testing"""
    # Create a simple receipt image
    img = Image.new('RGB', (400, 600), color='white')
    draw = ImageDraw.Draw(img)
    
    # Try to use default font
    try:
        font = ImageFont.truetype("arial.ttf", 20)
        small_font = ImageFont.truetype("arial.ttf", 16)
    except:
        font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    
    # Draw receipt content
    receipt_text = [
        "WALMART SUPERCENTER",
        "Store #1234",
        "123 Main Street",
        "Anytown, ST 12345",
        "",
        "Date: 01/15/2024",
        "Time: 14:30:25",
        "",
        "GROCERY ITEMS:",
        "Bananas 3lb        $2.50",
        "Milk 1 gallon      $3.99", 
        "Bread wheat        $2.89",
        "Chicken breast 2lb $8.99",
        "Eggs dozen         $2.75",
        "Apples 2lb         $3.49",
        "",
        "Subtotal:         $24.61",
        "Tax:              $1.97", 
        "TOTAL:           $26.58",
        "",
        "Payment: VISA ****1234",
        "Thank you for shopping!"
    ]
    
    y_position = 20
    for line in receipt_text:
        if line.startswith("WALMART") or line.startswith("TOTAL:"):
            draw.text((50, y_position), line, fill='black', font=font)
        else:
            draw.text((50, y_position), line, fill='black', font=small_font)
        y_position += 25
    
    # Save to BytesIO
    img_bytes = BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    return img_bytes

def test_system():
    """Test the receipt processing system"""
    base_url = "http://localhost:5000"
    
    print("Testing Receipt Processing System")
    print("=" * 40)
    
    # Test 1: Health check
    print("\n1. Testing health check...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✓ Health check passed")
            print(f"Response: {response.json()}")
        else:
            print("✗ Health check failed")
            return
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to server. Make sure flask_server.py is running!")
        return
    
    # Test 2: Test agents
    print("\n2. Testing agents...")
    response = requests.get(f"{base_url}/test")
    if response.status_code == 200:
        print("✓ Agent test passed")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    else:
        print("✗ Agent test failed")
    
    # Test 3: Process receipt
    print("\n3. Testing receipt processing...")
    try:
        # Create sample receipt image
        sample_image = create_sample_receipt_image()
        
        files = {"image": ("sample_receipt.jpg", sample_image, "image/jpeg")}
        response = requests.post(f"{base_url}/process-receipt", files=files)
        
        if response.status_code == 200:
            result = response.json()
            print("✓ Receipt processing successful")
            print(f"Type: {result.get('type', 'unknown')}")
            print(f"Summary: {result.get('summary', 'no summary')}")
            print("Suggestions:")
            for suggestion in result.get('suggestions', []):
                print(f"  - {suggestion}")
        else:
            print("✗ Receipt processing failed")
            print(f"Error: {response.text}")
    
    except Exception as e:
        print(f"✗ Receipt processing error: {e}")
    
    # Wait a moment for processing
    time.sleep(1)
    
    # Test 4: Get statistics
    print("\n4. Testing statistics...")
    response = requests.get(f"{base_url}/stats")
    if response.status_code == 200:
        stats = response.json()
        print("✓ Statistics retrieved")
        print(f"Response: {json.dumps(stats, indent=2)}")
    else:
        print("✗ Statistics failed")
    
    # Test 5: Get insights
    print("\n5. Testing insights...")
    response = requests.get(f"{base_url}/insights")
    if response.status_code == 200:
        insights = response.json()
        print("✓ Insights generated")
        print(f"Response: {json.dumps(insights, indent=2)}")
    else:
        print("✗ Insights failed")
        print(f"Error: {response.text}")
    
    # Test 6: Test different timeframes
    print("\n6. Testing insights with different timeframes...")
    for days in [7, 14, 30]:
        response = requests.get(f"{base_url}/insights?days={days}")
        if response.status_code == 200:
            print(f"✓ Insights for {days} days successful")
        else:
            print(f"✗ Insights for {days} days failed")
    
    print("\n" + "=" * 40)
    print("Testing completed!")

def manual_test_examples():
    """Show manual testing examples"""
    print("\nManual Testing Examples:")
    print("-" * 25)
    print("1. Save any receipt image as 'test_receipt.jpg'")
    print("2. Use this curl command:")
    print("   curl -X POST -F 'image=@test_receipt.jpg' http://localhost:5000/process-receipt")
    print("\n3. Or use these direct URL tests in browser:")
    print("   http://localhost:5000/health")
    print("   http://localhost:5000/test") 
    print("   http://localhost:5000/stats")
    print("   http://localhost:5000/insights")
    
    print("\n4. Example receipt types to test:")
    print("   - Grocery store receipts (Walmart, Target, etc.)")
    print("   - Gas station receipts (Shell, BP, etc.)")
    print("   - Restaurant receipts")
    print("   - Retail receipts (Best Buy, Amazon, etc.)")
    print("   - Hotel receipts")

if __name__ == "__main__":
    print("Receipt Processing System Test Client")
    print("Make sure flask_server.py is running first!")
    print()
    
    choice = input("Choose test method:\n1. Automated test\n2. Manual examples\n3. Both\nEnter choice (1-3): ")
    
    if choice in ['1', '3']:
        test_system()
    
    if choice in ['2', '3']:
        manual_test_examples()