import { Link } from "react-router-dom";
import { ChevronRight, RefreshCw, Activity } from "lucide-react";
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
      <section className="panel mt-6">
        {runs?.map((run) => (
          <Link className="row" key={run.id} to={"/runs/" + run.id}>
            <Activity className="text-blue-600" size={19} />
            <div className="grow">
              <strong>{run.title || run.repository}</strong>
              <p>
                {run.repository} #{run.number} ·{" "}
                {new Date(run.created).toLocaleString()}
              </p>
            </div>
            <RunStatus run={run} />
            <ChevronRight size={17} />
          </Link>
        ))}
        {!runs?.length && (
          <div className="text-center px-5 py-16">
            <h3>
              {error ||
                (data ? "No " + title.toLowerCase() + " yet" : "Loading…")}
            </h3>
            <Link to="/issues" className="primary mt-6">
              Browse issues
            </Link>
          </div>
        )}
      </section>
    </>
  );
}
