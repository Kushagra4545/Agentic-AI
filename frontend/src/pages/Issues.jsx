import { useState } from "react";
import {
  ArrowRight,
  MessageSquare,
  CircleDot,
  RefreshCw,
  CircleCheck,
  Github,
} from "lucide-react";
import Flight from "../components/Flight";
import IssueDetails from "./IssueDetails";
import useResource from "../hooks/useResource";

export default function Issues() {
  const [repo, setRepo] = useState(
    () => localStorage.getItem("repository") || "",
  );
  const [number, select] = useState(null);
  const [state, setState] = useState("open");
  const [search, setSearch] = useState("");
  const [bugs, setBugs] = useState(false);
  const [invalid, setInvalid] = useState(false);
  const url = "/issues/" + repo;
  const { data, error, refresh } = useResource(
    repo ? url + "?state=" + state : null,
  );
  function connect(e) {
    e.preventDefault();
    const value = e.target.repo.value
      .trim()
      .replace(/^https:\/\/github\.com\//i, "")
      .replace(/\/$/, "")
      .replace(/\.git$/, "");
    const valid = /^[a-z0-9-]{1,39}\/[\w-][\w.-]{0,99}$/i.test(value);
    setInvalid(!valid);
    if (!valid) return;
    setRepo(value);
    localStorage.setItem("repository", value);
    setSearch("");
    setBugs(false);
    if (value === repo) refresh();
  }
  if (number)
    return <IssueDetails url={url + "/" + number} close={() => select(null)} />;
  const query = search.toLowerCase();
  const filtered = data?.filter(({ number, title, author, labels }) => {
    if (bugs && !labels.some((label) => label.toLowerCase() === "bug"))
      return false;
    return `#${number} ${title} ${author}`.toLowerCase().includes(query);
  });
  return (
    <div className={repo ? "" : "empty-issues"}>
      {!repo && <Flight />}
      <h1>{repo ? "Issues" : "Open a repository"}</h1>
      {!repo && <p>Enter a GitHub repository to browse its issues.</p>}
      <form onSubmit={connect} className="flex gap-2 mt-6 mb-5 flex-wrap">
        <div className="relative grow basis-56">
          <Github size={17} className="absolute left-3 top-3 text-muted" />
          <input
            aria-label="GitHub repository"
            name="repo"
            defaultValue={repo}
            placeholder="owner/repository or GitHub URL"
            required
            className="pl-10 w-full"
          />
        </div>
        <button className="primary max-sm:grow">
          Load issues <ArrowRight />
        </button>
        {repo && (
          <button
            type="button"
            className="secondary px-3"
            aria-label="Refresh issues"
            onClick={refresh}
          >
            <RefreshCw />
          </button>
        )}
      </form>
      {invalid && (
        <p role="alert">
          Enter an owner and repository, for example pallets/flask.
        </p>
      )}
      {repo && !invalid && (
        <section className="list">
          <div className="py-3 flex gap-3 items-center flex-wrap">
            <select
              aria-label="Issue status"
              value={state}
              onChange={(e) => setState(e.target.value)}
            >
              <option value="open">Open</option>
              <option value="closed">Closed</option>
            </select>
            <label className="flex items-center gap-2 mr-auto">
              <input
                type="checkbox"
                checked={bugs}
                onChange={() => setBugs(!bugs)}
              />
              Bugs only
            </label>
            <input
              className="max-sm:w-full"
              placeholder="Search issues…"
              aria-label="Search issues"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          {filtered?.map((issue) => (
            <button
              className="row w-full text-left"
              key={issue.number}
              onClick={() => select(issue.number)}
            >
              {state === "open" ? (
                <CircleDot size={17} className="text-open self-start mt-0.5" />
              ) : (
                <CircleCheck size={17} className="text-closed self-start mt-0.5" />
              )}
              <div className="grow min-w-0">
                <strong>{issue.title}</strong>
                <p>
                  #{issue.number} · {issue.author} ·{" "}
                  {new Date(issue.updated).toLocaleDateString()}
                </p>
                {issue.labels.map((label) => (
                  <span className="tag mr-1 mt-2" key={label}>
                    {label}
                  </span>
                ))}
              </div>
              <span className="flex gap-1.5 items-center text-muted text-xs">
                <MessageSquare size={14} /> {issue.comments}
              </span>
            </button>
          ))}
          {!filtered?.length && (
            <p className="row">
              {error || (data ? "No matching issues." : "Loading issues…")}
            </p>
          )}
        </section>
      )}
    </div>
  );
}
