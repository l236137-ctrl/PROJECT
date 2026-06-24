import { useEffect, useState } from "react";
import { getTodos, createTodo, toggleTodo, deleteTodo } from "../api";

export default function Todos() {
  const [todos, setTodos] = useState([]);
  const [input, setInput] = useState("");

  useEffect(() => { getTodos().then(setTodos); }, []);

  const add = async () => {
    if (!input.trim()) return;
    const t = await createTodo(input);
    setTodos([...todos, t]);
    setInput("");
  };

  const toggle = async (id) => {
    const updated = await toggleTodo(id);
    setTodos(todos.map(t => t.id === id ? { ...t, done: updated.done } : t));
  };

  const remove = async (id) => {
    await deleteTodo(id);
    setTodos(todos.filter(t => t.id !== id));
  };

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>📝 My Todos</h1>
          <p className="page-sub">Manage your tasks</p>
        </div>
      </div>

      <div className="todo-input-row">
        <input value={input} onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === "Enter" && add()}
          placeholder="Add a new task..." className="todo-input" />
        <button onClick={add} className="todo-add-btn">+ Add</button>
      </div>

      <div className="todo-list">
        {todos.length === 0 && <p className="empty">No todos yet!</p>}
        {todos.map(todo => (
          <div key={todo.id} className={`todo-item ${todo.done ? "todo-done" : ""}`}>
            <button onClick={() => toggle(todo.id)} className="check-btn">
              {todo.done ? "✅" : "⬜"}
            </button>
            <span className="todo-title">{todo.title}</span>
            <button onClick={() => remove(todo.id)} className="del-btn">🗑</button>
          </div>
        ))}
      </div>
    </div>
  );
}