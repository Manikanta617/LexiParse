import os
from dotenv import load_dotenv
import vertexai
from vertexai.generative_models import GenerativeModel

load_dotenv('backend/.env')
project = os.environ.get('GOOGLE_CLOUD_PROJECT')
location = os.environ.get('GOOGLE_CLOUD_LOCATION', 'us-central1')
creds = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')

if creds:
    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = creds

print(f"Initializing Vertex AI with project: {project}, location: {location}")
vertexai.init(project=project, location=location)

models = ['gemini-3.5-flash', 'gemini-3.7-flash', 'gemini-2.0-flash', 'gemini-1.5-flash']
for m in models:
    try:
        print(f"Testing model: {m}...")
        model = GenerativeModel(m)
        res = model.generate_content("Respond with exact JSON: {\"status\": \"verified\", \"model\": \"" + m + "\"}")
        print(f"-> SUCCESS on {m}! Response: {res.text.strip()}")
        break
    except Exception as e:
        print(f"-> FAILED on {m}: {e}")
