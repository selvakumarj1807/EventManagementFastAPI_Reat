import React from "react";
import EventForm from "./components/EventForm";
import EventsList from "./components/EventsList";
import "./index.css";

export default function App() {
  return (
    <div className="container">
      <div className="header">
        <h1>Events Manager</h1>
      </div>

      <div className="grid">
        <div className="card">
          <EventForm />
        </div>

        <div className="card">
          <EventsList />
        </div>
      </div>
    </div>
  );
}
