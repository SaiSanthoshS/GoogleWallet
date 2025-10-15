from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.artifacts.in_memory_artifact_service import InMemoryArtifactService
from google.genai import types
from toolbox_core import ToolboxSyncClient

import asyncio
import os
os.environ['GOOGLE_API_KEY'] = 'AIzaSyDkbtukpOO5V-W0EppYjCoSiX2bBRQD-40'
import google.auth.transport.requests
import google.auth
import requests

# Get credentials
credentials, _ = google.auth.default()
auth_req = google.auth.transport.requests.Request()
credentials.refresh(auth_req)

# Get identity token
id_token = credentials.id_token
url = "https://toolbox-408510874806.us-central1.run.app"
headers = {"Authorization": f"Bearer {id_token}"}
response = requests.get(url, headers=headers)
print(response.text)

async def main():
  with ToolboxSyncClient("https://toolbox-408510874806.us-central1.run.app",client_headers=headers) as toolbox_client:

      prompt = """
              You are a assistant who can find who owes how much money to a user
            """

      root_agent = Agent(
          model='gemini-2.0-flash-001',
          name='UserMoney',
          description='A helpful AI assistant.',
          instruction=prompt,
          tools=toolbox_client.load_toolset("neo4jtry"),
      )

      session_service = InMemorySessionService()
      artifacts_service = InMemoryArtifactService()
      session = await session_service.create_session(
          state={}, app_name='UserMoney', user_id='123'
      )
      runner = Runner(
          app_name='UserMoney',
          agent=root_agent,
          artifact_service=artifacts_service,
          session_service=session_service,
      )

      queries = [
          "Find how money user owes?"
      ]

      for query in queries:
          content = types.Content(role='user', parts=[types.Part(text=query)])
          events = runner.run(session_id=session.id,
                              user_id='123', new_message=content)

          responses = (
            part.text
            for event in events
            for part in event.content.parts
            if part.text is not None
          )

          for text in responses:
            print(text)

asyncio.run(main())