import { useEffect } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import { LogOut, Settings } from "lucide-react";
import Brand from "./Brand";
import ThemeToggle from "./ThemeToggle";

export default function Workspace({ children, onLogout }) {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);

  return (
    <>
      <header className="border-b border-line">
        <div className="mx-auto max-w-6xl flex items-center flex-wrap px-4 sm:px-8">
          <Link to="/issues" className="brand">
            <Brand />
            IssuePilot
          </Link>
          <nav aria-label="Workspace">
            <NavLink to="/issues">Issues</NavLink>
            <NavLink to="/runs">Agent runs</NavLink>
            <NavLink to="/reviews">Reviews</NavLink>
            <NavLink to="/pulls">Pull requests</NavLink>
          </nav>
          <div className="ml-auto flex gap-1">
            <ThemeToggle />
            <NavLink to="/settings" className="icon" title="Settings" aria-label="Settings">
              <Settings />
            </NavLink>
            <button className="icon" title="Sign out" aria-label="Sign out" onClick={onLogout}>
              <LogOut />
            </button>
          </div>
        </div>
      </header>
      <main className="workspace">{children}</main>
    </>
  );
}
