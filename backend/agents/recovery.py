import hashlib

from backend.agents.state import Checkpoint, AgentState
from backend.tools.path_utils import resolve_repo_path

from backend.tools.file_tools import (
    write_file,
    MAX_FILE_BYTES
)

def get_diff_fingerprint(diff: str) -> str:
    return hashlib.sha256(
        diff.encode("utf-8")
    ).hexdigest()

def summarize_test_result(result: dict) -> dict:

    output ="\n".join(
        str(result.get(key) or "")
        for key in ("stdout", "stderr", "output")
    ) 

    lines = output.splitlines()

    important_lines = []

    for line in lines:
        stripped = line.strip()

        if(
            stripped.startswith(("FAILED", "ERROR", "E"))
            or "Error" in stripped
            or "Exception" in stripped
        ):
            important_lines.append(stripped)


    return {
        "status": result.get("status"),
        "failure_details": "\n".join(important_lines[-30:])[-4000:],
        "output_tail": "\n".join(lines[-40:])[-4000:]
    }

def create_checkpoint(state: AgentState, diff: str) -> Checkpoint:

    files = {}

    for file_path in sorted(state.editable_files):

        path = resolve_repo_path(
            state.repo_path,
            file_path
        )

        with path.open("rb") as file:
            data = file.read(MAX_FILE_BYTES + 1)

        if len(data) > MAX_FILE_BYTES:
            raise ValueError("Files too large for checkpoint")

        files[file_path] = data.decode("utf-8")


    return Checkpoint(
        files = files,
        diff=diff
    )

def restore_checkpoint(state: AgentState, checkpoint: Checkpoint):

    if set(checkpoint.files) != state.editable_files:
        raise ValueError("Invalid checkpoint files")

    state.invalidate_tests()

    for file_path, content in checkpoint.files.items():
        write_file(
            state.repo_path,
            file_path,
            content
        )

    state.rollback_count += 1

