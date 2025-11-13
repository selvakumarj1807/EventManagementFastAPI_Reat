import React, { useEffect, useState } from "react";
import axios from "axios";
import { utils, write } from "xlsx";
import { saveAs } from "file-saver";

export default function EventsList() {
  const [events, setEvents] = useState([]);
  const [selectedIds, setSelectedIds] = useState(new Set());
  const [loading, setLoading] = useState(false);

  const fetchEvents = async () => {
    setLoading(true);
    try {
      const res = await axios.get("http://127.0.0.1:8000/events/");
      setEvents(res.data || []);
    } catch (err) {
      console.error(err);
      setEvents([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEvents();
    const onUpdate = () => fetchEvents();
    window.addEventListener("events-updated", onUpdate);
    return () => window.removeEventListener("events-updated", onUpdate);
  }, []);

  const toggle = (id) => {
    const copy = new Set(selectedIds);
    copy.has(id) ? copy.delete(id) : copy.add(id);
    setSelectedIds(copy);
  };

  const selectAll = (checked) => {
    setSelectedIds(checked ? new Set(events.map(e => e.id)) : new Set());
  };

  const downloadSelected = () => {
    if (selectedIds.size === 0) { alert("Select at least one row"); return; }
    const rows = events.filter(e => selectedIds.has(e.id)).map(e => ({
      ID: e.id, Name: e.name, Description: e.description || "", Discussion: e.discussion || "",
      ImageURL: e.image || "", CreatedAt: e.created_at || "", UpdatedAt: e.updated_at || ""
    }));
    const ws = utils.json_to_sheet(rows);
    const wb = utils.book_new(); utils.book_append_sheet(wb, ws, "Events");
    const wbout = write(wb, { bookType: "xlsx", type: "array" });
    saveAs(new Blob([wbout], { type: "application/octet-stream" }), "events_selected.xlsx");
  };

  return (
    <div>
      <div className="list-header">
        <div style={{ display: "flex", gap: 8 }}>
          <button className="btn btn-ghost" onClick={fetchEvents}>Refresh</button>
          <button className="btn btn-primary" onClick={downloadSelected}>Download Selected</button>
        </div>
        <div className="count-badge">{loading ? "Loading..." : `${events.length} events`}</div>
      </div>

      {/* TABLE VIEW (desktop/tablet) */}
      <div className="table-wrap">
        <table className="events-table">
          <thead>
            <tr>
              <th className="checkbox-cell"><input type="checkbox" onChange={e => selectAll(e.target.checked)} /></th>
              <th>Image</th>
              <th>Name</th>
              <th className="hide-sm">Description</th>
              <th className="hide-md">Discussion</th>
              <th>Created</th>
            </tr>
          </thead>
          <tbody>
            {events.map(ev => (
              <tr key={ev.id}>
                <td className="checkbox-cell"><input type="checkbox" checked={selectedIds.has(ev.id)} onChange={() => toggle(ev.id)} /></td>
                <td>
                  {ev.image ? (
                    <img className="img-thumb" src={(ev.image.startsWith("/") ? `http://127.0.0.1:8000${ev.image}` : ev.image)} alt={ev.name} />
                  ) : <div style={{ width: 90, height: 60, background: "#f5f5f5", borderRadius: 6 }}></div>}
                </td>
                <td>{ev.name}</td>
                <td className="hide-sm">{ev.description}</td>
                <td className="hide-md">{ev.discussion}</td>
                <td>{ev.created_at?.replace("T", " ")}</td>
              </tr>
            ))}
            {events.length === 0 && !loading && (
              <tr><td colSpan={6} className="no-data">No events</td></tr>
            )}
          </tbody>
        </table>
      </div>

      {/* CARD VIEW (mobile) */}
      <div style={{ marginTop: 8 }}>
        {events.map(ev => (
          <div key={ev.id} className="card-row">
            <div className="card">
              <div style={{ display: "flex", gap: 12, alignItems: "flex-start" }}>
                <div style={{ display: "flex", alignItems: "center" }}>
                  <input type="checkbox" checked={selectedIds.has(ev.id)} onChange={() => toggle(ev.id)} />
                </div>

                <div className="img" style={{ minWidth: 92, maxWidth: 92 }}>
                  {ev.image ? (
                    <img src={(ev.image.startsWith("/") ? `http://127.0.0.1:8000${ev.image}` : ev.image)} alt={ev.name} />
                  ) : <div style={{ width: 92, height: 66, background: "#f5f5f5", borderRadius: 6 }} />}
                </div>

                <div className="meta" style={{ flex: 1 }}>
                  <div className="title">{ev.name}</div>
                  <div className="desc">{ev.description}</div>
                  <div className="meta-row">
                    <div style={{ color: "#9ca3af", fontSize: 13 }}>{ev.discussion}</div>
                    <div style={{ color: "#9ca3af", fontSize: 13 }}>{ev.created_at?.replace("T", " ")}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

    </div>
  );
}
