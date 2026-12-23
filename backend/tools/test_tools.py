from pathlib import Path

from backend.sandbox.executor import execute_tests

def run_tests(repo_path: Path) -> dict:

    result = execute_tests(repo_path)

    if result["timed_out"]:
        result["status"] = "timeout"

    elif result["exit_code"] == 0:
        result["status"] = "passed"

    elif result["exit_code"] == 1:
        result["status"] = "failed"

    elif result["exit_code"] == 5:
        result["status"] = "no_tests"

    else:
        result["status"] = "execution_error"

    return result
