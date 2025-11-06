// frontend/src/components/Modal.jsx
import React from "react";

export default function Modal({ open, onClose, children }) {
  if (!open) return null;
  return (
    <div
      style={{
        position: "fixed",
        left: 0,
        right: 0,
        top: 0,
        bottom: 0,
        background: "rgba(0,0,0,0.4)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: 1000,
      }}
    >
      <div
        style={{
          background: "white",
          padding: 20,
          maxWidth: 900,
          width: "90%",
          maxHeight: "90%",
          overflow: "auto",
          borderRadius: 8,
        }}
      >
        <button onClick={onClose} style={{ float: "right" }}>
          Close
        </button>
        <div style={{ clear: "both" }}></div>
        {children}
      </div>
    </div>
  );
}
