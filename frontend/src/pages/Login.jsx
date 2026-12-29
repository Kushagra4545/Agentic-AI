import { useState } from "react";
import { ChevronDown, Eye, EyeOff } from "lucide-react";
import { api, message } from "../api";
import Flight from "../components/Flight";
import ThemeToggle from "../components/ThemeToggle";

export default function Login({ onLogin, problem }) {
  const [visible, toggle] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api.post("/login", { password: e.target.password.value });
      await onLogin();
    } catch (err) {
      setError(message(err));
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="login">
      <div className="absolute top-4 right-4">
        <ThemeToggle />
      </div>
      <form onSubmit={submit} className="w-full max-w-[352px]">
        <Flight />
        <h1 className="text-center mb-8">Sign in to IssuePilot</h1>
        <label htmlFor="password">Workspace password</label>
        <div className="relative mt-2">
          <input
            id="password"
            required
            type={visible ? "text" : "password"}
            autoComplete="current-password"
            placeholder="Enter your password"
            className="w-full h-11 pr-12"
          />
          <button
            type="button"
            aria-label={visible ? "Hide password" : "Show password"}
            className="icon absolute right-1 top-1"
            onClick={() => toggle(!visible)}
          >
            {visible ? <EyeOff /> : <Eye />}
          </button>
        </div>
        {(error || problem) && <p role="alert">{error || problem}</p>}
        <button className="primary w-full mt-4 h-11" disabled={busy}>
          {busy ? "Signing in…" : "Sign in"}
        </button>
        <details className="mt-6">
          <summary className="flex justify-center items-center gap-1.5 text-[13px] text-muted">
            Where do I find my password? <ChevronDown size={15} />
          </summary>
          <p className="mt-3 text-center text-[13px]">
            Use the temporary password in the FastAPI terminal or the
            <code> ISSUEPILOT_PASSWORD </code> from your local <code>.env</code> file.
          </p>
        </details>
      </form>
    </main>
  );
}
