import { LoaderCircle } from "lucide-react";
export default function RunStatus({ run }) {
  const label = run.busy ? run.action : run.status;
  return (
    <span className={"tag capitalize shrink-0 " + label}>
      {run.busy && <LoaderCircle className="animate-spin" size={14} />}
      {label.replaceAll("_", " ")}
      {run.busy ? "…" : ""}
    </span>
  );
}
