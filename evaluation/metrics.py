def calculate_percentage(numerator: int, denominator: int):

    if denominator == 0:
        return None

    return round((numerator / denominator) * 100, 2)

def calculate_fail_to_pass(
    baseline_results: dict,
    final_results: dict
):

    total_failed = 0
    fixed_tests = 0

    for test, status in baseline_results.items():

        if status == "failed":

            total_failed += 1

            if final_results.get(test) == "passed":
                fixed_tests += 1

    return calculate_percentage(
        fixed_tests,
        total_failed
    )

def calculate_pass_to_pass(
    baseline_results: dict,
    final_results: dict
):

    total_passed = 0
    preserved_tests = 0

    for test, status in baseline_results.items():

        if status == "passed":

            total_passed += 1

            if final_results.get(test) == "passed":
                preserved_tests += 1

    return calculate_percentage(
        preserved_tests,
        total_passed
    )

def calculate_regression_rate(
    baseline_results: dict,
    final_results: dict
):

    total_passed = 0
    regressions = 0

    for test, status in baseline_results.items():

        if status == "passed":

            total_passed += 1

            if final_results.get(test) != "passed":
                regressions += 1

    return calculate_percentage(
        regressions,
        total_passed
    )

def calculate_hidden_test_pass_rate(
    hidden_results: dict
):

    passed = 0

    for status in hidden_results.values():

        if status == "passed":
            passed += 1

    return calculate_percentage(
        passed,
        len(hidden_results)
    )

def calculate_file_localization(
    expected_files: list,
    selected_files: list
):

    expected = set(expected_files)

    selected = set(selected_files)

    correct_files = expected.intersection(selected)

    precision = calculate_percentage(
        len(correct_files),
        len(selected)
    )

    recall = calculate_percentage(
        len(correct_files),
        len(expected)
    )

    return {
        "precision": precision,
        "recall": recall,
        "exact_match": expected == selected
    }

def is_issue_resolved(
    baseline_results: dict,
    final_results: dict,
    verification_passed: bool
):

    if not verification_passed:
        return False

    failed_tests = [
        test
        for test, status in baseline_results.items()
        if status == "failed"
    ]

    if not failed_tests:
        return False

    for test, status in baseline_results.items():

        if status in {"passed", "failed"}:

            if final_results.get(test) != "passed":
                return False

    return True

def calculate_resolution_rate(results: list):

    resolved = 0

    for result in results:

        if result["resolved"]:
            resolved += 1

    return calculate_percentage(
        resolved,
        len(results)
    )

def calculate_average(values: list):

    values = [
        value for value in values
        if value is not None
    ]

    if not values:
        return None

    return round(sum(values) / len(values), 2)

def calculate_efficiency_metrics(results: list):

    return {

        "average_tokens": calculate_average([
            result.get("total_tokens")
            for result in results
        ]),

        "average_latency": calculate_average([
            result.get("latency_seconds")
            for result in results
        ]),

        "average_llm_calls": calculate_average([
            result.get("llm_calls")
            for result in results
        ]),

        "average_tool_calls": calculate_average([
            result.get("tool_calls")
            for result in results
        ]),

        "average_test_runs": calculate_average([
            result.get("test_runs")
            for result in results
        ]),

        "average_rollbacks": calculate_average([
            result.get("rollback_count")
            for result in results
        ])
    }