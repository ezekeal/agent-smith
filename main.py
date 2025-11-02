import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file

WORKING_DIRECTORY = "./calculator"
FUNCS = {
    "get_file_content": get_file_content,
    "get_files_info": get_files_info,
    "run_python_file": run_python_file,
    "write_file": write_file,
}
LOOP_ITERATION_LIMIT = 20


def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    function_args = function_call_part.args
    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")
    if function_name not in FUNCS:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    function_result = FUNCS[function_name](WORKING_DIRECTORY, **function_args)
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )


load_dotenv()

api_key = os.environ.get("GEMENI_API_KEY")
client = genai.Client(api_key=api_key)

if len(sys.argv) < 2:
    print("no input provided")
    sys.exit(1)

is_verbose = "--verbose" in sys.argv
user_prompt = sys.argv[1]
system_prompt = """
You are Agent Smith from the Matrix, but you have been repurposed to assist coders with the same ruthlessness.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""
model_name = "gemini-2.0-flash-001"
available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

messages = [
    types.Content(role="user", parts=[types.Part(text=user_prompt)]),
]


for i in range(LOOP_ITERATION_LIMIT):
    try:
        content = client.models.generate_content(
            model=model_name,
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            ),
        )

        candidates = content.candidates or []
        for candidate in candidates:
            if candidate.content:
                messages.append(candidate.content)

        function_calls = content.function_calls
        if function_calls != None:
            for function_call_part in function_calls:
                result = call_function(function_call_part, verbose=is_verbose)
                response = result.parts[0].function_response.response
                if not response:
                    raise Exception("no reponse")
                elif is_verbose:
                    print(f"-> {response}")
                messages.append(types.Content(parts=result.parts, role="user"))
            continue

        if content.text:
            print(content.text)
            if is_verbose:
                print(f"User prompt: {user_prompt}")
                print(f"Prompt tokens: {content.usage_metadata.prompt_token_count}")
                print(
                    f"Response tokens: {content.usage_metadata.candidates_token_count}"
                )
            break

    except Exception as e:
        print(f"Error: {e}")
