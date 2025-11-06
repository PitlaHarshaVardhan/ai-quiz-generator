// frontend/src/tabs/GenerateQuizTab.jsx
import React, { useState } from "react";
import { generateQuiz } from "../services/api";
import QuizDisplay from "../components/QuizDisplay";

export default function GenerateQuizTab() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setResult(null);
    if (!url) return setError("Please enter a Wikipedia URL.");
    setLoading(true);
    try {
      const data = await generateQuiz(url);
      setResult(data);
      // console.log("✅ Quiz generated:", data);
    } catch (err) {
      setError(err?.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <form onSubmit={onSubmit} style={{ marginBottom: 16 }}>
        <input
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="https://en.wikipedia.org/..."
          style={{ width: "60%" }}
        />
        <button type="submit" style={{ marginLeft: 8 }}>
          Generate Quiz
        </button>
      </form>
      {loading && <div>Generating quiz — this may take a few seconds...</div>}
      {error && <div style={{ color: "red" }}>{error}</div>}
      {result && <QuizDisplay quizData={result} />}
    </div>
  );
}
