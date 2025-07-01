import { createContext } from "react";

export interface PredictionContextType {
  file: File | null;
  fileName: string | null;
  csvData: string[][];
  prediction: { total: number; remaining: number } | null;
  loading: boolean;
  handleDrop: (acceptedFiles: File[]) => void;
  handlePredict: () => Promise<void>;
  handleClear: () => void;
}

export const PredictionContext = createContext<
  PredictionContextType | undefined
>(undefined);
