import { useEffect, useState } from "react";

const API = "http://localhost:8000";
const headers = () => ({ Authorization: `Bearer ${localStorage.getItem("token")}` });

export default function Documents() {
  const [docs, setDocs] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [selectedDoc, setSelectedDoc] = useState(null);

  useEffect(() => {
    fetch(`${API}/documents`, { headers: headers() })
      .then(r => r.json()).then(setDocs);
  }, []);

  const upload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setUploading(true);
    const form = new FormData();
    form.append("file", file);
    const res = await fetch(`${API}/documents/upload`, {
      method: "POST",
      headers: headers(),
      body: form,
    });
    const doc = await res.json();
    setDocs([...docs, doc]);
    setUploading(false);
  };

  const remove = async (id) => {
    await fetch(`${API}/documents/${id}`, { method: "DELETE", headers: headers() });
    setDocs(docs.filter(d => d.id !== id));
    if (selectedDoc?.id === id) setSelectedDoc(null);
  };

  if (selectedDoc) {
    return <Chat doc={selectedDoc} onBack={() => setSelectedDoc(null)} />;
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>📄 My Documents</h1>
          <p className="page-sub">Upload and chat with your files</p>
        </div>
        <label className="upload-btn">
          {uploading ? "Uploading..." : "⬆️ Upload File"}
          <input type="file" accept=".pdf,.txt,.docx"
            onChange={upload} style={{ display: "none" }} />
        </label>
      </div>

      <div className="doc-list">
        {docs.length === 0 && <p className="empty">No documents yet. Upload one!</p>}
        {docs.map(doc => (
          <div key={doc.id} className="doc-card">
            <div className="doc-icon">
              {doc.file_type === "pdf" ? "📕" :
               doc.file_type === "docx" ? "📘" : "📄"}
            </div>
            <div className="doc-info">
              <div className="doc-name">{doc.filename}</div>
              <div className="doc-meta">
                {doc.file_type?.toUpperCase()} •{" "}
                {new Date(doc.uploaded_at).toLocaleDateString()}
              </div>
            </div>
            <button className="chat-btn"
              onClick={() => setSelectedDoc(doc)}>💬 Ask</button>
            <button className="del-btn"
              onClick={() => remove(doc.id)}>🗑</button>
          </div>
        ))}
      </div>
    </div>
  );
}


// ── Chat Component ────────────────────────────────────
function Chat({ doc, onBack }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetch(`${API}/documents/${doc.id}/history`, { headers: headers() })
      .then(r => r.json())
      .then(history => {
        const formatted = history.flatMap(m => [
          { role: "user", text: m.question },
          { role: "ai", text: m.answer },
        ]);
        setMessages(formatted);
      });
  }, [doc.id]);

  const ask = async () => {
    if (!input.trim() || loading) return;
    const question = input;
    setInput("");
    setMessages(prev => [...prev, { role: "user", text: question }]);
    setLoading(true);

    const res = await fetch(`${API}/documents/${doc.id}/ask`, {
      method: "POST",
      headers: { ...headers(), "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await res.json();
    setMessages(prev => [...prev, { role: "ai", text: data.answer }]);
    setLoading(false);
  };

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <button onClick={onBack} className="back-btn">← Back</button>
          <h1>💬 {doc.filename}</h1>
          <p className="page-sub">Ask anything about this document</p>
        </div>
      </div>

      <div className="chat-box">
        {messages.length === 0 && (
          <p className="empty">Ask your first question about this document!</p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`chat-msg ${m.role}`}>
            <span className="chat-bubble">{m.text}</span>
          </div>
        ))}
        {loading && (
          <div className="chat-msg ai">
            <span className="chat-bubble">🤔 Thinking...</span>
          </div>
        )}
      </div>

      <div className="chat-input-row">
        <input value={input} onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === "Enter" && ask()}
          placeholder="Ask a question about this document..."
          className="todo-input" />
        <button onClick={ask} className="todo-add-btn">Send</button>
      </div>
    </div>
  );
}