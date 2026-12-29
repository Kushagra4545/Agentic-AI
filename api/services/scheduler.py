import os
import subprocess
import sys
from datetime import datetime, timezone
from threading import Lock
from uuid import uuid4

from fastapi import HTTPException

from backend.agents.recovery import get_diff_fingerprint
from backend.config import BASE_DIR
from . import run_store

lock = Lock()
active_runs = set()
ALLOWED_ACTIONS = {
    "running": {"resume"},
    "ready_for_review": {"approve", "reject"},
    "approved": {"publish"},
    "pushed": {"pr"},
}


def run_worker(key, action):
    try:
        subprocess.run(
            [sys.executable, "-B", "-m", "api.worker", key, action],
            cwd=BASE_DIR, check=True, stdin=subprocess.DEVNULL,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "PYTHONUTF8": "1"}
        )
    except (OSError, subprocess.CalledProcessError):
        path = run_store.WEB_RUNS_DIR / f"{key}.json"
        job = run_store.read_json(path)
        job["error"] = "Worker stopped unexpectedly. Check the API terminal."
        run_store.write_json(path, job)
    finally:
        with lock:
            active_runs.discard(key)


def schedule(tasks, action, key=None, **values):
    with lock:
        if active_runs:
            raise HTTPException(409, "Wait for the current agent task to finish.")
        if key:
            record, snapshot = run_store.read_run(key)
            status = snapshot.get("state", record)["status"]
            if action not in ALLOWED_ACTIONS.get(status, ()):
                raise HTTPException(409, "This action is unavailable for the current run.")
            if action == "approve":
                if values["diff"] != snapshot.get("working_diff"):
                    raise HTTPException(409, "Changes differ from the review. Refresh the run.")
                record["review_fingerprint"] = get_diff_fingerprint(values["diff"])
            record.pop("error", None)
        else:
            key = uuid4().hex
            record = {
                "id": key,
                "created": datetime.now(timezone.utc).isoformat(),
                "status": "starting",
                "mode": action,
                **values,
            }
        record["action"] = action
        run_store.write_json(run_store.WEB_RUNS_DIR / f"{key}.json", record)
        active_runs.add(key)
        tasks.add_task(run_worker, key, action)
        return {"id": key}
