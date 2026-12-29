import { Link } from "react-router-dom";
import { RefreshCw } from "lucide-react";
import RunStatus from "../components/RunStatus";
import useResource from "../hooks/useResource";

export default function Runs({ title, statuses }) {
  const { data, error, refresh } = useResource("/runs", true);
  const runs = statuses
    ? data?.filter((run) => statuses.includes(run.status))
    : data;
  return (
    <>
      <div className="flex justify-between items-center">
        <h1>{title}</h1>
        <button className="secondary" onClick={refresh}>
          <RefreshCw />
          Refresh
        </button>
      </div>
      <section className="list mt-6">
        {runs?.map((run) => (
          <Link className="row" key={run.id} to={"/runs/" + run.id}>
            <div className="grow min-w-0">
              <strong>{run.title || run.repository}</strong>
              <p>
                {run.repository} #{run.number} ·{" "}
                {new Date(run.created).toLocaleString()}
              </p>
            </div>
            <RunStatus run={run} />
          </Link>
        ))}
        {!runs?.length && (
          <div className="text-center px-5 py-16">
            <h3>
              {error ||
                (data ? "No " + title.toLowerCase() + " yet" : "Loading…")}
            </h3>
            <Link to="/issues" className="secondary mt-4">
              Browse issues
            </Link>
          </div>
        )}
      </section>
    </>
  );
}
