from google import genai
from google.genai.types import HttpOptions, Part


# 2. Initialize the genai client (it should now pick up the Vertex AI credentials)
client = genai.Client(vertexai=True, project="s-ai-467013", location="us-central1")
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=[
        "What is shown in this image?",
        Part.from_uri(
            file_uri="gs://cloud-samples-data/generative-ai/image/scones.jpg",
            mime_type="image/jpeg",
        ),
    ],
)
print(response.text)
# Example response:
# The image shows a flat lay of blueberry scones arranged on parchment paper. There are ...