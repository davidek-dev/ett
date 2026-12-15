import { CartesianGrid, Line, LineChart, XAxis, YAxis } from "recharts";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import type { ChartConfig } from "@/components/ui/chart";
import { ChartContainer, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart";
import type { RouteModelInfo } from "@/types";

const chartConfig = {
  mae: { label: "Ensemble MAE (min)", color: "var(--primary)" },
} satisfies ChartConfig;

/** How the ensemble error develops over the course of a voyage. */
export function ErrorByProgressChart({ info }: { info: RouteModelInfo }) {
  const data = (info.error_by_progress ?? []).map((b) => ({
    bucket: `${Math.round(b.from * 100)}-${Math.round(b.to * 100)}%`,
    mae: b.mae,
  }));
  if (data.length === 0) return null;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Error along the route</CardTitle>
        <CardDescription>Ensemble MAE on test trips by share of the route already covered</CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={chartConfig} className="h-[320px] w-full">
          <LineChart data={data} margin={{ left: 8, right: 16, top: 8 }}>
            <CartesianGrid vertical={false} strokeOpacity={0.4} />
            <XAxis dataKey="bucket" tickLine={false} axisLine={false} tickMargin={8} />
            <YAxis tickLine={false} axisLine={false} width={40} />
            <ChartTooltip content={<ChartTooltipContent />} />
            <Line dataKey="mae" stroke="var(--color-mae)" strokeWidth={2} dot={{ r: 4 }} type="monotone" />
          </LineChart>
        </ChartContainer>
      </CardContent>
    </Card>
  );
}
