"use client";

import { CartesianGrid, Line, LineChart, XAxis, YAxis } from "recharts";
import {
  Card,
  CardContent,
  CardDescription,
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
  {
    sample: 1,
    "KNNRegressionModel-error": -50.85,
    "SupportVectorRegressionModel-error": -46.68,
    "RandomForestRegressorModel-error": 22.0,
    "XGBoostRegressorModel-error": 11.14,
  },
  {
    sample: 2,
    "KNNRegressionModel-error": -132.13,
    "SupportVectorRegressionModel-error": -134.68,
    "RandomForestRegressorModel-error": -30.0,
    "XGBoostRegressorModel-error": -76.61,
  },
  {
    sample: 3,
    "KNNRegressionModel-error": 16.64,
    "SupportVectorRegressionModel-error": -2.68,
    "RandomForestRegressorModel-error": 102.0,
    "XGBoostRegressorModel-error": null,
  },
];

const chartConfig = {
  "KNNRegressionModel-error": { label: "KNN", color: "hsl(var(--chart-2))" },
  "SupportVectorRegressionModel-error": {
    label: "SVR",
    color: "hsl(var(--chart-3))",
  },
  "RandomForestRegressorModel-error": {
    label: "Random Forest",
    color: "hsl(var(--chart-4))",
  },
  "XGBoostRegressorModel-error": {
    label: "XGBoost",
    color: "hsl(var(--chart-5))",
  },
} satisfies ChartConfig;

export function MaeHistoryChart() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Model MAE History</CardTitle>
        <CardDescription>
          Mean Absolute Error (MAE) per model over the last 3 prediction
          samples.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={chartConfig} className="h-[450px]">
          <LineChart
            accessibilityLayer
            data={chartData}
            margin={{ left: 12, right: 12 }}
          >
            <CartesianGrid vertical={false} />
            <XAxis
              dataKey="sample"
              tickLine={false}
              axisLine={false}
              tickMargin={8}
              tickFormatter={(value) => `Sample ${value}`}
            />
            <YAxis />
            <ChartTooltip cursor={false} content={<ChartTooltipContent />} />
            {Object.keys(chartConfig).map((key) => (
              <Line
                key={key}
                dataKey={key}
                type="monotone"
                stroke={chartConfig[key as keyof typeof chartConfig].color}
                strokeWidth={2}
                dot={true}
                name={chartConfig[key as keyof typeof chartConfig].label}
                connectNulls
              />
            ))}
          </LineChart>
        </ChartContainer>
      </CardContent>
    </Card>
  );
}
