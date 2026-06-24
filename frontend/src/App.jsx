import { useState } from "react";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Dashboard from "./pages/Dashboard";
import Todos from "./pages/Todos";
import Settings from "./pages/Settings";
import "./App.css";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token") || "");
  const [page, setPage] = useState("dashboard");
  const [authPage, setAuthPage] = useState("login");

  const handleLogin = (t) => {
    localStorage.setItem("token", t);
    setToken(t);
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("username");
    setToken("");
  };

  if (!token) {
    return authPage === "login"
      ? <Login onLogin={handleLogin} goToSignup={() => setAuthPage("signup")} />
      : <Signup onLogin={handleLogin} goToLogin={() => setAuthPage("login")} />;
  }

  return (
    <div className="app-layout">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar-brand">✅ TodoApp</div>
        <nav>
          <button className={page === "dashboard" ? "nav-btn active" : "nav-btn"}
            onClick={() => setPage("dashboard")}>🏠 Dashboard</button>
          <button className={page === "todos" ? "nav-btn active" : "nav-btn"}
            onClick={() => setPage("todos")}>📝 My Todos</button>
          <button className={page === "settings" ? "nav-btn active" : "nav-btn"}
            onClick={() => setPage("settings")}>⚙️ Settings</button>
        </nav>
        <button className="logout-btn" onClick={handleLogout}>🚪 Logout</button>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {page === "dashboard" && <Dashboard />}
        {page === "todos" && <Todos />}
        {page === "settings" && <Settings />}
      </main>
    </div>
  );
}