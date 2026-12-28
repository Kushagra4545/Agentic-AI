# Agentic AI

Agentic AI is a Python project for investigating GitHub issues and preparing fixes for human review. The current command-line interface lists open issues. The repair, testing, and publishing workflows are available as separate backend modules.

## List open issues

From the project root, run these commands in PowerShell with Python 3.12 installed. The dependency file `requirement.txt` is currently empty, so install the two packages directly.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install requests python-dotenv
.\.venv\Scripts\python.exe -m backend.main
```

Enter the repository owner and name separately. For example, for `https://github.com/octocat/Hello-World`, enter `octocat` and then `Hello-World`.

The CLI prints the total number of open issues followed by each issue's number and title. It excludes pull requests. If GitHub returns more than 10 pages of 100 items each, the client raises `Pagination Limit Reached`. Pull requests count toward this limit because filtering happens after pagination.

## Configuration

Public issue listings work without a token. For a private repository, set `GITHUB_TOKEN` to a token with access to that repository. The backend reads environment variables from the shell or a Git-ignored `.env` file in the project root.

| Variable | Purpose | Default |
| --- | --- | --- |
| `GITHUB_TOKEN` | Authenticates GitHub API requests | Unauthenticated |
| `GROQ_API_KEY` | Authenticates model requests for the repair agent | Unset |
| `LLM_MODEL` | Selects the repair agent's model | `openai/gpt-oss-20b` |
| `LLM_API_URL` | Sets the chat completions endpoint | `https://api.groq.com/openai/v1/chat/completions` |

## Repair workflow

Running `python -m backend.main` stops after listing issues. It does not edit files, push branches, or open pull requests.

The backend separates repair and publication into three stages.

1. **Investigate and test.** The [agent](backend/agents/agent.py) records baseline test results, generates a repair plan, edits files, and checks the results. It can retry failed changes or restore a checkpoint.
2. **Review.** The [approval workflow](backend/workflows/approval.py) displays the issue, repair plan, modified files, test results, diff, and target branches. The reviewer enters `approve` or `reject`.
3. **Publish.** The [publisher](backend/workflows/publisher.py) verifies the approved changes and repository, commits the changes, and pushes a new repair branch. A separate step checks the remote branches before opening a pull request.

### Test sandbox

The repair workflow uses Git and Docker. Build the local test image from the project root before running sandbox tests.

```powershell
docker build -t issuepilot-python-test backend/sandbox
```

The [test runner](backend/sandbox/executor.py) runs pytest against a read-only repository under `workspace/` with networking disabled and a default timeout of 120 seconds. The [image](backend/sandbox/Dockerfile) includes Python 3.12 and pytest. Projects with additional dependencies need those packages in the image.

Local repository checkouts live in `workspace/`. The backend saves run state and logs under `runs/`. Git ignores both directories.
