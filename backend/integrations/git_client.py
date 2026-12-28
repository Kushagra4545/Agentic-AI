import subprocess
from pathlib import Path

from uuid import uuid4
from urllib.parse import urlparse

from backend.config import WORKSPACE_DIR

def run_git_command(args: list[str], cwd: Path | None = None, timeout: int = 120) -> str:

    results = subprocess.run(
        ["git", *args],
        cwd = cwd,
        capture_output= True,
        text= True,
        check= True,
        timeout= timeout,
        shell= False
    )

    return results.stdout

def clone_repository(clone_url: str) -> Path:

    parsed = urlparse(clone_url)

    if parsed.scheme != "https" or parsed.netloc != "github.com":
        raise ValueError("Only HTTPS Github URLs are supported !!!")

    WORKSPACE_DIR.mkdir(
        parents=True,
        exist_ok= True
    )

    task_id = uuid4().hex

    destination = WORKSPACE_DIR / task_id

    run_git_command(
        ["clone", "--", clone_url, str(destination)],
        timeout= 300
    )

    return destination

def create_branch(repo_path: Path, issue_number: int) -> str:

    if issue_number <= 0:
        raise ValueError("Invalid Issue Number !!")

    branch_name = f"issuepilot/fix-{issue_number}"

    run_git_command(
        ["switch", "-c", branch_name],
        cwd = repo_path
    )

    return branch_name

def get_current_branch(repo_path: Path) -> str:

    return run_git_command(
        ["branch", "--show-current"],
        cwd = repo_path
    ).strip()

def get_commit_hash(repo_path: Path) -> str:

    return run_git_command(
        ["rev-parse", "HEAD"],
        cwd = repo_path
    ).strip()

def get_git_status(repo_path: Path) -> str:

    return run_git_command(
        ["status", "--porcelain=v1", "--untracked-files=all"],
        cwd = repo_path
    )

def _get_untracked_files(repo_path: Path) -> list[str]:
    output = run_git_command(
        ["ls-files", "--others", "--exclude-standard", "-z"],
        cwd=repo_path
    )
    return output.split("\0")[:-1]

def get_git_diff(repo_path: Path) -> str:

    diff = run_git_command(
        ["diff", "--no-ext-diff", "--no-textconv", "HEAD", "--"],
        cwd = repo_path
    )
    for path in _get_untracked_files(repo_path):
        try:
            diff += run_git_command(
                ["diff", "--no-index", "--no-ext-diff", "--no-textconv", "--", "/dev/null", path],
                cwd=repo_path
            )
        except subprocess.CalledProcessError as error:
            # git diff --no-index exits with 1 when it finds differences.
            if error.returncode != 1:
                raise
            diff += error.stdout
    return diff

def get_tracked_files(repo_path: Path) -> list[str]:
    return run_git_command(
        ["ls-files"],
        cwd = repo_path
    ).splitlines()

def get_remote_url(repo_path: Path) -> str:
    return run_git_command(
        ["remote", "get-url", "origin"],
        cwd = repo_path
    ).strip()

def get_changed_files(repo_path: Path) -> list[str]:
    output = run_git_command(
        ["diff", "--name-only", "-z", "HEAD", "--"],
        cwd=repo_path
    )
    return sorted(set(output.split("\0")[:-1] + _get_untracked_files(repo_path)))

def stage_files(repo_path: Path, files: list[str]):

    if not files:
        raise ValueError("No files to stage")

    run_git_command(
        ["--literal-pathspace", "add", "--", *files],
        cwd = repo_path
    )

def commit_changes(repo_path: Path, message: str) -> str:

    run_git_command(
        ["commit", "-m", message],
        cwd = repo_path
    )

    return run_git_command(
        ["rev-parse", "HEAD"],
        cwd = repo_path
    ).strip()

def push_branch(repo_path: Path, remote_url: str, branch_name: str, commit_hash: str):

    run_git_command(
        [
            "push",
            remote_url,
            f"{commit_hash}:refs/heads/{branch_name}"
        ],
        cwd = repo_path
    )


