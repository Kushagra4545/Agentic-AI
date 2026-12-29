import { useState } from "react";
import { Moon, Sun } from "lucide-react";

export default function ThemeToggle() {
  const [theme, setTheme] = useState(document.documentElement.style.colorScheme);
  const next = theme === "dark" ? "light" : "dark";
  const label = `Switch to ${next} mode`;

  function toggle() {
    document.documentElement.style.colorScheme = next;
    setTheme(next);
    localStorage.setItem("theme", next);
  }

  return (
    <button type="button" className="icon" onClick={toggle} aria-label={label} title={label}>
      {next === "dark" ? <Moon /> : <Sun />}
    </button>
  );
}
