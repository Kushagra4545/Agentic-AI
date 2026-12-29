import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

from fastapi import HTTPException
from fastapi.testclient import TestClient

from .main import app
from .routes import auth, issues
from .services import run_store, scheduler
from .services.agent_state import WebState


class WorkspaceTest(unittest.TestCase):
    def test_access_and_review(self):
        with (
            TemporaryDirectory() as directory,
            patch.object(run_store, "RUNS_DIR", Path(directory)),
            patch.object(run_store, "WEB_RUNS_DIR", Path(directory)),
            patch.object(auth, "password", "testing"),
            patch.object(scheduler, "run_worker") as worker_task,
        ):
            client = TestClient(app, base_url="http://localhost")
            self.assertEqual(client.get("/api/runs").status_code, 401)
            self.assertEqual(client.post("/api/login", json={"password": "testing"}).status_code, 403)
            client.headers["X-IssuePilot"] = "1"
            long_password = "x" * 513
            response = client.post("/api/login", json={"password": long_password})
            self.assertEqual(response.status_code, 401)
            self.assertNotIn(long_password, response.text)
            self.assertEqual(client.post("/api/login", json={"password": "wrong"}).status_code, 401)
            self.assertEqual(client.post("/api/login", json={"password": "testing"}).status_code, 200)
            key = uuid4().hex
            run_store.write_json(run_store.WEB_RUNS_DIR / f"{key}.json", {
                "id": key, "status": "starting", "created": ""
            })
            folder = run_store.RUNS_DIR / key
            folder.mkdir()
            run_store.write_json(folder / "state.json", {
                "state": {"status": "ready_for_review"}, "working_diff": "reviewed"
            })
            url = f"/api/runs/{key}/"
            self.assertEqual(client.post(url + "publish", json={}).status_code, 409)
            self.assertEqual(client.post(url + "approve", json={"diff": "stale"}).status_code, 409)
            worker_task.assert_not_called()
            self.assertEqual(client.post(url + "approve", json={"diff": "reviewed"}).status_code, 200)
            worker_task.assert_called_once_with(key, "approve")
            scheduler.active_runs.discard(key)
            client.post("/api/logout")
            self.assertEqual(client.get("/api/runs").status_code, 401)

    def test_state_constructor(self):
        state = WebState(issue_context={}, repo_path=Path("."), editable_files=set())
        self.assertEqual(state.metrics["llm_calls"], 0)
        self.assertEqual(WebState(**vars(state)).run_id, state.run_id)

    def test_issue_without_author(self):
        issue = dict(number=1, title="Example", user=None, labels=[], comments=0, updated_at="")
        with patch.object(issues.github, "get_all_issues", return_value=[issue]):
            self.assertEqual(issues.list_issues("owner", "repo")[0]["author"], "Unknown")

    def test_invalid_files_do_not_start_repair(self):
        with patch.object(issues, "GROQ_API_KEY", "test"), patch.object(issues, "schedule") as schedule:
            for path in ("../bad.py", "/tmp/bad.py", "C:/bad.py", "tests/example.py"):
                with self.subTest(path=path), self.assertRaises(HTTPException) as error:
                    issues.start_run("owner", "repo", 1, "repair", None, issues.RunOptions(files=[path]))
                self.assertEqual(error.exception.status_code, 400)
            schedule.assert_not_called()
