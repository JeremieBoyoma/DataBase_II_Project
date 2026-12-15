"""Single-command launcher that runs both FastAPI and Flask together.

Used for deploying the whole app as ONE Web Service on Render (or locally):
1. Starts the FastAPI backend internally on 127.0.0.1:8000.
2. Waits until FastAPI is ready to accept connections.
3. Starts the Flask frontend on 0.0.0.0:$PORT (using gunicorn on Linux/Render).
"""

import os
import signal
import socket
import subprocess
import sys
import time


def wait_for_backend(host="127.0.0.1", port=8000, timeout=20):
    """Wait until FastAPI is listening before starting the Flask server."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except OSError:
            time.sleep(0.3)
    return False


def main():
    port = os.getenv("PORT", "5000")

    env = os.environ.copy()
    env.setdefault("API_BASE_URL", "http://127.0.0.1:8000")

    print("Starting FastAPI backend on http://127.0.0.1:8000 ...")
    backend_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "backend.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
        ],
        env=env,
    )

    if not wait_for_backend():
        print("Warning: FastAPI took longer than expected to start.")

    if sys.platform == "win32":
        frontend_cmd = [sys.executable, "app.py"]
    else:
        frontend_cmd = [
            sys.executable,
            "-m",
            "gunicorn",
            "app:app",
            "--bind",
            f"0.0.0.0:{port}",
            "--workers",
            "2",
        ]

    print(f"Starting Flask frontend on http://0.0.0.0:{port} ...")
    frontend_proc = subprocess.Popen(frontend_cmd, env=env)

    def shutdown(*_args):
        for proc in (frontend_proc, backend_proc):
            if proc.poll() is None:
                proc.terminate()
        sys.exit(0)

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)

    # Keep running until one of the processes exits
    while True:
        if backend_proc.poll() is not None:
            print("FastAPI backend stopped unexpectedly.")
            frontend_proc.terminate()
            sys.exit(backend_proc.returncode or 1)
        if frontend_proc.poll() is not None:
            backend_proc.terminate()
            sys.exit(frontend_proc.returncode or 0)
        time.sleep(1)


if __name__ == "__main__":
    main()
