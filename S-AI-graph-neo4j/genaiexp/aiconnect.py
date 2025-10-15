import google.generativeai as genai

genai.configure(api_key="AIzaSyDkbtukpOO5V-W0EppYjCoSiX2bBRQD-40")

model = genai.GenerativeModel("gemini-2.5-flash")
response = model.generate_content("How does AI work?")
print(response.text)





