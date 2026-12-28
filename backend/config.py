import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_API_URL = "https://api.github.com"

WORKSPACE_DIR = BASE_DIR / "workspace"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

LLM_API_URL = os.getenv(
    "LLM_API_URL",
    "https://api.groq.com/openai/v1/chat/completions"
)

RUNS_DIR = WORKSPACE_DIR.parent / "runs"

RUNS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

BASE_TEST_IMAGE = "issuepilot-python-test"