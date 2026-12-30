import subprocess 
import time

from pathlib import Path
from uuid import uuid4

from backend.config import WORKSPACE_DIR

from backend.config import BASE_TEST_IMAGE

def execute_tests(
    repo_path: Path,
    timeout: int = 120,
    image: str = BASE_TEST_IMAGE,
    test_paths: list[str] | None = None
) -> dict:

    repo_path = repo_path.resolve()

    if not repo_path.is_dir():
        raise ValueError("Repository does not exist !!!")

    if WORKSPACE_DIR.resolve() not in repo_path.parents:
        raise ValueError("Repository must be inside workspace !!!")

    container_name = f"issuepilot-{uuid4().hex}"

    command = [
        "docker", "run",
        "--rm",
        "--name", container_name,
        "--pull", "never",
        "--network", "none",
        "--memory", "512m",
        "--cpus", "1",
        "--pids-limit", "128",
        "--read-only",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges:true",
        "--tmpfs", "/tmp:rw,nosuid,nodev,size=64m",
        "--env", "HOME=/tmp",
        "--mount",
        f"type=bind,source={repo_path},target=/app,readonly",
        "-w", "/app",
        image,
        "python", "-m", "pytest",
        "-v", "-p", "no:cacheprovider"
    ]

    if test_paths:
        command.extend(["--", *test_paths])

    start_time = time.monotonic()

    try: 
        result = subprocess.run(
            command,
            capture_output= True,
            text= True,
            timeout=timeout,
            shell=False
        )

        return {
            "success": result.returncode == 0,
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "duration": round(
                time.monotonic() - start_time, 2
            ),
            "timed_out": False
        }
    except subprocess.TimeoutExpired:
        subprocess.run(
            ["docker", "rm", "-f", container_name],
            capture_output= True,
            timeout=15,
            check=False
        )

        return {
            "success": False,
            "exit_code": None,
            "stdout": "",
            "stderr": "Test execution timed out",
            "duration": round(
                time.monotonic() - start_time, 2
            ),
            "timed_out": True
        }
    

