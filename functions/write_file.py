import os
from google.genai import types


def write_file(working_directory, file_path, content):
    relative_path = os.path.join(working_directory, file_path)
    absolute_path = os.path.abspath(relative_path)
    absolute_working_dir_path = os.path.abspath(working_directory)
    if not absolute_path.startswith(absolute_working_dir_path):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    try:
        with open(absolute_path, "w") as f:
            f.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error: "{e}"'


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Creates a new file or overwrites an existing file with the content provided, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The name of the file to write relative to the directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write to the file",
            ),
        },
    ),
)
