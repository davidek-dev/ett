import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { handleViewMap } from "@/lib/handleViewMap";
import { useNavigate } from "react-router-dom";
import { usePredictionContext } from "@/hooks/usePredictionContext";
import { toast } from "sonner";

interface PredictionResultProps {
  prediction: {
    total: number;
    remaining: number;
  } | null;
}

const PredictionResult = ({ prediction }: PredictionResultProps) => {
  const navigate = useNavigate();
  const { csvData, sample } = usePredictionContext();

  if (prediction === null) return null;

  const { total, remaining } = prediction;

  const formatTime = (totalMinutes: number) => {
    if (totalMinutes < 0 || isNaN(totalMinutes)) return "0h 0m";
    const hours = Math.floor(totalMinutes / 60);
    const minutes = Math.round(totalMinutes % 60);
    return `${hours}h ${minutes}m`;
  };

  const routeLabel =
    csvData.length > 0
      ? String(csvData[0].routeLabel || csvData[0].route || "")
      : "";

  const handleEnsembleClick = () => {
    if (!prediction) {
      toast.info("No prediction data available", {
        description: "Cannot show ensemble metrics without a prediction.",
      });
    } else {
      navigate("/ensemble");
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="mt-6 text-center"
    >
      <h2 className="text-2xl font-bold">Prediction Result</h2>
      <div className="flex justify-center gap-8 mt-4">
        <div>
          <h3 className="text-lg font-semibold">Total ETA</h3>
          <p className="text-4xl font-mono mt-2">{formatTime(total)}</p>
        </div>
        <div>
          <h3 className="text-lg font-semibold">Remaining ETA</h3>
          <p className="text-4xl font-mono mt-2">{formatTime(remaining)}</p>
        </div>
      </div>
      {sample && (
        <p className="mt-6 text-sm text-muted-foreground">
          Actual total travel time of this trip:{" "}
          <b className="text-foreground">{formatTime(sample.actual_travel_time)}</b>
          {" "}(off by {formatTime(Math.abs(total - sample.actual_travel_time))})
        </p>
      )}
      <div className="mt-16 flex justify-center gap-4">
        <Button
          onClick={() =>
            handleViewMap(navigate, prediction, routeLabel, csvData)
          }
          variant="outline"
          className="p-10"
        >
          View Map Visualization
        </Button>
        <Button
          variant="outline"
          className="p-10"
          onClick={handleEnsembleClick}
        >
          View Ensemble Metrics
        </Button>
      </div>
    </motion.div>
  );
};

export default PredictionResult;
