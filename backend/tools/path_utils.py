from pathlib import Path, PureWindowsPath

from backend.config import WORKSPACE_DIR

def resolve_repo_path(repo_path: Path, file_path: str) -> Path:

    root = Path(repo_path).resolve()
    workspace = WORKSPACE_DIR.resolve()

    if root.parent != workspace or not root.is_dir():
        raise ValueError("Invalid repoSitory Workspace !!")

    relative = Path(file_path)

    if (
        not file_path
        or relative == Path(".")
        or relative.is_absolute()
        or PureWindowsPath(file_path).drive
        or ".." in relative.parts
        or "\\" in file_path
        or ":" in file_path
    ):
        raise ValueError("Invalid File path")

    current = root

    for part in relative.parts:

        name = part.lower() 

        if name == ".git" or name == ".env" or name.startswith(".env"):
            raise ValueError("Access to protected file denied !!")

        current = current / part

        if current.is_symlink():
            raise ValueError("Symbolic links are not allowed !!")

    target = current.resolve()

    if not target.is_relative_to(root):
        raise ValueError("Access outside repository denied !!! ")

    return target