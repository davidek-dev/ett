"use client";

import { PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, RadarChart } from "recharts";

import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import type { ChartConfig } from "@/components/ui/chart";
import {
  ChartContainer,
  ChartTooltip,
  ChartTooltipContent,
} from "@/components/ui/chart";

const chartData = [
  { model: "Linear", weight: 0.1 },
  { model: "KNN", weight: 0.2 },
  { model: "SVR", weight: 0.15 },
  { model: "RandomForest", weight: 0.25 },
  { model: "XGBoost", weight: 0.3 },
];

const chartConfig = {
  weight: {
    label: "Weight",
  },
} satisfies ChartConfig;

export function WeightsRadarChart() {
  return (
    <Card>
      <CardHeader className="items-center">
        <CardTitle>Ensemble Model Weighting</CardTitle>
        <CardDescription>
          Contribution of each model to the final prediction.
        </CardDescription>
      </CardHeader>
      <CardContent className="pb-0">
        <ChartContainer
          config={chartConfig}
          className="mx-auto aspect-square max-h-[250px]"
        >
          <RadarChart data={chartData}>
            <ChartTooltip cursor={false} content={<ChartTooltipContent />} />
            <PolarAngleAxis dataKey="model" />
            <PolarRadiusAxis angle={90} domain={[0, 0.5]} />
            <PolarGrid />
            <Radar
              dataKey="weight"
              fill="hsl(var(--primary))"
              fillOpacity={0.6}
              dot={{
                r: 4,
                fillOpacity: 1,
              }}
            />
          </RadarChart>
        </ChartContainer>
      </CardContent>
      <CardFooter className="flex-col gap-2 text-sm">
        <div className="text-muted-foreground">
          Shows the weights of the ensemble models.
        </div>
      </CardFooter>
    </Card>
  );
}
