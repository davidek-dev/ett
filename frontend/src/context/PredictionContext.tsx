import { useState, createContext, type ReactNode } from "react";
import Papa from "papaparse";
import { toast } from "sonner";
import type { PredictResponse, SampleEntry, ShipData } from "@/types";
import { apiUrl, asset, readError } from "@/lib/api";

interface IPredictionContext {
  fileName: string | null;
  csvData: ShipData[];
  result: PredictResponse | null;
  prediction: { total: number; remaining: number } | null;
  sample: SampleEntry | null;
  loading: boolean;
  routeLabel: string;
  handleDrop: (acceptedFiles: File[]) => void;
  handlePredict: () => Promise<void>;
  runSample: (sample: SampleEntry) => Promise<void>;
  handleClear: () => void;
}

export const PredictionContext = createContext<IPredictionContext | undefined>(
  undefined
);

const parseCsv = (file: File) =>
  new Promise<ShipData[]>((resolve, reject) => {
    Papa.parse<ShipData>(file, {
      header: true,
      skipEmptyLines: true,
      dynamicTyping: true,
      complete: (parsed) =>
        parsed.errors.length > 0
          ? reject(new Error(parsed.errors.map((e) => e.message).join("\n")))
          : resolve(parsed.data),
      error: reject,
    });
  });

export const PredictionProvider = ({ children }: { children: ReactNode }) => {
  const [file, setFile] = useState<File | null>(null);
  const [csvData, setCsvData] = useState<ShipData[]>([]);
  const [result, setResult] = useState<PredictResponse | null>(null);
  const [sample, setSample] = useState<SampleEntry | null>(null);
  const [loading, setLoading] = useState(false);

  const routeLabel =
    csvData.length > 0 ? String(csvData[0].routeLabel || "") : "";

  const loadFile = async (newFile: File) => {
    setFile(newFile);
    setResult(null);
    setCsvData([]);
    try {
      setCsvData(await parseCsv(newFile));
      return true;
    } catch (error) {
      toast.error("Failed to parse CSV file.", {
        description: error instanceof Error ? error.message : undefined,
      });
      return false;
    }
  };

  const predict = async (target: File) => {
    setLoading(true);
    const formData = new FormData();
    formData.append("file", target);
    try {
      const response = await fetch(apiUrl("/api/predict"), {
        method: "POST",
        body: formData,
      });
      if (!response.ok) throw new Error(await readError(response));
      setResult((await response.json()) as PredictResponse);
      toast.success("Prediction successful!");
    } catch (error) {
      const description =
        error instanceof TypeError
          ? "The model server is not reachable. It may be starting up, please try again in a few seconds."
          : error instanceof Error
            ? error.message
            : undefined;
      toast.error("Prediction failed", { description });
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  const handleDrop = (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return;
    setSample(null);
    void loadFile(acceptedFiles[0]);
  };

  const handlePredict = async () => {
    if (!file) {
      toast.error("No file selected.");
      return;
    }
    await predict(file);
  };

  const runSample = async (entry: SampleEntry) => {
    try {
      const response = await fetch(asset(`samples/${entry.file}`));
      if (!response.ok) throw new Error(`Could not load ${entry.file}`);
      const sampleFile = new File([await response.blob()], entry.file, {
        type: "text/csv",
      });
      setSample(entry);
      if (await loadFile(sampleFile)) await predict(sampleFile);
    } catch (error) {
      toast.error("Could not load the sample", {
        description: error instanceof Error ? error.message : undefined,
      });
    }
  };

  const handleClear = () => {
    setFile(null);
    setCsvData([]);
    setResult(null);
    setSample(null);
  };

  const prediction = result
    ? { total: result.estimated_travel_time, remaining: result.remaining_travel_time }
    : null;

  const value = {
    fileName: file?.name ?? null,
    csvData,
    result,
    prediction,
    sample,
    loading,
    routeLabel,
    handleDrop,
    handlePredict,
    runSample,
    handleClear,
  };

  return (
    <PredictionContext.Provider value={value}>
      {children}
    </PredictionContext.Provider>
  );
};
