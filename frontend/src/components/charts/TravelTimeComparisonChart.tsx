"use client";

import { Bar, BarChart, CartesianGrid, Cell, XAxis, YAxis } from "recharts";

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
    category: "Gesamt",
    "Durchschnittliche Reisezeit": 12.5,
    "Vorhergesagte Reisezeit": 11.8,
  },
  {
    category: "Tanker",
    "Durchschnittliche Reisezeit": 14.2,
    "Vorhergesagte Reisezeit": 13.5,
  },
  {
    category: "Frachtschiff",
    "Durchschnittliche Reisezeit": 11.8,
    "Vorhergesagte Reisezeit": 11.2,
  },
  {
    category: "Containerschiff",
    "Durchschnittliche Reisezeit": 10.5,
    "Vorhergesagte Reisezeit": 10.1,
  },
];

const chartConfig = {
  "Durchschnittliche Reisezeit": {
    label: "Durchschnittliche Reisezeit (Stunden)",
    color: "hsl(var(--primary))",
  },
  "Vorhergesagte Reisezeit": {
    label: "Vorhergesagte Reisezeit (Stunden)",
    color: "hsl(var(--secondary))",
  },
  Gesamt: {
    label: "Gesamt",
    color: "hsl(var(--accent))",
  },
  Frachtschiff: {
    label: "Frachtschiff",
    color: "hsl(var(--chart-1))",
  },

} satisfies ChartConfig;

export function TravelTimeComparisonChart() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Vergleich der Reisezeiten</CardTitle>
        <CardDescription>
          Durchschnittliche vs. vorhergesagte Reisezeiten nach Schiffstyp.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={chartConfig}>
          <BarChart accessibilityLayer data={chartData}>
            <CartesianGrid vertical={false} />
            <XAxis
              dataKey="category"
              tickLine={false}
              tickMargin={10}
              axisLine={false}
            />
            <YAxis />
            <ChartTooltip
              cursor={false}
              content={<ChartTooltipContent indicator="dashed" />}
            />
            <Bar dataKey="Durchschnittliche Reisezeit" radius={4}>
              {chartData.map((_, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={`hsl(var(--chart-1), ${1 - index * 0.1})`}
                />
              ))}
            </Bar>
            <Bar dataKey="Vorhergesagte Reisezeit" radius={4}>
              {chartData.map((_, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={`hsl(var(--chart-2), ${1 - index * 0.1})`}
                />
              ))}
            </Bar>
          </BarChart>
        </ChartContainer>
      </CardContent>
    </Card>
  );
}
