import { useState } from "react";

export default function Settings() {
  const username = localStorage.getItem("username") || "User";
  const [name, setName] = useState(username);
  const [saved, setSaved] = useState(false);

  const save = () => {
    localStorage.setItem("username", name);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>⚙️ Settings</h1>
          <p className="page-sub">Manage your profile</p>
        </div>
      </div>

      {/* Profile Card */}
      <div className="settings-card">
        <div className="settings-avatar">{username[0].toUpperCase()}</div>
        <h3>{username}</h3>
        <p className="page-sub">Todo App Member</p>
      </div>

      {/* Edit Profile */}
      <div className="settings-form">
        <h3>Edit Profile</h3>
        <label>Display Name</label>
        <input value={name} onChange={e => setName(e.target.value)}
          className="auth-input" />
        <button onClick={save} className="auth-btn">
          {saved ? "✅ Saved!" : "Save Changes"}
        </button>
      </div>
    </div>
  );
}