import os
import argparse
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise RuntimeError("GEMINI_API_KEY is not set")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
args = parser.parse_args()

response = client.models.generate_content(
    model='gemini-2.5-flash', contents=args.user_prompt
)

if response.usage_metadata is None:
    raise RuntimeError("No usage metadata returned from Gemini API")
metadata = response.usage_metadata
prompt_tokens = metadata.prompt_token_count
response_tokens = metadata.candidates_token_count

print(f"User prompt: {args.user_prompt}")
print(f"Prompt tokens: {prompt_tokens}")
print(f"Response tokens: {response_tokens}")
print("Response:")
print(response.text)