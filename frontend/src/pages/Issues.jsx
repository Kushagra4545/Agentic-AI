import { useState } from "react";
import {
  ArrowRight,
  MessageSquare,
  CircleDot,
  RefreshCw,
  GitBranch,
  ChevronRight,
  BookOpen,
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
    <>
      <h1>Issues</h1>
      <p>Choose a GitHub issue to investigate or repair.</p>
      {!repo && (
        <section className="welcome sky mt-7">
          <Flight />
          <div className="relative">
            <GitBranch size={27} />
            <h2>Connect your repository</h2>
            <p>
              Enter a GitHub repository below to bring its issues into your
              workspace.
            </p>
          </div>
        </section>
      )}
      <form
        onSubmit={connect}
        className="flex items-center gap-2 my-6 flex-wrap"
      >
        <div className="relative grow">
          <BookOpen
            size={17}
            className="absolute left-3 top-3 text-slate-500"
          />
          <input
            aria-label="GitHub repository"
            name="repo"
            defaultValue={repo}
            placeholder="owner/repository or GitHub URL"
            required
            className="pl-10 w-full"
          />
        </div>
        <button className="primary">
          {repo ? "Load issues" : "Connect"}
          <ArrowRight />
        </button>
        {repo && (
          <button
            type="button"
            className="secondary"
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
        <section className="panel">
          <div className="p-4 flex gap-3 items-center flex-wrap">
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
              <CircleDot size={19} className="text-blue-600" />
              <div className="grow">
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
              <MessageSquare size={15} />
              {issue.comments}
              <ChevronRight size={16} />
            </button>
          ))}
          {!filtered?.length && (
            <p className="row">
              {error || (data ? "No matching issues." : "Loading issues…")}
            </p>
          )}
        </section>
      )}
    </>
  );
}
