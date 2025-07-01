import { useState, createContext, type ReactNode } from "react";
import Papa from "papaparse";
import type { ParseResult } from "papaparse";
import { toast } from "sonner";
import type { ShipData } from "@/types";

interface IPredictionContext {
  fileName: string | null;
  csvData: ShipData[];
  prediction: { total: number; remaining: number } | null;
  loading: boolean;
  routeLabel: string;
  handleDrop: (acceptedFiles: File[]) => void;
  handlePredict: () => Promise<void>;
  handleClear: () => void;
}

export const PredictionContext = createContext<IPredictionContext | undefined>(
  undefined
);

export const PredictionProvider = ({ children }: { children: ReactNode }) => {
  const [file, setFile] = useState<File | null>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [csvData, setCsvData] = useState<ShipData[]>([]);
  const [prediction, setPrediction] = useState<{
    total: number;
    remaining: number;
  } | null>(null);
  const [loading, setLoading] = useState(false);

  const routeLabel =
    csvData.length > 0 ? String(csvData[0].routeLabel || "") : "";

  const handleDrop = (acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      setFile(file);
      setFileName(file.name);
      setPrediction(null);
      setCsvData([]);

      Papa.parse(file, {
        header: true,
        skipEmptyLines: true,
        dynamicTyping: true,
        complete: (result: ParseResult<ShipData>) => {
          if (result.errors.length > 0) {
            toast.error("Failed to parse CSV file.", {
              description: result.errors.map((e) => e.message).join("\n"),
            });
            return;
          }
          setCsvData(result.data);
          setFileName(file.name);
          setFile(file);
          setPrediction(null);
        },
      });
    }
  };

  const handlePredict = async () => {
    if (!file) {
      toast.error("No file selected.");
      return;
    }
    setLoading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("/api/predict", {
        method: "POST",
        body: formData,
      });
      if (!response.ok) {
        const errorData = await response
          .json()
          .catch(() => ({ detail: `Request failed` }));
        throw new Error(errorData.detail);
      }
      const result = await response.json();
      console.log("Prediction API result:", result);

      let predictionObj = result.prediction ?? result;
      if (
        predictionObj &&
        typeof predictionObj === "object" &&
        "estimated_travel_time" in predictionObj &&
        "remaining_travel_time" in predictionObj
      ) {
        predictionObj = {
          total: predictionObj.estimated_travel_time,
          remaining: predictionObj.remaining_travel_time,
        };
      }
      setPrediction(
        predictionObj && typeof predictionObj === "object"
          ? predictionObj
          : null
      );
      toast.success("Prediction successful!");
    } catch (error) {
      if (error instanceof Error)
        toast.error("Prediction Failed", { description: error.message });
      else toast.error("An Unknown Error Occurred");
      setPrediction(null);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setFile(null);
    setFileName(null);
    setCsvData([]);
    setPrediction(null);
  };

  const value = {
    fileName,
    csvData,
    prediction,
    loading,
    routeLabel,
    handleDrop,
    handlePredict,
    handleClear,
  };

  return (
    <PredictionContext.Provider value={value}>
      {children}
    </PredictionContext.Provider>
  );
};
