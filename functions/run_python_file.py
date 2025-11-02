import os
import subprocess
from google.genai import types


def run_python_file(working_directory, file_path, args=[]):
    relative_path = os.path.join(working_directory, file_path)
    absolute_path = os.path.abspath(relative_path)
    absolute_working_dir_path = os.path.abspath(working_directory)

    if not absolute_path.startswith(absolute_working_dir_path):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(absolute_path):
        return f'Error: File "{file_path}" not found.'
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    out = ""

    try:
        command = ["uv", "run", file_path] + args
        result = subprocess.run(
            command, cwd=working_directory, capture_output=True, timeout=30
        )

        stdout = result.stdout
        stderr = result.stderr
        exit_code = result.returncode

        if (len(stdout) + len(stderr)) == 0:
            out += "No output produced.\n"

        out += f"STDOUT:\n{stdout}\n\n"
        out += f"STDERR:\n{stderr}\n\n"

        if exit_code != 0:
            out += f"Process exited with code {exit_code}\n"

        return out
    except Exception as e:
        return f"Error: executing Python file: {e}\n"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a python script, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The script file to run relative to the directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="A list of arguments to follow the command that runs the script",
            ),
        },
    ),
)
