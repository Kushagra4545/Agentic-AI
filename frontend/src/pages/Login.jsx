import { useState } from "react";
import {
  ArrowRight,
  ChevronDown,
  Eye,
  EyeOff,
  LockKeyhole,
  ShieldCheck,
} from "lucide-react";
import { api, message } from "../api";
import Flight from "../components/Flight";
import Brand from "../components/Brand";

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
      <section className="sky">
        <Flight />
        <div className="relative">
          <Brand />
          <h1>
            From issue to
            <br />
            pull request<span>.</span>
          </h1>
          <p>
            Investigate bugs, test fixes, and review every change with your AI
            coding agent.
          </p>
        </div>
      </section>
      <section className="flex flex-col items-center justify-center p-7 relative">
        <form onSubmit={submit} className="w-full max-w-[390px]">
          <div className="md:hidden mb-12">
            <Brand />
          </div>
          <div className="tile mb-6">
            <LockKeyhole size={25} />
          </div>
          <h2 className="text-[32px] font-bold tracking-[-1.2px]">
            Welcome back
          </h2>
          <p className="mt-1 mb-8 text-[15px]">
            Sign in to your IssuePilot workspace.
          </p>
          <label htmlFor="password">Workspace password</label>
          <div className="relative my-2">
            <input
              id="password"
              required
              type={visible ? "text" : "password"}
              autoComplete="current-password"
              placeholder="Enter your password"
              className="w-full h-12 pr-12"
            />
            <button
              type="button"
              aria-label={visible ? "Hide password" : "Show password"}
              className="icon absolute right-2 top-1.5"
              onClick={() => toggle(!visible)}
            >
              {visible ? <EyeOff /> : <Eye />}
            </button>
          </div>
          {(error || problem) && <p role="alert">{error || problem}</p>}
          <button className="primary w-full mt-4 h-12" disabled={busy}>
            {busy ? "Signing in…" : "Sign in"}
            <ArrowRight />
          </button>
          <details className="mt-7">
            <summary className="flex justify-center items-center gap-1.5 text-sm cursor-pointer">
              Where do I find my password? <ChevronDown size={15} />
            </summary>
            <p className="mt-3 text-sm">
              Use the temporary password printed in your FastAPI terminal or the
              ISSUEPILOT_PASSWORD set in your local .env file.
            </p>
          </details>
        </form>
        <small className="absolute bottom-7 flex items-center gap-2">
          <ShieldCheck size={16} />
          Local workspace · Single-user access
        </small>
      </section>
    </main>
  );
}
