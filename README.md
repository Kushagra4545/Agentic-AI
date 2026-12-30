# IssuePilot

IssuePilot is a local dashboard for investigating GitHub issues and preparing fixes for Python repositories. Browse open and closed issues, ask the agent to analyze a problem, or start a repair in a local clone. You review the tested diff before deciding whether to push a branch and open a pull request.

## Start the dashboard

Use Python 3.12 or 3.13 and Node.js 22.12+ with npm. Run the PowerShell commands below from the repository root. You can browse public issues without API keys.

Install the dependencies once. Skip the first command if you already have a virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r api/requirements.txt
npm.cmd --prefix frontend ci
```

Start the FastAPI server in one terminal.

```powershell
.\.venv\Scripts\python.exe -B -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Start the React dashboard in a second terminal.

```powershell
npm.cmd --prefix frontend run dev
```

Open the local URL printed by Vite and sign in with the temporary password printed in the API terminal. Enter a GitHub repository URL or `owner/repository`, then select an issue to read its description and discussion.

Keep both servers on loopback. Vite forwards `/api` requests to port 8000. Run a single API worker. It starts agent operations automatically and handles one at a time. Signing in replaces the previous session. Sessions expire after eight hours or when the API restarts.

## Configuration

Set environment variables in your shell or in a Git-ignored `.env` file at the repository root. Restart the API after changes. Keep credentials out of the frontend.

| Variable | When to set it | Default |
| --- | --- | --- |
| `ISSUEPILOT_PASSWORD` | Use a persistent workspace password | Generated at API startup |
| `GITHUB_TOKEN` | Read private issues or create pull requests | Unauthenticated GitHub API requests |
| `GROQ_API_KEY` | Analyze issues or run repairs | Unset |
| `LLM_MODEL` | Change the agent's model | `openai/gpt-oss-20b` |
| `LLM_API_URL` | Change the chat completions endpoint | `https://api.groq.com/openai/v1/chat/completions` |

Install Git for analysis and repair. Configure Git's HTTPS credentials for private clones and pushes, and set your Git author name and email before committing. The GitHub API token and Git credentials are configured separately.

The agent can send issue text, source code, and test output to the configured model provider. Only run it on trusted repositories you have permission to share.

## Analyze or repair an issue

Choose **Analyze only** to investigate an issue without editing files or running tests.

For **Start repair**, start Docker and build the pytest image once.

```powershell
docker build -t issuepilot-python-test backend/sandbox
```

1. Leave **Editable files** blank for automatic selection, or enter one repository-relative Python path per line, such as `src/parser.py`. Use forward slashes. Tests and protected directories are excluded.
2. Select **Start repair**. The agent creates a local branch and runs the baseline tests. If the baseline does not report a failure, the run stops before editing.
3. Open **Agent runs** to inspect the plan, test results, and diff. A repair is ready for review only when tests pass and the current diff matches the nonempty diff that was tested. Interrupted repairs with a saved running state can resume.
4. Choose **Reject** or **Approve changes**. Approval leaves the changes local. Select **Commit and push branch** to publish the branch, then **Open pull request** to create the PR.

The [sandbox](backend/sandbox/executor.py) runs pytest with networking disabled, a read-only checkout, and a default timeout of 120 seconds. Before testing, the [image builder](backend/sandbox/dependencies.py) can install wheels from the target repository's root `requirements.txt`. It accepts package names with at most one version constraint per line.

Local clones stay in `workspace/`. Run state and logs stay in `runs/`, with dashboard records in `runs/web/`. Both directories are Git-ignored and persist after sign-out.

## Run the repair agent from the CLI

To use only the CLI, install `requests` and `python-dotenv` in your virtual environment. The dashboard setup already includes both.

```powershell
.\.venv\Scripts\python.exe -m backend.main
```

Enter the owner and repository name separately. Press Enter at the issue prompt to exit, or enter an open issue number to run a repair. Repairs use the same Git, Docker image, and model settings as the dashboard. You can leave both web servers off.

If the repair passes verification, inspect the diff and type `approve` or `reject`. Approval keeps the changes local. Enter `y` at the next prompt to commit and push the branch, then `y` again to create a pull request. Press Enter at either prompt to stop.

Both interfaces fetch up to 10 pages of 100 results per query. Pull requests count toward this limit before filtering.

## Verify the installation

Run the API tests and build the frontend from the repository root.

```powershell
.\.venv\Scripts\python.exe -B -m unittest api.test_app
npm.cmd --prefix frontend run build
```
