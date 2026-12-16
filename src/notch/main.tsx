import React from "react";
import ReactDOM from "react-dom/client";
import NotchWidget from "./NotchWidget";
import "@/i18n";

ReactDOM.createRoot(document.getElementById("root") as HTMLElement).render(
  <React.StrictMode>
    <NotchWidget />
  </React.StrictMode>,
);
