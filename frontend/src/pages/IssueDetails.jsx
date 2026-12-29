import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Search, ExternalLink, Wrench, ArrowLeft } from "lucide-react";
import { api, message } from "../api";
import Discussion from "../components/Discussion";
import useResource from "../hooks/useResource";

export default function IssueDetails({ url, close }) {
  const { data, error } = useResource(url);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  const [paths, setPaths] = useState("");
  const navigate = useNavigate();
  async function start(mode) {
    setBusy(true);
    try {
      const files =
        mode === "repair"
          ? paths
              .split("\n")
              .map((path) => path.trim())
              .filter(Boolean)
          : [];
      const run = await api.post(url + "/" + mode, { files });
      navigate("/runs/" + run.id);
    } catch (e) {
      setProblem(message(e));
      setBusy(false);
    }
  }
  return (
    <>
      <div className="flex items-center justify-between mb-6">
        <button className="secondary" onClick={close}>
          <ArrowLeft />
          All issues
        </button>
        {data && (
          <a
            className="flex items-center gap-1.5 text-muted hover:underline"
            href={`https://github.com/${data.repository}/issues/${data.issue_number}`}
            target="_blank"
            rel="noreferrer"
          >
            View on GitHub <ExternalLink size={15} />
          </a>
        )}
      </div>
      {!data ? (
        <p>{error || "Loading issue…"}</p>
      ) : (
        <>
          <p>
            {data.repository} · #{data.issue_number}
          </p>
          <h1 className="mb-5">{data.title}</h1>
          <details className="mb-5">
            <summary>
              Editable files · {paths.trim() ? "Manual selection" : "Automatic"}
            </summary>
            <p className="my-2">
              Enter one repository-relative Python path per line or leave blank
              for automatic selection.
            </p>
            <textarea
              className="w-full h-24 p-3 font-mono text-sm"
              aria-label="Editable files"
              placeholder="src/example.py"
              value={paths}
              onChange={(e) => setPaths(e.target.value)}
            />
          </details>
          <div className="flex gap-2 flex-wrap max-sm:[&>button]:grow">
            <button
              className="primary"
              disabled={busy}
              onClick={() => start("repair")}
            >
              <Wrench />
              Start repair
            </button>
            <button
              className="secondary"
              disabled={busy}
              onClick={() => start("analyze")}
            >
              <Search />
              Analyze only
            </button>
          </div>
          {problem && <p role="alert">{problem}</p>}
          <p className="my-5 text-[13px] max-w-prose">
            Both actions share issue details and relevant code with the model.
            Repair edits a local clone and runs tests. Publishing requires approval.
          </p>
          <section className="panel">
            <Discussion issue={data} />
          </section>
        </>
      )}
    </>
  );
}
