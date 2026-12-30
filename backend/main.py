import re
import subprocess

from backend.agents.agent import run_repair_agent
from backend.integrations import git_client as git, github_client as github
from backend.workflows.approval import request_approval
from backend.workflows.publisher import open_pull_request, publish_approved_changes


def main():
    owner = input("Repository owner: ").strip()
    repo = input("Repository name: ").strip()
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_-][A-Za-z0-9_.-]*", f"{owner}/{repo}"):
        raise ValueError("Invalid GitHub owner or repository name")

    issues = github.get_all_issues(owner, repo)
    print("Open issues:", len(issues))
    for issue in issues:
        print(f"#{issue['number']} {issue['title']}")
    if not issues:
        return

    choice = input("Issue number to repair (Enter to exit): ").strip()
    if not choice:
        return
    if choice not in {str(issue["number"]) for issue in issues}:
        raise ValueError("Choose an open issue number from the list")

    number = int(choice)
    context = github.get_issue_context(owner, repo, number)
    path = git.clone_repository(f"https://github.com/{owner}/{repo}.git")
    print("Local clone:", path)
    base = git.get_current_branch(path)
    branch = git.create_branch(path, number)

    state = run_repair_agent(context, path)
    print("Run status:", state.status)
    print("Baseline tests:", state.baseline_result["status"])
    if state.latest_test_result:
        print("Latest tests:", state.latest_test_result["status"])
    if state.status != "ready_for_review":
        return

    if not request_approval(state, owner, repo, number, base):
        return
    if input(f"Commit and push {branch}? [y/N] ").strip().lower() != "y":
        return

    publish_approved_changes(state)
    if input(f"Open a pull request into {base}? [y/N] ").strip().lower() == "y":
        pull_request = open_pull_request(state)
        print("Pull request:", pull_request["html_url"])


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        raise SystemExit("Cancelled.")
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as error:
        raise SystemExit(f"Run stopped: {error}")
    finally:
        github.session.close()
