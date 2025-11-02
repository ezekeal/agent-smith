import os
from functools import reduce
from google.genai import types

def get_files_info(working_directory, directory="."):
    relative_path = os.path.join(working_directory, directory)
    absolute_path = os.path.abspath(relative_path)
    absolute_working_dir_path = os.path.abspath(working_directory)
    if not absolute_path.startswith(absolute_working_dir_path):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(absolute_path):
        return f'Error: "{directory}" is not a directory'
    
    def file_mapper(item):
        item_path = os.path.join(absolute_path, item)
        file_size = os.path.getsize(item_path)
        is_dir = os.path.isdir(item_path)
        return f"- {item}: file_size={file_size} bytes, is_dir={is_dir}"

    
    contents = os.listdir(absolute_path)
    file_details = list(map(file_mapper, contents))
    formatted_details = '\n'.join(file_details)
    return formatted_details


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)