import json
import locale
import re
import shutil
import subprocess
import time

from pathlib import Path

from backend.agents.agent import run_repair_agent

from backend.integrations.github_client import get_issue_context

from backend.integrations.git_client import (
    clone_repository,
    run_git_command
)

from backend.sandbox.executor import execute_tests

from backend.tools.file_selector import is_editable_source
from backend.tools.path_utils import resolve_repo_path
from backend.tools.registry import get_verified_diff

from evaluation.metrics import (
    calculate_fail_to_pass,
    calculate_pass_to_pass,
    calculate_regression_rate,
    calculate_hidden_test_pass_rate,
    calculate_file_localization,
    calculate_resolution_rate,
    calculate_average,
    calculate_efficiency_metrics
)


EVALUATION_DIR = Path(__file__).resolve().parent

DATASET_PATH = EVALUATION_DIR / "dataset.json"

RESULTS_DIR = EVALUATION_DIR / "results"

def load_dataset():

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    # Each ID becomes a result filename, including on case-insensitive systems.
    seen = {"summary"}
    for issue in dataset:
        issue_id = issue.get("id")
        if not isinstance(issue_id, str) or not re.fullmatch(r"[\w.-]+", issue_id):
            raise ValueError(f"Invalid issue ID: {issue_id!r}")
        if issue_id.casefold() in seen:
            raise ValueError(f"Duplicate or reserved issue ID: {issue_id}")
        seen.add(issue_id.casefold())

    return dataset

def prepare_repository(issue: dict):

    owner = issue["owner"]

    repository = issue["repository"]

    clone_url = (
        f"https://github.com/{owner}/{repository}.git"
    )

    repo_path = Path(clone_repository(clone_url))

    run_git_command(
        [
            "checkout",
            "--detach",
            issue["base_commit"]
        ],
        cwd=repo_path
    )

    return repo_path

def extract_test_results(stdout: str):

    results = {}

    pattern = re.compile(
        r"^(.+?::.+?)[ \t]+"
        r"(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)"
        r"(?=\s|$)",
        re.MULTILINE
    )

    for test_name, status in pattern.findall(stdout):

        results[test_name.strip()] = status.lower()

    return results

def verify_repair(issue: dict, state):

    patch = get_verified_diff(state)

    if not patch.strip():

        raise ValueError("Agent produced an empty patch")

    if patch != state.tested_diff:
        raise ValueError("Patch differs from the changes tested by the agent")

    if not all(is_editable_source(name) for name in state.modified_files):
        raise ValueError("Agent modified a protected file")

    verification_repo = prepare_repository(issue)

    hidden_source = (
        EVALUATION_DIR / issue["hidden_tests"]
    )

    hidden_destination = resolve_repo_path(verification_repo, "tests/eval_hidden")

    shutil.copytree(
        hidden_source,
        hidden_destination
    )

    # Later benchmark commits still contain failures from earlier issues.
    test_paths = issue.get("test_paths")
    if test_paths:
        test_paths = [*test_paths, "tests/eval_hidden"]

    baseline = execute_tests(
        verification_repo,
        image=state.test_image,
        test_paths=test_paths
    )

    baseline_tests = extract_test_results(
        baseline["stdout"]
    )

    if baseline.get("timed_out"):
        raise ValueError("Independent baseline tests timed out")

    if baseline["exit_code"] != 1:

        raise ValueError(
            "Independent baseline did not produce "
            "the expected test failure"
        )

    hidden_test_names = [
        name for name in baseline_tests
        if name.replace("\\", "/").startswith("tests/eval_hidden/")
    ]

    if not hidden_test_names:

        raise ValueError("No hidden tests were collected")

    if (
        not any(
            status == "failed"
            for status in baseline_tests.values()
        )
        or any(
            status not in {"passed", "failed"}
            for status in baseline_tests.values()
        )
    ):
        raise ValueError("Invalid baseline test results")

    subprocess.run(
        ["git", "apply", "-"],
        # Match run_git_command's encoding without converting LF to CRLF on Windows.
        input=patch.encode(locale.getpreferredencoding(False)),
        cwd=verification_repo,
        check=True,
        capture_output=True
    )

    final = execute_tests(
        verification_repo,
        image=state.test_image,
        test_paths=test_paths
    )

    if final.get("timed_out"):
        raise ValueError("Final tests timed out")
    if final["exit_code"] not in (0, 1):
        raise ValueError(f"Final test run failed to complete (exit {final['exit_code']})")

    final_tests = extract_test_results(
        final["stdout"]
    )

    if not final_tests:
        raise ValueError("No final test results could be read")

    hidden_results = {
        name: final_tests.get(name, "missing")
        for name in hidden_test_names
    }

    verification_passed = (
        final["success"]
        and set(baseline_tests) == set(final_tests)
        and all(
            status == "passed"
            for status in final_tests.values()
        )
    )

    return {
        "verification_passed": verification_passed,
        "baseline_tests": baseline_tests,
        "final_tests": final_tests,
        "hidden_results": hidden_results
    }

def evaluate_issue(issue: dict):

    print("\n" + "=" * 50)

    print("Evaluating:", issue["id"])

    print("=" * 50)

    start_time = time.monotonic()

    issue_context = get_issue_context(
        issue["owner"],
        issue["repository"],
        issue["issue_number"]
    )

    repo_path = prepare_repository(issue)

    state = run_repair_agent(
        issue_context=issue_context,
        repo_path=repo_path,
        test_paths=issue.get("test_paths")
    )

    latency = round(
        time.monotonic() - start_time,
        2
    )

    localization = calculate_file_localization(
        issue["expected_files"],
        list(state.editable_files)
    )

    result = {
        "issue_id": issue["id"],
        "difficulty": issue["difficulty"],
        "status": state.status,
        "resolved": False,

        "selected_files": sorted(
            state.editable_files
        ),

        "modified_files": sorted(
            state.modified_files
        ),

        "file_localization": localization,

        "agent_steps": state.steps,
        "edit_attempts": state.edit_attempts,
        "test_runs": state.test_runs,
        "tool_calls": state.total_tool_calls,
        "rollback_count": state.rollback_count,

        "llm_calls": state.metrics.get(
            "llm_calls"
        ),

        "prompt_tokens": state.metrics.get(
            "prompt_tokens"
        ),

        "completion_tokens": state.metrics.get(
            "completion_tokens"
        ),

        "total_tokens": state.metrics.get(
            "total_tokens"
        ),

        "latency_seconds": latency
    }

    if state.status != "ready_for_review":

        print("Agent did not resolve the issue")

        return result

    try:
        verification = verify_repair(issue, state)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print("Verification error:", error)
        result["status"] = "evaluation_error"
        result["error"] = str(error)
        return result

    baseline = verification["baseline_tests"]

    final = verification["final_tests"]

    result["resolved"] = (
        verification["verification_passed"]
    )

    result["fail_to_pass"] = (
        calculate_fail_to_pass(baseline, final)
    )

    result["pass_to_pass"] = (
        calculate_pass_to_pass(baseline, final)
    )

    result["regression_rate"] = (
        calculate_regression_rate(baseline, final)
    )

    result["hidden_test_pass_rate"] = (
        calculate_hidden_test_pass_rate(
            verification["hidden_results"]
        )
    )

    result["baseline_tests"] = baseline

    result["final_tests"] = final

    return result


def generate_summary(results: list):

    verified_results = [
        result for result in results
        if "final_tests" in result
    ]

    summary = {

        "total_issues": len(results),

        "resolved_issues": sum(
            result["resolved"]
            for result in results
        ),

        "independently_evaluated_issues": len(
            verified_results
        ),

        "resolution_rate": calculate_resolution_rate(
            results
        ),

        "average_fail_to_pass": calculate_average([
            result.get("fail_to_pass")
            for result in verified_results
        ]),

        "average_pass_to_pass": calculate_average([
            result.get("pass_to_pass")
            for result in verified_results
        ]),

        "average_regression_rate": calculate_average([
            result.get("regression_rate")
            for result in verified_results
        ]),

        "average_hidden_test_pass_rate": calculate_average([
            result.get("hidden_test_pass_rate")
            for result in verified_results
        ]),

        "average_file_localization_precision":
            calculate_average([
                result["file_localization"]["precision"]
                for result in results
                if "file_localization" in result
            ]),

        "average_file_localization_recall":
            calculate_average([
                result["file_localization"]["recall"]
                for result in results
                if "file_localization" in result
            ])
    }

    summary.update(
        calculate_efficiency_metrics(results)
    )

    return summary


def main():

    dataset = load_dataset()

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    for issue in dataset:

        try:

            result = evaluate_issue(issue)

        except Exception as error:

            print("Evaluation error:", error)

            result = {
                "issue_id": issue["id"],
                "resolved": False,
                "status": "evaluation_error",
                "error": str(error)
            }

        results.append(result)

        result_path = (
            RESULTS_DIR / f"{issue['id']}.json"
        )

        with open(
            result_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(result, file, indent=4)

    summary = generate_summary(results)

    summary_path = RESULTS_DIR / "summary.json"

    with open(
        summary_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(summary, file, indent=4)

    print("\nFINAL EVALUATION SUMMARY\n")

    print(json.dumps(summary, indent=4))


if __name__ == "__main__":

    main()

