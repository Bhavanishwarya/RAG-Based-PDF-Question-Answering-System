import { useState } from "react";

function App() {
  const [file, setFile] = useState(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);

  const uploadPdf = async () => {
    if (!file) {
      alert("Please select a PDF");
      return;
    }

    const formData = new FormData();

    formData.append("file", file);

    setLoading(true);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/upload",
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      setStatus(data.message);
    } catch (error) {
      console.error(error);
      setStatus("Upload failed");
    }

    setLoading(false);
  };

  const askQuestion = async () => {
    if (!question) return;

    setLoading(true);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/ask",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            question: question,
          }),
        }
      );

      const data = await response.json();

      setAnswer(data.answer);
    } catch (error) {
      console.error(error);
      setAnswer("Error generating answer");
    }

    setLoading(false);
  };

  return (
    <div
      style={{
        maxWidth: "900px",
        margin: "50px auto",
        padding: "20px",
        fontFamily: "Arial",
      }}
    >
      <h1>📄 RAG-Based Document Assistant</h1>

      <hr />

      <h2>Upload PDF</h2>

      <input
        type="file"
        accept=".pdf"
        onChange={(e) =>
          setFile(e.target.files[0])
        }
      />

      <button
        onClick={uploadPdf}
        style={{
          marginLeft: "10px",
          padding: "8px 15px",
        }}
      >
        Upload
      </button>

      <p>{status}</p>

      <hr />

      <h2>Ask a Question</h2>

      <input
        type="text"
        placeholder="Ask about the uploaded document..."
        value={question}
        onChange={(e) =>
          setQuestion(e.target.value)
        }
        style={{
          width: "70%",
          padding: "10px",
          marginRight: "10px",
        }}
      />

      <button
        onClick={askQuestion}
        style={{
          padding: "10px 20px",
        }}
      >
        Ask
      </button>

      {loading && (
        <p>Thinking...</p>
      )}

      <h2>Answer</h2>

      <div
        style={{
          border: "1px solid #ccc",
          padding: "15px",
          borderRadius: "10px",
          minHeight: "100px",
        }}
      >
        {answer}
      </div>
    </div>
  );
}

export default App;