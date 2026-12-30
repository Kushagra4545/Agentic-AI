from pathlib import Path

from backend.config import BASE_TEST_IMAGE

from backend.sandbox.executor import execute_tests


def run_tests(
    repo_path: Path,
    image: str = BASE_TEST_IMAGE,
    test_paths: list[str] | None = None
) -> dict:

    result = execute_tests(
        repo_path,
        image=image,
        test_paths=test_paths
    )

    if result["timed_out"]:
        status = "timeout"

    elif result["exit_code"] == 0:
        status = "passed"

    elif result["exit_code"] == 1:
        status = "failed"

    elif result["exit_code"] == 5:
        status = "no_tests"

    else:
        status = "execution_error"

    return {
        **result,
        "status": status
    }
