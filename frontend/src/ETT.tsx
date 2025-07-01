import { usePredictionContext } from "@/hooks/usePredictionContext";
import FileUploadZone from "@/components/ett/FileUploadZone";
import ActionButtons from "@/components/ett/ActionButtons";
import PredictionResult from "@/components/ett/PredictionResult";
import CsvTable from "@/components/ett/CsvTable";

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
    <div className="flex w-full flex-col items-center justify-center min-h-screen bg-background text-foreground p-4">
      <div className="w-full max-w-4xl mx-auto space-y-8">
        <h1 className="text-4xl font-bold text-center mb-8">
          Estimated Time of Travel
        </h1>

        {!fileName && <FileUploadZone onDrop={handleDrop} loading={loading} />}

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
