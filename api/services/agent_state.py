from dataclasses import asdict, dataclass
from pathlib import Path

from backend.agents.state import AgentState
from backend.config import RUNS_DIR, WORKSPACE_DIR
from backend.storage import state_store
from .run_store import read_json, write_json


@dataclass
class WebState(AgentState):
    """Generate the full dataclass constructor omitted by the CLI state class."""


def save_published(state):
    # The CLI writer requires HEAD to equal the pre-commit SHA even after commit.
    diff = state_store.get_state_diff(state)
    data = asdict(state)
    data["repo_path"] = str(state.repo_path)
    data["editable_files"] = sorted(state.editable_files)
    write_json(
        RUNS_DIR / state.run_id / "state.json",
        {"version": 1, "working_diff": diff, "state": data},
    )


def load_pushed(key):
    snapshot = read_json(RUNS_DIR / key / "state.json")
    data = snapshot["state"]
    data["repo_path"] = Path(data["repo_path"]).resolve()
    if data["run_id"] != key or data["repo_path"].parent != WORKSPACE_DIR.resolve():
        raise ValueError("Invalid run workspace")
    data["editable_files"] = set(data["editable_files"])
    state = WebState(**data)
    if state_store.get_state_diff(state) != snapshot["working_diff"]:
        raise ValueError("Published changes differ from review")
    return state
