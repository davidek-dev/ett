import { usePredictionContext } from "@/hooks/usePredictionContext";
import FileUploadZone from "@/components/ett/FileUploadZone";
import ActionButtons from "@/components/ett/ActionButtons";
import PredictionResult from "@/components/ett/PredictionResult";
import CsvTable from "@/components/ett/CsvTable";
import DemoSamples from "@/components/ett/DemoSamples";
import BackendStatus from "@/components/ett/BackendStatus";

const ETT = () => {
  const {
    fileName,
    csvData,
    prediction,
    loading,
    handleDrop,
    handlePredict,
    handleClear,
  } = usePredictionContext();

  const safeCsvData = csvData || [];

  return (
    // Fills the viewport below the 88px header. Without a file the content sits a bit above the
    // centre so that the opened demo menus still fit on a 1080p screen without scrolling.
    <div
      className={`flex w-full flex-col items-center bg-background text-foreground p-4 min-h-[calc(100svh-88px)] ${
        fileName ? "justify-center" : "justify-start pt-[6vh] [@media(max-height:800px)]:pt-2"
      }`}
    >
      <div className="w-full max-w-4xl mx-auto space-y-6">
        <div className="text-center space-y-3">
          <h1 className="text-4xl font-bold">Estimated Time of Travel</h1>
          <p className="text-muted-foreground">
            Upload an AIS message and an ensemble of five machine learning
            models predicts the ship's total and remaining travel time.
          </p>
          <BackendStatus />
        </div>

        {!fileName && <FileUploadZone onDrop={handleDrop} loading={loading} />}
        {!fileName && <DemoSamples />}

        <ActionButtons
          fileName={fileName}
          loading={loading}
          handlePredict={handlePredict}
          handleClear={handleClear}
        />

        {safeCsvData.length > 0 && (
          <div className="w-full max-w-2xl mx-auto">
            <PredictionResult prediction={prediction} />
          </div>
        )}

        {safeCsvData.length > 0 && (
          <div className="w-full max-w-4xl mx-auto">
            <CsvTable data={safeCsvData} />
          </div>
        )}
      </div>
    </div>
  );
};

export default ETT;
