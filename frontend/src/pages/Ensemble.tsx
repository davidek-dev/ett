"use client";

import { MaeHistoryChart } from "@/components/charts/MaeHistoryChart";
import { TravelTimeComparisonChart } from "@/components/charts/TravelTimeComparisonChart";
import { TravelTimeRadialChart } from "@/components/charts/TravelTimeRadialChart";
import { WeightsRadarChart } from "@/components/charts/WeightsRadarChart";
import { usePredictionContext } from "@/hooks/usePredictionContext";

export default function Ensemble() {
  const { prediction } = usePredictionContext();

  if (!prediction) {
    return (
      <div className="flex items-center justify-center h-[calc(100vh-8rem)]">
        <p className="text-lg text-muted-foreground">
          No prediction data available. Please go back and upload a CSV file.
        </p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 gap-4 p-4 md:grid-cols-2 lg:grid-cols-3">
      <div className="col-span-1 md:col-span-2 lg:col-span-3">
        <MaeHistoryChart />
      </div>
      <div className="col-span-1">
        <WeightsRadarChart />
      </div>
      <div className="col-span-1">
        <TravelTimeComparisonChart />
      </div>
      <div className="col-span-1">
        <TravelTimeRadialChart prediction={prediction} />
      </div>
    </div>
  );
}
