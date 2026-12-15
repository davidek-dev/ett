import { Bar, BarChart, CartesianGrid, Cell, LabelList, XAxis, YAxis } from "recharts";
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
import type { RouteModelInfo } from "@/types";

const chartConfig = {
  mae: { label: "Mean absolute error (min)", color: "var(--primary)" },
  ensemble: { label: "Ensemble", color: "var(--primary)" },
} satisfies ChartConfig;

/** Mean absolute error of every model on the held-out test trips. */
export function TestErrorChart({ info }: { info: RouteModelInfo }) {
  const data = [
    ...info.models
      .filter((m) => m.test_metrics)
      .map((m) => ({ name: m.label, mae: m.test_metrics!.mae, ensemble: false })),
    ...(info.ensemble_test_metrics
      ? [{ name: "Ensemble", mae: info.ensemble_test_metrics.mae, ensemble: true }]
      : []),
  ];
  const testTrips = info.split?.test_trips;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Accuracy on unseen trips</CardTitle>
        <CardDescription>
          Mean absolute error in minutes{testTrips ? ` on ${testTrips} held-out test trips` : ""}
          . Lower is better; the ensemble is highlighted.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={chartConfig} className="h-[320px] w-full">
          <BarChart data={data} layout="vertical" margin={{ left: 8, right: 56 }}>
            <CartesianGrid horizontal={false} strokeOpacity={0.4} />
            <XAxis type="number" tickLine={false} axisLine={false} />
            <YAxis type="category" dataKey="name" width={150} tickLine={false} axisLine={false} />
            <ChartTooltip cursor={{ fillOpacity: 0.1 }} content={<ChartTooltipContent />} />
            <Bar dataKey="mae" radius={4} barSize={22}>
              {data.map((d) => (
                <Cell key={d.name} fill="var(--color-mae)" fillOpacity={d.ensemble ? 1 : 0.45} />
              ))}
              <LabelList dataKey="mae" position="right" className="fill-foreground" fontSize={12} />
            </Bar>
          </BarChart>
        </ChartContainer>
      </CardContent>
      <CardFooter className="text-sm text-muted-foreground">
        Train, validation and test sets are split by trip, so no trip appears in more than one set.
      </CardFooter>
    </Card>
  );
}
