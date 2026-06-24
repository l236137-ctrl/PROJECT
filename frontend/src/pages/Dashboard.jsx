import { useEffect, useState } from "react";
import { getTodos } from "../api";

export default function Dashboard() {
  const [todos, setTodos] = useState([]);
  const username = localStorage.getItem("username") || "User";

  useEffect(() => {
    getTodos().then(setTodos);
  }, []);

  const total = todos.length;
  const done = todos.filter(t => t.done).length;
  const pending = total - done;
  const percent = total === 0 ? 0 : Math.round((done / total) * 100);

  return (
    <div className="page">
      {/* Header */}
      <div className="page-header">
        <div>
          <h1>👋 Hello, {username}!</h1>
          <p className="page-sub">Here's your productivity overview</p>
        </div>
        <div className="avatar">{username[0].toUpperCase()}</div>
      </div>

      {/* Stat Cards */}
      <div className="cards-grid">
        <div className="stat-card purple">
          <div className="stat-icon">📋</div>
          <div className="stat-number">{total}</div>
          <div className="stat-label">Total Todos</div>
        </div>
        <div className="stat-card green">
          <div className="stat-icon">✅</div>
          <div className="stat-number">{done}</div>
          <div className="stat-label">Completed</div>
        </div>
        <div className="stat-card orange">
          <div className="stat-icon">⏳</div>
          <div className="stat-number">{pending}</div>
          <div className="stat-label">Pending</div>
        </div>
      </div>

      {/* Progress */}
      <div className="progress-card">
        <div className="progress-header">
          <span>Overall Progress</span>
          <span className="progress-percent">{percent}%</span>
        </div>
        <div className="progress-bar">
          <div className="progress-fill" style={{ width: `${percent}%` }} />
        </div>
        <p className="progress-sub">
          {percent === 100
            ? "🎉 All done! Great work!"
            : `${pending} task${pending !== 1 ? "s" : ""} left to complete`}
        </p>
      </div>

      {/* Recent Todos */}
      <div className="recent-card">
        <h3>🕒 Recent Todos</h3>
        {todos.slice(-5).reverse().map(todo => (
          <div key={todo.id} className="recent-item">
            <span className={`recent-dot ${todo.done ? "done" : "pending"}`} />
            <span className={todo.done ? "recent-title done-text" : "recent-title"}>
              {todo.title}
            </span>
            <span className={`recent-badge ${todo.done ? "badge-done" : "badge-pending"}`}>
              {todo.done ? "Done" : "Pending"}
            </span>
          </div>
        ))}
        {todos.length === 0 && <p className="empty">No todos yet. Add some!</p>}
      </div>
    </div>
  );
}