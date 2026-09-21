import React from "react";
import "./App.css";

/**
 * Root component for the AI-Assisted Academic Reading Tool.
 * Currently renders a placeholder landing view; this will be
 * replaced with the upload and reading interface in later sprints.
 */
function App() {
  return (
    <div className="app-container">
      <h1 className="app-title">AI-Assisted Academic Reading Tool</h1>
      <p className="app-subtitle">
        Upload a research paper to begin a guided reading session.
      </p>
    </div>
  );
}

export default App;