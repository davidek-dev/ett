import { ErrorByProgressChart } from "@/components/charts/ErrorByProgressChart";
import { ModelPredictionsChart } from "@/components/charts/ModelPredictionsChart";
import { TestErrorChart } from "@/components/charts/TestErrorChart";
import { TravelTimeRadialChart } from "@/components/charts/TravelTimeRadialChart";
import { WeightsRadarChart } from "@/components/charts/WeightsRadarChart";
import { usePredictionContext } from "@/hooks/usePredictionContext";
import { useModelInfo } from "@/hooks/useModelInfo";

export default function Ensemble() {
  const { result, prediction, sample } = usePredictionContext();
  const { info } = useModelInfo(result?.route);

  if (!result || !prediction) {
    return (
      <div className="flex items-center justify-center h-[calc(100vh-8rem)]">
        <p className="text-lg text-muted-foreground">
          No prediction yet. Go back, upload a CSV file or run a sample voyage.
        </p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 gap-4 p-4 md:grid-cols-2 lg:grid-cols-3">
      <div className="md:col-span-2">
        <ModelPredictionsChart result={result} actualMinutes={sample?.actual_travel_time} />
      </div>
      <WeightsRadarChart models={result.models} />
      {info && (
        <div className="md:col-span-2">
          <TestErrorChart info={info} />
        </div>
      )}
      <TravelTimeRadialChart prediction={prediction} />
      {info && (
        <div className="md:col-span-2 lg:col-span-3">
          <ErrorByProgressChart info={info} />
        </div>
      )}
    </div>
  );
}
