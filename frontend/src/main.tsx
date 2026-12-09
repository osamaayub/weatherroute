import React from "react";
import ReactDOM from "react-dom/client";
import "./styles.css";
import { App } from "./app";

const rootElement = document.getElementById("root");
if (!rootElement) {
  throw new Error("Missing root element.");
}

ReactDOM.createRoot(rootElement).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
