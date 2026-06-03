import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs arbitrary Python code of the provided file with additional args if provided",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Provided file to execute command with, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional arguments to the provided file_path",
                items=types.Schema(
                    type=types.Type.STRING,
                ),  
            ),
        },
    ),
)

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file])
        if valid_target_file != working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
    except Exception as e:
        return f'Error: {e}'
    
    try:
        command = ["python", target_file]
        if args:
            command.extend(args)
        completed_procces = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30)
        output = ""
        if completed_procces.returncode != 0:
            output += f"Process exited with code {completed_procces.returncode}\n"
        if completed_procces.stdout == "" and completed_procces.stderr == "":
            output += "No output produced"
        else:
            output += f"STDOUT: {completed_procces.stdout}\nSTDERR: {completed_procces.stderr}"
        return output
    except Exception as e:
        return f"Error: executing Python file: {e}"