"use client";

import { Label, PolarRadiusAxis, RadialBar, RadialBarChart } from "recharts";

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

interface TravelTimeRadialChartProps {
  prediction: {
    total: number;
    remaining: number;
  };
}

const chartConfig = {
  covered: {
    label: "Covered Time",
    color: "hsl(var(--primary))",
  },
  remaining: {
    label: "Remaining Time",
    color: "hsl(var(--accent))",
  },
} satisfies ChartConfig;

const formatTime = (totalMinutes: number) => {
  if (isNaN(totalMinutes) || totalMinutes < 0) return "0h 0m";
  const hours = Math.floor(totalMinutes / 60);
  const minutes = Math.round(totalMinutes % 60);
  return `${hours}h ${minutes}m`;
};

export function TravelTimeRadialChart({
  prediction,
}: TravelTimeRadialChartProps) {
  const { total, remaining } = prediction;
  const covered = total - remaining;
  const percentageCovered = total > 0 ? (covered / total) * 100 : 0;

  const chartData = [{ name: "Time", covered, remaining }];

  return (
    <Card className="flex flex-col">
      <CardHeader className="items-center pb-0">
        <CardTitle>Travel Time Progress</CardTitle>
        <CardDescription>Covered vs. Remaining Time</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-1 items-center pb-0">
        <ChartContainer
          config={chartConfig}
          className="mx-auto aspect-square w-full max-w-[250px]"
        >
          <RadialBarChart
            data={chartData}
            startAngle={180}
            endAngle={0}
            innerRadius={80}
            outerRadius={130}
          >
            <ChartTooltip
              cursor={false}
              content={<ChartTooltipContent hideLabel nameKey="name" />}
            />
            <PolarRadiusAxis tick={false} tickLine={false} axisLine={false}>
              <Label
                content={({ viewBox }) => {
                  if (viewBox && "cx" in viewBox && "cy" in viewBox) {
                    return (
                      <text x={viewBox.cx} y={viewBox.cy} textAnchor="middle">
                        <tspan
                          x={viewBox.cx}
                          y={(viewBox.cy || 0) - 16}
                          className="fill-primary text-2xl font-bold"
                        >
                          {`${percentageCovered.toFixed(0)}%`}
                        </tspan>
                        <tspan
                          x={viewBox.cx}
                          y={(viewBox.cy || 0) + 4}
                          className="fill-accent"
                        >
                          Covered
                        </tspan>
                      </text>
                    );
                  }
                }}
              />
            </PolarRadiusAxis>
            <RadialBar
              dataKey="covered"
              stackId="a"
              cornerRadius={5}
              fill="var(--color-primary)"
              className="stroke-transparent stroke-2"
            />
            <RadialBar
              dataKey="remaining"
              fill="var(--color-accent)"
              stackId="a"
              cornerRadius={5}
              className="stroke-transparent stroke-2"
            />
          </RadialBarChart>
        </ChartContainer>
      </CardContent>
      <CardFooter className="flex-col gap-2 text-sm">
        <div className="flex w-full items-center justify-between gap-2 font-medium leading-none">
          <span>Covered: {formatTime(covered)}</span>
          <span>Remaining: {formatTime(remaining)}</span>
        </div>
        <div className="leading-none text-muted-foreground w-full text-center border-t pt-2 mt-2">
          Total ETA: <strong>{formatTime(total)}</strong>
        </div>
      </CardFooter>
    </Card>
  );
}
