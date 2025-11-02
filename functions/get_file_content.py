import os
from config import MAX_CHARS
from google.genai import types


def get_file_content(working_directory, file_path):
    relative_path = os.path.join(working_directory, file_path)
    absolute_path = os.path.abspath(relative_path)
    absolute_working_dir_path = os.path.abspath(working_directory)
    if not absolute_path.startswith(absolute_working_dir_path):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(absolute_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    with open(absolute_path, "r") as f:
        file_content_string = f.read(MAX_CHARS)
        if len(file_content_string) >= 10000:
            file_content_string += (
                f'...File "{file_path}" truncated at 10000 characters'
            )
        return file_content_string


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the contents of a file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file to read relative to the directory",
            ),
        },
    ),
)
