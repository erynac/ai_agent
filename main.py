import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import *

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise RuntimeError("GEMINI_API_KEY is not set")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

messages: list[types.Content] = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
]

response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=messages,
    config=types.GenerateContentConfig(
         tools=[available_functions],
         system_instruction=system_prompt, temperature=0)
)

metadata = response.usage_metadata
if metadata is None:
        raise RuntimeError("No usage metadata returned from Gemini API")
prompt_tokens = metadata.prompt_token_count
response_tokens = metadata.candidates_token_count

if args.verbose is True:
    print(f"User prompt: {args.user_prompt}")
    print(f"Prompt tokens: {prompt_tokens}")
    print(f"Response tokens: {response_tokens}")

if response.function_calls is not None:
    function_results_list = []
    for function_call in response.function_calls:
        function_call_result = call_function(function_call, args.verbose)
        if function_call_result.parts is None:
            raise Exception("function_call_result.parts is None")
        elif function_call_result.parts[0].function_response is None:
            raise Exception("function_call_result.parts[0].function_response is None")
        elif function_call_result.parts[0].function_response.response is None:
            raise Exception("function_call_result.parts[0].function_response.response is None")
        else:
            function_results_list.append(function_call_result.parts[0])
        if args.verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")
else:
    print("Response:")
    print(response.text)