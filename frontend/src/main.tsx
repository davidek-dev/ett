import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./styles/index.css";
import App from "./App.tsx";
import { BrowserRouter } from "react-router-dom";
import { PredictionProvider } from "./context/PredictionContext";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter basename={import.meta.env.BASE_URL}>
      <PredictionProvider>
        <App />
      </PredictionProvider>
    </BrowserRouter>
  </StrictMode>
);
