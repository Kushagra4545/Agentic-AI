from pathlib import Path

from backend.integrations.git_client import run_git_command
from backend.tools.path_utils import resolve_repo_path

MAX_FILE_BYTES = 256 * 1024

def list_files(repo_path: Path) -> list[str]:

    output = run_git_command(
        [
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "-z"
        ],
        cwd = repo_path
    )

    files = []

    for file in sorted(set(output.split("\0"))):

        if not file:
            continue

        try:
            path = resolve_repo_path(repo_path, file)

            if path.is_file():
                files.append(file)

        except ValueError:
            continue


    return files

def get_file_tree(repo_path: Path, max_files: int = 500) -> str:

    files = list_files(repo_path)

    tree = "\n".join(files[:max_files])

    if len(files) > max_files:
        tree += f"\n... {len(files) - max_files} more files"

    return tree

def _read_text(path: Path) -> str:

    with path.open("rb") as file:
        data = file.read(MAX_FILE_BYTES + 1)

    if len(data) > MAX_FILE_BYTES:
        raise ValueError("File is too Large")

    if b"\x00" in data:
        raise ValueError("Binary files are not supported !!")

    return data.decode("utf-8")

def read_file(repo_path: Path, file_path: str, start_line: int = 1, end_line: int | None = None) -> str:

    path = resolve_repo_path(repo_path, file_path)

    if not path.is_file():
        raise FileNotFoundError(file_path)

    lines = _read_text(path).splitlines()

    if end_line is None:
        end_line = len(lines)

    if not lines:
        return ""

    if start_line < 1 or end_line < start_line:
        raise ValueError("Invalid Line Range !!")

    selected_lines = lines[start_line - 1 : end_line]

    return "\n".join(
        f"{number}: {line}"
        for number, line in enumerate(
            selected_lines,
            start = start_line
        )
    )

def search_code(repo_path: Path, query: str,max_results: int = 50) -> list[dict]:
    if not query.strip() or max_results < 1:
        raise ValueError("Invalid search parameters !!!")

    results = []

    for file in list_files(repo_path):

        try: 
            path = resolve_repo_path(repo_path, file)
            lines = _read_text(path).splitlines()

        except (OSError, ValueError):
            continue

        for line_number, line in enumerate(lines, start = 1):

            if query.casefold() in line.casefold():
                results.append({
                    "file": file,
                    "line": line_number,
                    "content": line.strip()
                })

                if len(results) >= max_results:
                    return results

    return results

def write_file(repo_path: Path, file_path: str, content: str) -> None:

    path = resolve_repo_path(repo_path, file_path)

    data = content.encode("utf-8")

    if len(data) > MAX_FILE_BYTES:
        raise ValueError("Content is too Large !!!")

    path.parent.mkdir(
        parents = True,
        exist_ok= True
    )

    path.write_bytes(data)

def replace_text(repo_path: Path, file_path: str, old_text: str, new_text: str) -> None:

    if not old_text:
        raise ValueError("Old text cannot be empty !!!")

    path = resolve_repo_path(repo_path, file_path)

    content = _read_text(path)

    occurrences = content.count(old_text)

    if occurrences == 0:
        raise ValueError("Target Code Not found !!")

    if occurrences > 1: 
        raise ValueError("Target Code is ambigous !!!")

    updated_content = content.replace(
        old_text,
        new_text,
        1
    )

    write_file(
        repo_path,
        file_path,
        updated_content
    )


