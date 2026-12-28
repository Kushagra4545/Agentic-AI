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

