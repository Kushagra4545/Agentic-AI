import json
import os

from pathlib import Path
from uuid import UUID
from dataclasses import asdict

from backend.config import RUNS_DIR, WORKSPACE_DIR

from backend.agents.state import AgentState, Checkpoint

from backend.tools.registry import get_verified_diff

from backend.integrations.git_client import run_git_command

def get_run_dir(run_id: str) -> Path:

    if UUID(run_id).hex != run_id:
        raise ValueError("Invalid run ID")

    path = RUNS_DIR / run_id

    path.mkdir(
        parents=True,
        exist_ok=True
    )

    return path


def save_state(state: AgentState):

    run_dir = get_run_dir(state.run_id)

    state_path = run_dir / "state.json"

    temp_path = run_dir / "state.tmp"

    current_commit = run_git_command(
        ["rev-parse", "HEAD"],
        cwd=state.repo_path
    ).strip()

    if current_commit != state.base_commit:
        raise ValueError("Base commit has changed")

    working_diff = get_state_diff(state)

    data = asdict(state)

    data["repo_path"] = str(state.repo_path)

    data["editable_files"] = sorted(
        state.editable_files
    )

    payload = {
        "version": 1,
        "working_diff": working_diff,
        "state": data
    }

    with temp_path.open("w", encoding="utf-8") as file:

        json.dump(
            payload,
            file,
            indent=4
        )

        file.flush()
        os.fsync(file.fileno())

    os.replace(temp_path, state_path)

def load_state(run_id: str) -> AgentState:

    state_path = get_run_dir(run_id) / "state.json"

    with state_path.open("r", encoding="utf-8") as file:

        payload = json.load(file)

    if payload["version"] != 1:
        raise ValueError("Unsupported state version")

    data = payload["state"]

    if data["run_id"] != run_id:
        raise ValueError("Run ID mismatch")

    data["repo_path"] = Path(
        data["repo_path"]
    ).resolve()

    if (
        data["repo_path"].parent != WORKSPACE_DIR.resolve()
        or not data["repo_path"].is_dir()
    ):
        raise ValueError("Invalid repository workspace")

    data["editable_files"] = set(
        data["editable_files"]
    )

    for key in (
        "baseline_checkpoint",
        "last_tested_checkpoint"
    ):

        if data.get(key) is not None:

            data[key] = Checkpoint(**data[key])

    state = AgentState(**data)

    current_commit = run_git_command(
        ["rev-parse", "HEAD"],
        cwd=state.repo_path
    ).strip()

    if current_commit != state.base_commit:
        raise ValueError("Repository base commit has changed")

    if get_state_diff(state) != payload["working_diff"]:

        raise ValueError(
            "Repository differs from saved execution state"
        )

    return state

def get_state_diff(state: AgentState) -> str:

    current_commit = run_git_command(
        ["rev-parse", "HEAD"],
        cwd = state.repo_path
    ).strip()

    if state.published_commit is None:

        if current_commit != state.base_commit:
            raise ValueError("Base Commit has changes")

        return get_verified_diff(state)

    if current_commit != state.published_commit:
        raise ValueError("Published commmit has changed !!")

    status = run_git_command(
        ["status", "--porcelain", "--untracked-files=all"],
        cwd = state.repo_path
    )

    if status.strip():
        raise ValueError("unexpected wroking directory changes ")

    diff = run_git_command(
        [
            "diff",
            "--no-ext-diff",
            "--no-textconv",
            state.base_commit,
            state.published_commit,
            "--"
        ],
        cwd = state.repo_path
    )

    if diff != state.approved_diff:
        raise ValueError("Committed changes differ from approval")

    return diff