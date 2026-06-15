import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";

export default function Header() {
  const { user, logout } = useAuth();
  const [dark, setDark] = useState(localStorage.getItem("theme") === "dark");

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.setItem("theme", dark ? "dark" : "light");
  }, [dark]);

  return (
    <header className="card flex items-center justify-between gap-4 animate-rise">
      <div>
        <h2 className="font-heading text-xl">Welcome, {user?.full_name}</h2>
        <p className="text-sm text-slate-500 dark:text-slate-400">Role: {user?.role}</p>
      </div>
      <div className="flex items-center gap-3">
        <button className="btn-secondary" onClick={() => setDark((v) => !v)}>
          {dark ? "Light" : "Dark"} Mode
        </button>
        <button className="btn-primary" onClick={logout}>
          Logout
        </button>
      </div>
    </header>
  );
}
