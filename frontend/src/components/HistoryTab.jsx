// frontend/src/tabs/HistoryTab.jsx
import React, { useEffect, useState } from "react";
import { fetchHistory, fetchQuiz } from "../services/api";
import Modal from "../components/Modal";
import QuizDisplay from "../components/QuizDisplay";

export default function HistoryTab() {
  const [rows, setRows] = useState([]);
  const [selected, setSelected] = useState(null);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    async function load() {
      const data = await fetchHistory();
      setRows(data);
    }
    load();
  }, []);

  const showDetails = async (id) => {
    const data = await fetchQuiz(id);
    setSelected(data);
    setOpen(true);
  };

  return (
    <div>
      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th>ID</th>
            <th>Title</th>
            <th>URL</th>
            <th>Date</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id} style={{ borderTop: "1px solid #ddd" }}>
              <td>{r.id}</td>
              <td>{r.title}</td>
              <td
                style={{
                  maxWidth: 400,
                  overflow: "hidden",
                  textOverflow: "ellipsis",
                }}
              >
                {r.url}
              </td>
              <td>{new Date(r.date_generated).toLocaleString()}</td>
              <td>
                <button onClick={() => showDetails(r.id)}>Details</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <Modal open={open} onClose={() => setOpen(false)}>
        <div>
          {selected ? <QuizDisplay data={selected} /> : <div>Loading...</div>}
        </div>
      </Modal>
    </div>
  );
}
