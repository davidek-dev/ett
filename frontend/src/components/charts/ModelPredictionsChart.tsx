import { Bar, BarChart, CartesianGrid, LabelList, ReferenceLine, XAxis, YAxis } from "recharts";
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
import { formatMinutes } from "@/lib/api";
import type { PredictResponse } from "@/types";

const chartConfig = {
  hours: { label: "Predicted total travel time (h)", color: "var(--primary)" },
} satisfies ChartConfig;

/** What every single model predicted for this message, next to the ensemble and, for demo samples, the truth. */
export function ModelPredictionsChart({
  result,
  actualMinutes,
}: {
  result: PredictResponse;
  actualMinutes?: number;
}) {
  const data = [
    ...result.models.map((m) => ({ name: m.label, minutes: m.prediction })),
    { name: "Ensemble", minutes: result.estimated_travel_time },
  ].map((d) => ({ ...d, hours: +(d.minutes / 60).toFixed(2), text: formatMinutes(d.minutes) }));

  return (
    <Card>
      <CardHeader>
        <CardTitle>Predictions per model</CardTitle>
        <CardDescription>Total travel time predicted for this AIS message</CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={chartConfig} className="h-[320px] w-full">
          <BarChart data={data} layout="vertical" margin={{ left: 8, right: 64 }}>
            <CartesianGrid horizontal={false} strokeOpacity={0.4} />
            <XAxis type="number" tickLine={false} axisLine={false} unit=" h" />
            <YAxis type="category" dataKey="name" width={150} tickLine={false} axisLine={false} />
            <ChartTooltip cursor={{ fillOpacity: 0.1 }} content={<ChartTooltipContent />} />
            <Bar dataKey="hours" fill="var(--color-hours)" radius={4} barSize={22}>
              <LabelList dataKey="text" position="right" className="fill-foreground" fontSize={12} />
            </Bar>
            {actualMinutes !== undefined && (
              <ReferenceLine
                x={+(actualMinutes / 60).toFixed(2)}
                stroke="var(--foreground)"
                strokeDasharray="4 4"
                label={{ value: "actual", position: "top", fill: "var(--foreground)", fontSize: 12 }}
              />
            )}
          </BarChart>
        </ChartContainer>
      </CardContent>
      {actualMinutes !== undefined && (
        <CardFooter className="text-sm text-muted-foreground">
          Dashed line: actual travel time of this held-out trip ({formatMinutes(actualMinutes)}).
        </CardFooter>
      )}
    </Card>
  );
}
