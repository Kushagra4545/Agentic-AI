from pathlib import PurePosixPath
from typing import Annotated, Literal

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field

from backend.config import GROQ_API_KEY
from backend.integrations import github_client as github
from backend.tools.file_selector import is_editable_source
from ..services.scheduler import schedule

router = APIRouter(prefix="/issues")

Owner = Annotated[str, Field(pattern=r"^[a-zA-Z0-9-]+$", max_length=39)]
Repo = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-][a-zA-Z0-9_.-]*$", max_length=100)]
Number = Annotated[int, Field(gt=0)]


@router.get("/{owner}/{repo}")
def list_issues(owner: Owner, repo: Repo, state: Literal["open", "closed"] = "open"):
    return [
        {
            "number": item["number"],
            "title": item["title"],
            "author": (item.get("user") or {}).get("login") or "Unknown",
            "labels": [label["name"] for label in item["labels"]],
            "comments": item["comments"],
            "updated": item["updated_at"],
        }
        for item in github.get_all_issues(owner, repo, state)
    ]


@router.get("/{owner}/{repo}/{number}")
def get_issue(owner: Owner, repo: Repo, number: Number):
    try:
        return github.get_issue_context(owner, repo, number)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


class RunOptions(BaseModel):
    files: list[str] = Field(default_factory=list, max_length=100)


@router.post("/{owner}/{repo}/{number}/{mode}")
def start_run(
    owner: Owner,
    repo: Repo,
    number: Number,
    mode: Literal["repair", "analyze"],
    tasks: BackgroundTasks,
    options: RunOptions,
):
    if not GROQ_API_KEY:
        raise HTTPException(409, "Configure GROQ_API_KEY and restart the API first.")
    for path in options.files:
        relative = PurePosixPath(path)
        if (
            relative.is_absolute()
            or ".." in relative.parts
            or str(relative) != path
            or "\\" in path
            or ":" in path
            or "\0" in path
        ):
            raise HTTPException(400, "Use repository-relative file paths with forward slashes.")
        if not is_editable_source(path):
            raise HTTPException(400, "Select Python source files outside protected directories and tests.")
    return schedule(tasks, mode, repository=f"{owner}/{repo}", number=number, files=options.files)
