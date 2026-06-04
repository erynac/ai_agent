import os
import argparse
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import *

def main():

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

    if args.verbose:
            print(f"User prompt: {args.user_prompt}")

    for _ in range(20):
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt, temperature=0)
        )

        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

        metadata = response.usage_metadata
        if metadata is None:
                raise RuntimeError("No usage metadata returned from Gemini API")
        prompt_tokens = metadata.prompt_token_count
        response_tokens = metadata.candidates_token_count

        if args.verbose:
            print(f"Prompt tokens: {prompt_tokens}")
            print(f"Response tokens: {response_tokens}")

        if response.function_calls:
            function_responses = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if function_call_result.parts is None:
                    raise Exception("function_call_result.parts is None")
                elif function_call_result.parts[0].function_response is None:
                    raise Exception("function_call_result.parts[0].function_response is None")
                elif function_call_result.parts[0].function_response.response is None:
                    raise Exception("function_call_result.parts[0].function_response.response is None")
                else:
                    function_responses.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_responses))
        else:
            print("Final response:")
            print(response.text)
            return

    print("Maximum number of iterations reached yet the model still hasn't produced a final response")
    sys.exit(1)

if __name__ == "__main__":
    main()