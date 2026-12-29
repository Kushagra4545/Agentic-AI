import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, GitPullRequest } from "lucide-react";
import { api, message } from "../api";
import Discussion from "../components/Discussion";
import RunStatus from "../components/RunStatus";
import useResource from "../hooks/useResource";

function Tests({ title, result }) {
  if (!result) return null;
  return (
    <details className="panel p-5">
      <summary>
        {title} · {result.status} · {result.duration.toFixed(1)}s
      </summary>
      <pre>
        {result.stdout}
        {result.stderr}
      </pre>
    </details>
  );
}

const actions = {
  running: { resume: "Resume repair" },
  ready_for_review: { approve: "Approve changes", reject: "Reject" },
  approved: { publish: "Commit and push branch" },
  pushed: { pr: "Open pull request" },
};

export default function RunDetails() {
  const { id } = useParams();
  const url = "/runs/" + id;
  const { data: run, error, refresh } = useResource(url, true);
  const [pending, setPending] = useState(false);
  const [problem, setProblem] = useState("");
  async function perform(action, label) {
    if (
      !window.confirm(
        label + " for " + run.repository + " #" + run.number + "?",
      )
    )
      return;
    setPending(true);
    setProblem("");
    try {
      await api.post(
        url + "/" + action,
        action === "approve" ? { diff: run.diff } : {},
      );
      refresh();
    } catch (e) {
      setProblem(message(e));
    } finally {
      setPending(false);
    }
  }
  if (!run) return <p>{error || "Loading run…"}</p>;
  return (
    <div className="grid gap-5 min-w-0">
      <div className="flex flex-wrap gap-2 items-center justify-between">
        <Link to="/runs" className="secondary">
          <ArrowLeft />
          Agent runs
        </Link>
        <RunStatus run={run} />
      </div>
      <div>
        <p>
          {run.repository} #{run.number} · {run.mode}
        </p>
        <h1>
          {run.title ||
            (run.busy ? "Preparing workspace…" : "Issue #" + run.number)}
        </h1>
        {run.branch && (
          <p>
            {run.branch} → {run.base}
          </p>
        )}
      </div>
      {(problem || run.error) && <p role="alert">{problem || run.error}</p>}
      {run.busy && (
        <p>
          Agent task in progress. You can leave this page and return to Agent
          runs.
        </p>
      )}
      {run.pull_request_url && (
        <a
          target="_blank"
          rel="noreferrer"
          className="primary justify-self-start"
          href={run.pull_request_url}
        >
          <GitPullRequest />
          View pull request #{run.pull_request_number}
        </a>
      )}
      {run.issue_context && (
        <details className="panel">
          <summary className="p-5">Original issue and discussion</summary>
          <Discussion issue={run.issue_context} />
        </details>
      )}
      {run.response && (
        <section className="panel p-5">
          <h3>Analysis</h3>
          <p className="whitespace-pre-wrap mt-3">{run.response}</p>
        </section>
      )}
      {run.metrics && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 border-y border-line py-4">
          {Object.entries({
            "Agent steps": run.steps,
            "Tool calls": run.total_tool_calls,
            "Test runs": run.test_runs,
            "Model tokens": run.metrics.total_tokens,
          }).map(([name, value]) => (
            <section key={name}>
              <p>{name}</p>
              <strong className="text-lg tabular-nums">{value}</strong>
            </section>
          ))}
        </div>
      )}
      {run.repair_plan && (
        <section className="panel p-5">
          <h3>Repair plan</h3>
          <p className="whitespace-pre-wrap mt-3">{run.repair_plan}</p>
        </section>
      )}
      <Tests title="Baseline tests" result={run.baseline_result} />
      <Tests title="Latest tests" result={run.latest_test_result} />
      {run.diff && (
        <section className="panel p-5">
          <h3>Changes</h3>
          <p>{run.modified_files.join(", ")}</p>
          <pre>
            {run.diff.split("\n").map((line, i) => (
              <div
                key={i}
                className={
                  line.startsWith("+")
                    ? "text-emerald-300"
                    : line.startsWith("-")
                      ? "text-rose-300"
                      : ""
                }
              >
                {line || " "}
              </div>
            ))}
          </pre>
        </section>
      )}
      {!run.busy && (
        <div className="flex gap-3 flex-wrap">
          {Object.entries(actions[run.status] || {}).map(([action, label]) => (
            <button
              key={action}
              className={action === "reject" ? "secondary" : "primary"}
              disabled={pending}
              onClick={() => perform(action, label)}
            >
              {label}
            </button>
          ))}
        </div>
      )}
      <details className="panel p-5">
        <summary>Run details and activity</summary>
        <p className="my-3">Run {id}</p>
        {run.editable_files && (
          <p>Editable files · {run.editable_files.join(", ") || "None"}</p>
        )}
        {run.published_commit && <p>Commit · {run.published_commit}</p>}
        {run.tools?.length > 0 && <p>Tools · {run.tools.join(" → ")}</p>}
        {run.events?.map((event, i) => (
          <p key={i}>
            {new Date(event.timestamp).toLocaleTimeString()} ·{" "}
            {event.event.replaceAll("_", " ")}
          </p>
        ))}
      </details>
    </div>
  );
}
