from typing import Literal
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel

from ..services import run_store, scheduler

router = APIRouter(prefix="/runs")


class Review(BaseModel):
    diff: str = ""


@router.get("")
def list_runs():
    runs = [
        run_store.get_run(path.stem, busy=path.stem in scheduler.active_runs)
        for path in run_store.WEB_RUNS_DIR.glob("*.json")
    ]
    return sorted(runs, key=lambda run: run["created"], reverse=True)


@router.get("/{key}")
def get_run(key: UUID):
    return run_store.get_run(key.hex, busy=key.hex in scheduler.active_runs, details=True)


@router.post("/{key}/{action}")
def update_run(
    key: UUID,
    action: Literal["approve", "reject", "resume", "publish", "pr"],
    body: Review,
    tasks: BackgroundTasks,
):
    return scheduler.schedule(tasks, action, key.hex, diff=body.diff)
