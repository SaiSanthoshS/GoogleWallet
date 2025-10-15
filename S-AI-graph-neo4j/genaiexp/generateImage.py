import vertexai
from google import genai
from google.genai.types import GenerateContentConfig, Modality
from PIL import Image
from io import BytesIO

# 1. Initialize Vertex AI
# IMPORTANT: Replace with your actual project ID and location
vertexai.init() # Example location

# 2. Initialize the genai client (it should now pick up the Vertex AI credentials)
client = genai.Client(vertexai=True, project="s-ai-467013", location="us-central1")

try:
    response = client.models.generate_content(
        model="gemini-2.0-flash-preview-image-generation",
        contents=(
            "Generate an image of the Eiffel tower with fireworks in the background."
        ),
        config=GenerateContentConfig(response_modalities=[Modality.TEXT, Modality.IMAGE]),
    )

    for part in response.candidates[0].content.parts:
        if part.text:
            print(part.text)
        elif part.inline_data:
            image = Image.open(BytesIO((part.inline_data.data)))
            image.save("example-image.png")
            print("Image saved as example-image.png")

except Exception as e:
    print(f"An error occurred: {e}")