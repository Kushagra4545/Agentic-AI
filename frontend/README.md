# IssuePilot workspace

A local React dashboard for one operator. The FastAPI service in `../api` invokes the existing Python agent in a separate process. Run one API worker. It handles one agent operation at a time.

## Start on Windows

Use Node.js 22.12+ and Python 3.12 or 3.13. From the repository root, install dependencies once. Skip the first line if you already have a virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r api/requirements.txt
Set-Location frontend
npm ci
```

In a terminal at the repository root, start the API.

```powershell
.\.venv\Scripts\python.exe -B -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

In a second terminal at the repository root, start Vite.

```powershell
Set-Location frontend
npm run dev
```

Open the local URL printed by Vite. Sign in with the temporary password shown in the API terminal. To keep a password between restarts, set a long, unique `ISSUEPILOT_PASSWORD` in the root `.env`. Signing in replaces the previous session. Sessions expire after eight hours or when the API restarts. Keep both servers on loopback.

## Use the agent

- Enter a GitHub URL or `owner/repository`. Public issue browsing works without credentials. The agent fetches up to 10 pages per query, including pull requests before filtering. Use a repository with fewer than 1,000 results.
- Set `GROQ_API_KEY` in the root `.env` for analysis and repair. The existing `LLM_MODEL` and `LLM_API_URL` settings apply. Restart the API after changing configuration. Keep secrets out of the frontend.
- Set `GITHUB_TOKEN` for private issues and creating pull requests. Git needs its own HTTPS credentials to clone private repositories or push changes, plus a configured author name and email to commit.
- For repairs, start Docker and build the pytest image once from the root with `docker build -t issuepilot-python-test backend/sandbox`. The agent prepares repository dependencies, checks for failing tests and selects editable Python files. You can specify files before starting a repair.
- Only use repositories you trust and have permission to send to the configured model. The agent shares issue text, relevant code and test output with that service.
- Inspect the plan, tests and diff in **Agent runs**. Interrupted repairs with a saved running state can resume. Review, push and pull-request creation require separate actions. A failed push after a successful commit leaves that commit in the local clone.
- Web runs are indexed in `runs/web/`. Checkouts and saved state stay under `workspace/` and `runs/` after sign-out.

## Checks

Run `npm run build` from `frontend/` and `.\.venv\Scripts\python.exe -B -m unittest api.test_app` from the root. The tests use local fixtures.
