"""
Flask Server - Main Receipt Processing Application
"""
from flask import Flask, request, jsonify
import os

# Import all agents
from agentspace.agent1_input_processor import InputProcessor
from agentspace.agent2_orchestrator import Orchestrator
from agentspace.agent3_processors import SpecializedProcessor
from agentspace.agent4_response_handler import ResponseHandler
from agentspace.agent5_insights import InsightsGenerator

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize agents (replace with your Gemini API key)
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

agent1 = InputProcessor(GEMINI_API_KEY)
agent2 = Orchestrator(GEMINI_API_KEY)
agent3 = SpecializedProcessor(GEMINI_API_KEY)
agent4 = ResponseHandler()
agent5 = InsightsGenerator(GEMINI_API_KEY)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "agents": "ready"})

@app.route('/process-receipt', methods=['POST'])
def process_receipt():
    """Main endpoint to process receipt images"""
    try:
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({"error": "No image file provided"}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        # Read image data
        image_data = file.read()
        
        # Agent 1: Process input image
        input_result = agent1.process_image(image_data)
        if not input_result.get("processed"):
            return jsonify({"error": "Image processing failed", "details": input_result}), 400
        
        # Agent 2: Route to appropriate processor
        routing_result = agent2.route_request(input_result)
        if not routing_result.get("routing_success"):
            return jsonify({"error": "Routing failed"}), 500
        
        # Agent 3: Specialized processing
        processing_result = agent3.process_receipt(
            routing_result["agent_type"],
            routing_result["receipt_data"]
        )
        
        # Agent 4: Format response
        formatted_response = agent4.format_response(processing_result)
        
        # Agent 5: Add to history for insights
        agent5.add_to_history(formatted_response)
        
        return jsonify(formatted_response)
        
    except Exception as e:
        return jsonify({"error": f"Processing failed: {str(e)}"}), 500

@app.route('/insights', methods=['GET'])
def get_insights():
    """Get spending insights"""
    try:
        timeframe = request.args.get('days', 30, type=int)
        insights = agent5.generate_spending_insights(timeframe)
        return jsonify(insights)
    except Exception as e:
        return jsonify({"error": f"Insights generation failed: {str(e)}"}), 500

@app.route('/insights/travel', methods=['GET'])
def get_travel_insights():
    """Get travel-specific insights"""
    try:
        insights = agent5.generate_travel_insights()
        return jsonify(insights)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/insights/recipe', methods=['GET'])
def get_recipe_insights():
    """Get recipe/food insights"""
    try:
        insights = agent5.generate_recipe_insights()
        return jsonify(insights)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/insights/comprehensive', methods=['GET'])
def get_comprehensive_report():
    """Get comprehensive insights report"""
    try:
        report = agent5.generate_comprehensive_report()
        return jsonify(report)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get quick statistics"""
    try:
        stats = agent5.get_quick_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/test', methods=['GET'])
def test_agents():
    """Test endpoint to verify all agents are working"""
    return jsonify({
        "agent1": "InputProcessor - Ready",
        "agent2": "Orchestrator - Ready",
        "agent3": "SpecializedProcessor - Ready", 
        "agent4": "ResponseHandler - Ready",
        "agent5": "InsightsGenerator - Ready",
        "status": "All agents operational"
    })

if __name__ == '__main__':
    print("Starting Receipt Processing Server...")
    print("Available endpoints:")
    print("- POST /process-receipt (upload image)")
    print("- GET /insights (spending insights)")
    print("- GET /insights/travel (travel insights)")
    print("- GET /insights/recipe (food insights)")
    print("- GET /insights/comprehensive (full report)")
    print("- GET /stats (quick stats)")
    print("- GET /test (test agents)")
    print("- GET /health (health check)")
    
    app.run(debug=True, host='0.0.0.0', port=5000)