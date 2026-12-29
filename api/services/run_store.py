import json

from fastapi import HTTPException

from backend.config import RUNS_DIR

WEB_RUNS_DIR = RUNS_DIR / "web"
WEB_RUNS_DIR.mkdir(exist_ok=True)


def write_json(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data), encoding="utf-8")
    temp.replace(path)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_run(key):
    path = WEB_RUNS_DIR / f"{key}.json"
    if not path.exists():
        raise HTTPException(404, "Run not found")
    snapshot = RUNS_DIR / key / "state.json"
    return read_json(path), read_json(snapshot) if snapshot.exists() else {}


def get_run(key, *, busy, details=False):
    job, snapshot = read_run(key)
    job["busy"] = busy
    if snapshot:
        state = snapshot["state"]
        for name in ("status", "steps", "total_tool_calls", "pull_request_url", "pull_request_number"):
            job[name] = state[name]
        if details:
            for name in ("repair_plan", "baseline_result", "latest_test_result", "metrics",
                         "editable_files", "modified_files", "published_commit", "test_image",
                         "rollback_count", "test_runs", "approval_status", "issue_context"):
                job[name] = state[name]
            job["diff"] = snapshot["working_diff"]
            job["tools"] = [
                call["function"]["name"] for message in state["messages"]
                for call in message.get("tool_calls") or []
            ]
    events = RUNS_DIR / key / "events.jsonl"
    if details and events.exists():
        lines = events.read_text(encoding="utf-8").splitlines()
        job["events"] = [json.loads(line) for line in lines if line.endswith("}")]
    if not job["busy"] and job["status"] == "starting":
        job["status"] = "interrupted"
    return job
