"""Run one operation in a private process so CLI bindings stay local."""
import subprocess
import sys

import requests

from backend.agents import agent
from backend.agents.recovery import get_diff_fingerprint
from backend.integrations import github_client as github, git_client as git
from backend.storage import state_store
from backend.workflows import approval, publisher
from .services.agent_state import WebState, load_pushed, save_published
from .services.run_store import WEB_RUNS_DIR, read_json, write_json


def execute(job, action):
    key = job["id"]
    owner, repo = job["repository"].split("/")
    number = job["number"]
    state_store.AgentState = WebState
    agent.AgentState = lambda **fields: WebState(run_id=key, **fields)
    publisher.save_state = save_published

    if action in ("analyze", "repair"):
        context = github.get_issue_context(owner, repo, number)
        path = git.clone_repository(f"https://github.com/{owner}/{repo}.git")
        job.update(title=context["title"], base=git.get_current_branch(path))
        if action == "repair":
            job["branch"] = git.create_branch(path, number)
        write_json(WEB_RUNS_DIR / f"{key}.json", job)

        if action == "analyze":
            job.update(agent.run_agent(context, path))
        else:
            files = set(job["files"]) if job.get("files") else None
            agent.run_repair_agent(context, path, editable_files=files)
    elif action == "resume":
        agent.resume_repair_agent(key)
    elif action in ("approve", "reject"):
        def check_target(state, diff, target):
            if target["head"] != job["branch"]:
                raise ValueError("Branch changed since review")
            if action == "approve" and get_diff_fingerprint(diff) != job.get("review_fingerprint"):
                raise ValueError("Changes no longer match the reviewed diff. Review the run again.")

        approval.input = lambda prompt: action
        approval.display_review = check_target
        approval.resume_approval(key, owner, repo, number, job["base"])
    elif action == "publish":
        publisher.publish_approved_changes(state_store.load_state(key))
    elif action == "pr":
        publisher.open_pull_request(load_pushed(key))


def main(key, action):
    path = WEB_RUNS_DIR / f"{key}.json"
    job = read_json(path)
    try:
        execute(job, action)
    except subprocess.CalledProcessError as exc:
        job["error"] = f"{exc.cmd[0]} {exc.cmd[1]} failed (exit {exc.returncode}). Check the local tool and credentials."
    except requests.RequestException as exc:
        status = exc.response.status_code if exc.response is not None else "connection error"
        job["error"] = f"External API request failed ({status}). Check GitHub and model access."
    except (ValueError, PermissionError, FileNotFoundError, RuntimeError) as exc:
        job["error"] = str(exc)
    except Exception as exc:
        job["error"] = f"{type(exc).__name__} during {action}."
    if job.get("error"):
        job["status"] = "failed"
    write_json(path, job)


if __name__ == "__main__":
    main(*sys.argv[1:])
