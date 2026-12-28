from backend.agents.state import AgentState
from backend.agents.agent import is_ready_for_review

from backend.tools.registry import get_verified_diff

from backend.integrations.git_client import run_git_command

from backend.storage.state_store import save_state, load_state

from backend.utils.logger import log_event

def display_review(
    state: AgentState,
    diff: str,
    target: dict
) -> None:

    print("\n========== HUMAN REVIEW ==========")

    print("\nRun ID:")
    print(state.run_id)

    print("\nGitHub Issue:")
    print(state.issue_context)

    print("\nPublishing Target:")
    print(target)

    print("\nRepair Plan:")
    print(state.repair_plan)

    print("\nModified Files:")
    print(state.modified_files)

    print("\nBaseline Test Results:")
    print(state.baseline_result)

    print("\nFinal Test Results:")
    print(state.latest_test_result)

    print("\nProposed Code Changes:")
    print(diff)

    print("\n==================================")

def request_approval(
    state: AgentState,
    owner: str,
    repo: str,
    issue_number: int,
    base_branch: str
) -> bool:

    # Step 1: Verify agent execution.

    if state.status != "ready_for_review":
        raise ValueError("Agent is not ready for review")

    if not is_ready_for_review(state):
        raise ValueError("Backend verification failed")

    # Step 2: Capture current repository state.

    diff = get_verified_diff(state)

    commit = run_git_command(
        ["rev-parse", "HEAD"],
        cwd=state.repo_path
    ).strip()

    branch = run_git_command(
        ["branch", "--show-current"],
        cwd=state.repo_path
    ).strip()

    if commit != state.base_commit:
        raise ValueError("Repository base commit has changed")

    if not branch or branch == base_branch:
        raise ValueError("Invalid repair branch")

    # Step 3: Verify repository destination.

    expected_remote = f"https://github.com/{owner}/{repo}.git"

    origin = run_git_command(
        ["remote", "get-url", "origin"],
        cwd=state.repo_path
    ).strip()

    if origin != expected_remote:
        raise ValueError("Unexpected repository remote")

    target = {
        "owner": owner,
        "repo": repo,
        "issue_number": issue_number,
        "head": branch,
        "base": base_branch
    }

    # Step 4: Persist pending state.

    state.approval_status = "pending"

    save_state(state)

    display_review(state, diff, target)

    # Step 5: Request a human decision.

    while True:

        decision = input(
            "\nApprove or reject changes? "
        ).strip().lower()

        if decision in {"approve", "reject"}:
            break

        print("Please enter 'approve' or 'reject'.")

    # Step 6: Handle rejection.

    if decision == "reject":

        state.approval_status = "rejected"
        state.status = "rejected"

        save_state(state)

        log_event(state, "approval_rejected")

        return False

    # Step 7: Verify the repository again.

    current_diff = get_verified_diff(state)

    current_commit = run_git_command(
        ["rev-parse", "HEAD"],
        cwd=state.repo_path
    ).strip()

    current_branch = run_git_command(
        ["branch", "--show-current"],
        cwd=state.repo_path
    ).strip()

    current_remote = run_git_command(
        ["remote", "get-url", "origin"],
        cwd=state.repo_path
    ).strip()

    if (
        current_diff != diff
        or current_commit != commit
        or current_branch != branch
        or current_remote != origin
        or not is_ready_for_review(state)
    ):
        raise ValueError("Repository changed during review")

    # Step 8: Record the approval.

    state.approval_status = "approved"

    state.approved_diff = diff

    state.approved_commit = commit

    state.approved_target = target

    state.status = "approved"

    save_state(state)

    log_event(state, "approval_granted")

    return True

def resume_approval(
    run_id: str,
    owner: str,
    repo: str,
    issue_number: int,
    base_branch: str
) -> bool:

    state = load_state(run_id)

    return request_approval(
        state=state,
        owner=owner,
        repo=repo,
        issue_number=issue_number,
        base_branch=base_branch
    )

