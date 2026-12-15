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
import { ChartContainer, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart";
import type { ModelPrediction } from "@/types";

const SHORT_LABELS: Record<string, string> = {
  linear: "Linear",
  knn: "KNN",
  svr: "SVR",
  random_forest: "Random Forest",
  xgboost: "XGBoost",
};

const chartConfig = {
  weight: { label: "Weight", color: "var(--primary)" },
} satisfies ChartConfig;

export function WeightsRadarChart({ models }: { models: ModelPrediction[] }) {
  const data = models.map((m) => ({ model: SHORT_LABELS[m.key] ?? m.label, weight: m.weight }));
  const maxWeight = Math.max(0.4, ...data.map((d) => d.weight));

  return (
    <Card>
      <CardHeader className="items-center">
        <CardTitle>Ensemble weighting</CardTitle>
        <CardDescription>Share of each model in the final prediction</CardDescription>
      </CardHeader>
      <CardContent className="pb-0">
        <ChartContainer config={chartConfig} className="mx-auto aspect-square max-h-[280px]">
          <RadarChart data={data} outerRadius="68%" margin={{ left: 28, right: 28 }}>
            <ChartTooltip cursor={false} content={<ChartTooltipContent />} />
            <PolarAngleAxis dataKey="model" tick={{ fontSize: 11 }} />
            <PolarRadiusAxis angle={90} domain={[0, maxWeight]} tick={false} axisLine={false} />
            <PolarGrid />
            <Radar
              dataKey="weight"
              fill="var(--color-weight)"
              stroke="var(--color-weight)"
              strokeWidth={2}
              fillOpacity={0.35}
              dot={{ r: 4, fillOpacity: 1 }}
            />
          </RadarChart>
        </ChartContainer>
      </CardContent>
      <CardFooter className="text-sm text-muted-foreground">
        Weights were chosen by grid search on the validation trips.
      </CardFooter>
    </Card>
  );
}
