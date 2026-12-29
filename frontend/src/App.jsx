import { useState, useEffect } from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { api, message } from "./api";
import Workspace from "./components/Workspace";
import Login from "./pages/Login";
import Settings from "./pages/Settings";
import Issues from "./pages/Issues";
import Runs from "./pages/Runs";
import RunDetails from "./pages/RunDetails";

export default function App() {
  const [session, setSession] = useState();
  const [error, setError] = useState("");
  async function load() {
    try {
      setSession(await api.get("/session"));
      setError("");
    } catch (e) {
      setError(e.response?.status === 401 ? "" : message(e));
      setSession(null);
    }
  }
  useEffect(() => {
    load();
    function signOut() {
      setSession(null);
    }
    window.addEventListener("signed-out", signOut);
    return () => window.removeEventListener("signed-out", signOut);
  }, []);

  async function logout() {
    try {
      await api.post("/logout");
      setSession(null);
    } catch (error) {
      setError(message(error));
    }
  }
  if (session === undefined) return <p className="p-8">Loading workspace…</p>;
  if (!session) return <Login onLogin={load} problem={error} />;
  return (
    <Workspace onLogout={logout}>
      {error && <p role="alert">{error}</p>}
      <Routes>
        <Route path="/issues" element={<Issues />} />
        <Route path="/runs" element={<Runs title="Agent runs" />} />
        <Route path="/runs/:id" element={<RunDetails />} />
        <Route
          path="/reviews"
          element={
            <Runs
              title="Reviews"
              statuses={["ready_for_review", "approved", "rejected"]}
            />
          }
        />
        <Route
          path="/pulls"
          element={
            <Runs title="Pull requests" statuses={["pushed", "pr_created"]} />
          }
        />
        <Route path="/settings" element={<Settings session={session} />} />
        <Route path="*" element={<Navigate to="/issues" replace />} />
      </Routes>
    </Workspace>
  );
}
