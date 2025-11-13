import React, { useState } from "react";
import axios from "axios";

export default function EventForm() {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [discussion, setDiscussion] = useState("");
  const [image, setImage] = useState(null);
  const [status, setStatus] = useState("");
  const [uploading, setUploading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setUploading(true);
    setStatus("Uploading...");
    try {
      const fd = new FormData();
      fd.append("name", name);
      fd.append("description", description);
      fd.append("discussion", discussion);
      if (image) fd.append("image", image);

      const res = await axios.post("http://127.0.0.1:8000/events/", fd, {
        headers: { "Content-Type": "multipart/form-data" },
        onUploadProgress: (p) => {
          // optional: show percentage
          // setStatus(`Uploading... ${Math.round((p.loaded / p.total) * 100)}%`);
        },
      });

      setStatus(`Created: ${res.data?.name || "ok"}`);
      setName(""); setDescription(""); setDiscussion(""); setImage(null);
      // notify list to refresh
      window.dispatchEvent(new Event("events-updated"));
    } catch (err) {
      console.error(err);
      setStatus("Upload failed");
    } finally {
      setUploading(false);
      setTimeout(() => setStatus(""), 2000);
    }
  };

  return (
    <form onSubmit={submit}>
      <div className="form-title">Create Event</div>

      <div className="field">
        <label>Event name</label>
        <input className="input" required value={name} onChange={e => setName(e.target.value)} />
      </div>

      <div className="field">
        <label>Description</label>
        <textarea className="textarea" value={description} onChange={e => setDescription(e.target.value)} />
      </div>

      <div className="field">
        <label>Discussion</label>
        <textarea className="textarea" rows={2} value={discussion} onChange={e => setDiscussion(e.target.value)} />
      </div>

      <div className="field">
        <label>Image (optional)</label>
        <input className="file-input" type="file" accept="image/*" onChange={e => setImage(e.target.files[0])} />
      </div>

      <div className="form-actions">
        <button type="submit" className="btn btn-primary" disabled={uploading}>
          {uploading ? "Saving..." : "Create"}
        </button>
        <button type="button" className="btn btn-ghost" onClick={() => { setName(""); setDescription(""); setDiscussion(""); setImage(null); }}>
          Reset
        </button>
      </div>

      <div style={{ marginTop: 10, color: "#6b7280", fontSize: 13 }}>{status}</div>
    </form>
  );
}
