const API = "http://localhost:8000";

const getToken = () => localStorage.getItem("token");

const headers = () => ({
  "Content-Type": "application/json",
  Authorization: `Bearer ${getToken()}`,
});

export const signup = (username, password) =>
  fetch(`${API}/signup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  }).then(r => r.json());

export const login = (username, password) => {
  const form = new URLSearchParams();
  form.append("username", username);
  form.append("password", password);
  return fetch(`${API}/login`, { method: "POST", body: form }).then(r => r.json());
};

export const getTodos = () =>
  fetch(`${API}/todos`, { headers: headers() }).then(r => r.json());

export const createTodo = (title) =>
  fetch(`${API}/todos`, {
    method: "POST",
    headers: headers(),
    body: JSON.stringify({ title }),
  }).then(r => r.json());

export const toggleTodo = (id) =>
  fetch(`${API}/todos/${id}`, {
    method: "PATCH",
    headers: headers(),
  }).then(r => r.json());

export const deleteTodo = (id) =>
  fetch(`${API}/todos/${id}`, {
    method: "DELETE",
    headers: headers(),
  }).then(r => r.json());