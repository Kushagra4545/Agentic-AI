import re
import subprocess

from tempfile import TemporaryDirectory
from pathlib import Path
from uuid import uuid4

from backend.config import BASE_TEST_IMAGE

from backend.tools.path_utils import resolve_repo_path
from backend.tools.file_tools import _read_text

def get_requirements(repo_path: Path) -> list[str]:

    path = resolve_repo_path(
        repo_path,
        "requirements.txt"
    )

    if not path.exists():
        return []

    content = _read_text(path)

    requirements = []

    for line in content.splitlines():

        line = line.split('#', 1)[0].strip()

        if line:
            requirements.append(line)

    return requirements


def validate_requirements(requirements: list[str]):

    pattern = (
        r"[A-Za-z0-9][A-Za-z0-9_.-]*"
        r"(?:(?:==|>=|<=|~=|!=|>|<)"
        r"[A-Za-z0-9.*+!_-]+)?"
    )

    for requirement in requirements:

        if not re.fullmatch(pattern, requirement):

            raise ValueError(
                f"Unsupported requirement: {requirement}"
            )

def get_image_id(image_name: str) -> str:

    result = subprocess.run(
        [
            "docker",
            "image",
            "inspect",
            "--format",
            "{{.Id}}",
            image_name
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=30
    )

    return result.stdout.strip()

def prepare_test_image(repo_path: Path) -> str:

    requirements = get_requirements(repo_path)

    if not requirements:

        return get_image_id(BASE_TEST_IMAGE)

    validate_requirements(requirements)

    image_name = f"agentic-test-{uuid4().hex}"

    dockerfile = f"""
FROM {BASE_TEST_IMAGE}

USER root

COPY requirements.txt /tmp/requirements.txt

RUN python -m pip --isolated install \
    --no-cache-dir \
    --only-binary=:all: \
    --target /opt/agent-deps \
    -r /tmp/requirements.txt

ENV PYTHONPATH=/opt/agent-deps

USER 10001:10001
"""

    with TemporaryDirectory() as directory:

        build_path = Path(directory)

        (build_path / "requirements.txt").write_text(
            "\n".join(requirements),
            encoding="utf-8"
        )

        (build_path / "Dockerfile").write_text(
            dockerfile,
            encoding="utf-8"
        )

        subprocess.run(
            [
                "docker",
                "build",
                "--pull=false",
                "-t",
                image_name,
                str(build_path)
            ],
            check=True,
            timeout=300
        )

    return get_image_id(image_name)

