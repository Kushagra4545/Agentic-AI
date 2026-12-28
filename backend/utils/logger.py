import json

from datetime import datetime, timezone

from backend.agents.state import AgentState
from backend.storage.state_store import get_run_dir


def log_event(
    state: AgentState,
    event: str,
    **details
):

    log_path = get_run_dir(
        state.run_id
    ) / "events.jsonl"

    entry = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "run_id": state.run_id,
        "step": state.steps,
        "event": event,
        **details
    }

    with log_path.open(
        "a",
        encoding="utf-8"
    ) as file:

        file.write(json.dumps(entry) + "\n")