import { useState } from "react";
import "./App.css";

function App() {
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState("");
  const [extractedText, setExtractedText] = useState("");
  const [loading, setLoading] = useState(false);

  const handleFileChange = (event) => {
    const selectedFile = event.target.files[0];

    if (!selectedFile) {
      setFile(null);
      return;
    }

    if (selectedFile.type !== "application/pdf") {
      setFile(null);
      setMessage("Please select a PDF file.");
      return;
    }

    setFile(selectedFile);
    setMessage("");
    setExtractedText("");
  };

  const uploadPDF = async () => {
    if (!file) {
      setMessage("Please select a PDF file first.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setLoading(true);
    setMessage("");
    setExtractedText("");

    try {
      const response = await fetch(
        "http://127.0.0.1:5000/upload",
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        setMessage(data.error || "Upload failed.");
        return;
      }

      setMessage(data.message || "PDF uploaded successfully.");
      setExtractedText(data.text || "");
    } catch (error) {
      setMessage(
        "Could not connect to the Flask backend. Make sure Flask is running."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <h1>AI-Assisted Academic Reading Tool</h1>
        <p>
          Upload an academic paper and prepare it for guided reading.
        </p>
      </header>

      <main className="container">
        <section className="card">
          <h2>Upload Academic Paper</h2>

          <p className="description">
            Select a PDF academic paper to extract its text.
          </p>

          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={handleFileChange}
          />

          {file && (
            <p className="selected-file">
              Selected: <strong>{file.name}</strong>
            </p>
          )}

          <button onClick={uploadPDF} disabled={loading}>
            {loading ? "Uploading..." : "Upload PDF"}
          </button>

          {message && <p className="message">{message}</p>}
        </section>

        {extractedText && (
          <section className="card">
            <h2>Extracted Text</h2>

            <div className="text-box">
              {extractedText}
            </div>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;