import { useState } from "react";
import Papa from "papaparse";
import type { ParseResult } from "papaparse";
import { toast } from "sonner";

export const usePrediction = () => {
  const [file, setFile] = useState<File | null>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [csvData, setCsvData] = useState<string[][]>([]);
  const [prediction, setPrediction] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);

  const handleDrop = (acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      const selectedFile = acceptedFiles[0];
      setFile(selectedFile);
      setFileName(selectedFile.name);
      setPrediction(null);

      Papa.parse(selectedFile, {
        header: false,
        skipEmptyLines: true,
        complete: (results: ParseResult<string[]>) => {
          const data = results.data as string[][];
          setCsvData(data.slice(0, 6)); // only show 6, else it wont be pretty in the ui anymore (well i guess one or two lines more would be ok)
        },
      });
    }
  };

  const handlePredict = async () => {
    if (!file) return;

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
          .catch(() => ({
            detail: "Prediction failed with status: " + response.status,
          }));
        throw new Error(errorData.detail || "Prediction failed");
      }

      const result = await response.json();
      setPrediction(result.prediction);
      toast.success("Prediction successful!");
    } catch (error) {
      if (error instanceof Error) {
        toast.error(error.message);
      } else {
        toast.error("An unknown error occurred.");
      }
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

  return {
    fileName,
    csvData,
    prediction,
    loading,
    handleDrop,
    handlePredict,
    handleClear,
  };
};
