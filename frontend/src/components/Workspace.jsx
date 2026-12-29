import { useState, useEffect } from "react";
import { NavLink, useLocation } from "react-router-dom";
import {
  CircleDot,
  Workflow,
  GitPullRequest,
  ClipboardCheck,
  LogOut,
  Settings,
  PanelLeft,
  Menu,
  UserRound,
} from "lucide-react";

import Brand from "./Brand";

const pages = [
  ["/issues", "Issues", CircleDot],
  ["/runs", "Agent runs", Workflow],
  ["/reviews", "Reviews", ClipboardCheck],
  ["/pulls", "Pull requests", GitPullRequest],
  ["/settings", "Settings", Settings],
];

export default function Workspace({ children, onLogout }) {
  const [open, setOpen] = useState(false);
  const { pathname } = useLocation();
  useEffect(() => {
    setOpen(false);
    window.scrollTo(0, 0);
  }, [pathname]);

  return (
    <div className="shell">
      {open && (
        <button
          className="fixed inset-0 bg-black/30 z-10 md:hidden"
          aria-label="Close navigation"
          onClick={() => setOpen(false)}
        />
      )}
      <aside className={open ? "shown" : ""}>
        <Brand />
        <small className="mt-12 mb-3 ml-3 uppercase tracking-widest font-semibold">
          Workspace
        </small>
        {pages.map(([path, name, Icon]) => (
          <NavLink key={path} to={path}>
            <Icon size={18} />
            {name}
          </NavLink>
        ))}
        <footer className="mt-auto flex gap-3 items-center pt-5 border-t border-slate-200">
          <div className="tile">
            <UserRound size={18} />
          </div>
          <div className="grow">
            <strong>Local owner</strong>
            <small className="block">Personal workspace</small>
          </div>
          <button
            className="icon"
            aria-label="Sign out"
            title="Sign out"
            onClick={onLogout}
          >
            <LogOut />
          </button>
        </footer>
      </aside>
      <main className="min-w-0">
        <header className="flex items-center gap-3">
          <button
            className="icon md:hidden"
            onClick={() => setOpen(true)}
            aria-label="Open navigation"
          >
            <Menu />
          </button>
          <PanelLeft size={17} className="hidden md:block" />
          Workspace<span>/</span>
          <strong>
            {pages.find(([path]) => pathname.startsWith(path))?.[1]}
          </strong>
          <small className="ml-auto flex items-center gap-2">
            <i className="size-2 bg-emerald-500 rounded-full" />
            Local API
          </small>
        </header>
        <article>{children}</article>
      </main>
    </div>
  );
}
