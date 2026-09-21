import React, { useState } from "react";
import "./App.css";

/**
 * Root component for the AI-Assisted Academic Reading Tool.
 * Handles PDF upload and displays the extracted text returned
 * by the Flask backend.
 */
function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [extractedText, setExtractedText] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleFileChange = (event) => {
    setSelectedFile(event.target.files[0]);
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append("file", selectedFile);

    setIsLoading(true);
    try {
      const response = await fetch("http://localhost:5000/upload", {
        method: "POST",
        body: formData,
      });
      const data = await response.json();
      setExtractedText(data.text || "No text extracted.");
    } catch (error) {
      setExtractedText("Error connecting to server.");
    }
    setIsLoading(false);
  };

  return (
    <div className="app-container">
      <h1 className="app-title">AI-Assisted Academic Reading Tool</h1>
      <p className="app-subtitle">
        Upload a research paper to begin a guided reading session.
      </p>

      <input type="file" accept="application/pdf" onChange={handleFileChange} />
      <button onClick={handleUpload} disabled={!selectedFile || isLoading}>
        {isLoading ? "Extracting..." : "Upload and Extract"}
      </button>

      {extractedText && (
        <div className="extracted-text">
          <h2>Extracted Text</h2>
          <p>{extractedText.slice(0, 1000)}...</p>
        </div>
      )}
    </div>
  );
}

export default App;