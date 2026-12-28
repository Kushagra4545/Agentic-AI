from dataclasses import dataclass, field
from pathlib import Path

from uuid import uuid4

@dataclass
class Checkpoint:

    files: dict[str, str]
    diff: str

@dataclass
class AgentState:

    issue_context: dict
    repo_path: Path
    editable_files: set[str]

    messages: list[dict] = field(default_factory=list)

    baseline_result: dict | None = None
    latest_test_result: dict | None = None
    tested_diff: str | None = None

    modified_files: list[str] = field(default_factory=list)

    steps: int = 0
    edit_attempts: int = 0
    test_runs: int = 0

    status: str = "initialized"
    repair_plan: str = ""

    failed_attempts: dict[str, str] = field(
            default_factory=dict
        )
    
    baseline_checkpoint: Checkpoint | None = None

    last_tested_checkpoint: Checkpoint | None = None

    rollback_count: int = 0

    run_id: str = field(
        default_factory= lambda: uuid4().hex
    )

    base_commit: str = ""

    total_tool_calls: int = 0

    metrics: dict = field(
        default_factory=lambda: {
            "llm_calls": 0,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "usage_missing": 0,
            "llm_seconds": 0.0,
            "tool_seconds": 0.0
        }
    )

    approval_status: str = "pending"

    approved_diff: str | None = None

    approved_commit: str | None = None

    approved_target: dict | None = None

    published_commit: str | None = None

    pull_request_url: str | None = None

    pull_request_number: int | None = None

    test_image: str | None = None

    def invalidate_tests(self):

        self.latest_test_result = None
        self.tested_diff = None

    def __init__(self, issue_context, repo_path):
        self.issue_context = issue_context
        self.repo_path = repo_path
        self.messages = []
        self.steps = 0

