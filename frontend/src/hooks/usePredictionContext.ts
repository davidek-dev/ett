import { useContext } from "react";
import { PredictionContext } from "@/context/PredictionContext";

export const usePredictionContext = () => {
  const context = useContext(PredictionContext);
  if (context === undefined) {
    throw new Error(
      "usePredictionContext must be used within a PredictionProvider"
    );
  }
  return context;
};
