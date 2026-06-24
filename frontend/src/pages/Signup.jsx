import { useState } from "react";
import { signup } from "../api";

export default function Signup({ onLogin, goToLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSignup = async () => {
    const data = await signup(username, password);
    if (data.access_token) {
      localStorage.setItem("username", username);
      onLogin(data.access_token);
    } else {
      setError(data.detail || "Signup failed");
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="auth-icon">🚀</div>
        <h2>Create Account</h2>
        <p className="auth-sub">Start managing your todos</p>
        {error && <p className="error">{error}</p>}
        <input placeholder="Username" value={username}
          onChange={e => setUsername(e.target.value)} className="auth-input" />
        <input placeholder="Password" type="password" value={password}
          onChange={e => setPassword(e.target.value)} className="auth-input" />
        <button className="auth-btn" onClick={handleSignup}>Sign Up</button>
        <p className="auth-switch">
          Have an account?{" "}
          <span onClick={goToLogin} className="auth-link">Login</span>
        </p>
      </div>
    </div>
  );
}