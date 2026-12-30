import json 
import re

from pathlib import Path

from backend.tools.file_tools import list_files

from backend.tools.code_tools import build_code_index

from backend.agents.recovery import summarize_test_result

def is_editable_source(file_path: str) -> bool:

    path = Path(file_path)

    if path.suffix.lower() != ".py":
        return False

    protected_dirs = {
        "tests",
        "test",
        "python_testcases",
        ".github",
        ".git",
        ".venv",
        "venv"
    }

    if any(
        part.lower() in protected_dirs
        for part in path.parts[:-1]
    ):
        return False

    name = path.name.lower()

    if (
        name.startswith("test_")
        or name.endswith("_test.py")
    ):
        return False

    protected_files = {
        "conftest.py",
        "setup.py"
    }

    if name in protected_files:
        return False

    return True


STOP_WORDS = {
    "the", "a", "an", "is", "are",
    "in", "of", "to", "for", "and",
    "with", "when", "from", "be",
    "should", "expected", "actual",
    "test", "failed", "error", "none",
    "return", "file", "line", "py"
}


def extract_keywords(text: str) -> set[str]:

    words = re.findall(
        r"[a-zA-Z0-9]+",
        text.lower()
    )

    return {
        word for word in words 
        if len(word) > 2
        and word not in STOP_WORDS
    }

def select_editable_files(repo_path: Path, issue_context: dict, baseline_result: dict, max_files: int = 5) -> set[str]:

    context = json.dumps({
        "issue": issue_context,
        "test_failure": summarize_test_result(baseline_result)
    }).lower()

    context = context.replace("\\", "/")

    keywords = extract_keywords(context)

    candidates = {
        file: 0
        for file in list_files(repo_path)
        if is_editable_source(file)
    }

    index = build_code_index(repo_path)

    for file in candidates:

        if file.lower() in context:
            candidates[file] += 100

        file_keywords = extract_keywords(file)

        candidates[file] += (
            10 * len(file_keywords & keywords)
        )

    for symbol in index["symbols"]:

        file = symbol["file"]

        if file not in candidates:
            continue

        symbol_keywords = extract_keywords(
            symbol["qualified_name"]
        )

        candidates[file] += (
            5 * len(symbol_keywords & keywords)
        )


    ranked = sorted(
        candidates.items(),
        key=lambda item: (-item[1], item[0])
    )

    selected = {
        file 
        for file, score in ranked[:max_files]
        if score > 0
    }

    return selected

