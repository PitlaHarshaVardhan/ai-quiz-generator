// frontend/src/App.jsx
import React, { useState } from "react";
import GenerateQuizTab from "./components/GenerateQuizTab";
import HistoryTab from "./components/HistoryTab";

export default function App() {
  const [tab, setTab] = useState("generate");
  return (
    <div style={{ padding: 24, fontFamily: "Inter, system-ui, sans-serif" }}>
      <h1>DeepKlarity — AI Wiki Quiz Generator</h1>
      <div style={{ marginBottom: 16 }}>
        <button onClick={() => setTab("generate")} style={{ marginRight: 8 }}>
          Generate Quiz
        </button>
        <button onClick={() => setTab("history")}>Past Quizzes</button>
      </div>
      <div>{tab === "generate" ? <GenerateQuizTab /> : <HistoryTab />}</div>
    </div>
  );
}
