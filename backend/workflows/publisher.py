from backend.agents.state import AgentState

from backend.tools.registry import get_verified_diff

from backend.agents.agent import is_ready_for_review

from backend.integrations.git_client import (
    stage_files,
    commit_changes,
    push_branch,
    run_git_command
)

from backend.storage.state_store import save_state

from backend.utils.logger import log_event

from backend.integrations.github_client import (
    create_pull_request
)

from backend.storage.state_store import get_state_diff

def verify_approval(state: AgentState):

    if (
        state.status != "approved"
        or state.approval_status != "approved"
        or state.approved_target is None
    ):
        raise PermissionError("Human approval required")

    if not is_ready_for_review(state):
        raise ValueError("Test verification failed")

    if get_verified_diff(state) != state.approved_diff:
        raise ValueError("Approved changes have been modified")

    current_commit = run_git_command(
        ["rev-parse", "HEAD"],
        cwd=state.repo_path
    ).strip()

    if current_commit != state.approved_commit:
        raise ValueError("Base commit has changed")

    branch = run_git_command(
        ["branch", "--show-current"],
        cwd=state.repo_path
    ).strip()

    if branch != state.approved_target["head"]:
        raise ValueError("Approved branch has changed")

def publish_approved_changes(state: AgentState):

    verify_approval(state)

    target = state.approved_target

    owner = target["owner"]
    repo = target["repo"]
    branch = target["head"]
    issue_number = target["issue_number"]

    remote_url = f"https://github.com/{owner}/{repo}.git"

    origin = run_git_command(
        ["remote", "get-url", "origin"],
        cwd=state.repo_path
    ).strip()

    if origin != remote_url:
        raise ValueError("Unexpected repository remote")

    if branch == target["base"]:
        raise ValueError("Cannot push directly to base branch")

    # Check whether the repair branch already exists remotely.

    remote_branch = run_git_command(
        ["ls-remote", "--heads", remote_url, branch],
        cwd=state.repo_path
    ).strip()

    if remote_branch:
        raise ValueError("Remote repair branch already exists")

    # Stage approved files.

    stage_files(
        state.repo_path,
        state.modified_files
    )

    # Verify staged changes.

    staged_diff = run_git_command(
        [
            "diff",
            "--cached",
            "--no-ext-diff",
            "--no-textconv",
            "HEAD",
            "--"
        ],
        cwd=state.repo_path
    )

    if staged_diff != state.approved_diff:
        raise ValueError("Staged changes differ from approval")

    # Create commit.

    state.published_commit = commit_changes(
        state.repo_path,
        f"Fix issue #{issue_number}"
    )

    state.status = "committed"

    save_state(state)

    log_event(state, "changes_committed")

    print("Commit:", state.published_commit)

    # Push branch.

    push_branch(
        state.repo_path,
        remote_url,
        branch,
        state.published_commit
    )

    state.status = "pushed"

    save_state(state)

    log_event(state, "branch_pushed")

    print("Branch pushed successfully:", branch)

    return state

def generate_pr_body(state: AgentState) -> str:

    issue_number = state.approved_target["issue_number"]

    files = "\n".join(
        f"- {file}"
        for file in state.modified_files
    )

    return f"""
## Summary

Automated fix for GitHub issue #{issue_number}.

## Modified Files

{files}

## Test Results

- Baseline: {state.baseline_result["status"]}
- Final: {state.latest_test_result["status"]}

## Human Review

Approved before publishing.

Closes #{issue_number}
"""


def open_pull_request(state: AgentState) -> dict:

    if state.status != "pushed":
        raise ValueError("Branch must be pushed first")

    if state.approval_status != "approved":
        raise PermissionError("Human approval required")

    if not state.published_commit or not state.approved_target:
        raise ValueError("Publishing information is missing")

    get_state_diff(state)

    target = state.approved_target

    remote_url = (
        f"https://github.com/"
        f"{target['owner']}/{target['repo']}.git"
    )

    # Verify the remote repair branch.

    remote_head = run_git_command(
        [
            "ls-remote",
            "--heads",
            remote_url,
            f"refs/heads/{target['head']}"
        ],
        cwd=state.repo_path
    ).strip()

    if (
        not remote_head
        or remote_head.split()[0] != state.published_commit
    ):
        raise ValueError("Remote repair branch has changed")

    # Verify the base branch has not changed.

    remote_base = run_git_command(
        [
            "ls-remote",
            "--heads",
            remote_url,
            f"refs/heads/{target['base']}"
        ],
        cwd=state.repo_path
    ).strip()

    if (
        not remote_base
        or remote_base.split()[0] != state.approved_commit
    ):
        raise ValueError("Remote base branch has changed")

    # Create the pull request.

    pull_request = create_pull_request(
        owner=target["owner"],
        repo=target["repo"],
        title=f"Fix issue #{target['issue_number']}",
        body=generate_pr_body(state),
        head=target["head"],
        base=target["base"]
    )

    state.pull_request_url = pull_request["html_url"]

    state.pull_request_number = pull_request["number"]

    state.status = "pr_created"

    save_state(state)

    log_event(
        state,
        "pull_request_created"
    )

    return pull_request
