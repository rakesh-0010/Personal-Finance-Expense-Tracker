import os
import sys
import subprocess

port = os.environ.get("PORT", 8000)  # Default to 8000 if PORT is not set
bind_address = f"0.0.0.0:{port}"

# Ensure gunicorn is found within the venv
gunicorn_path = sys.executable.replace("python", "gunicorn")

# Construct the gunicorn command
command = [
    gunicorn_path,
    "--bind", bind_address,
    "--chdir", "backend",
    "config.wsgi:application",
    "--workers", "1",
    "--timeout", "120",
]

print(f"Running command: {' '.join(command)}") # For debugging

try:
    subprocess.run(command, check=True)
except FileNotFoundError:
    print(f"Error: '{gunicorn_path}' not found. Make sure gunicorn is installed in your virtual environment.")
    sys.exit(1)
except subprocess.CalledProcessError as e:
    print(f"Error executing gunicorn: {e}")
    sys.exit(1)
