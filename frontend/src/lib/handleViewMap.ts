import type { NavigateFunction } from "react-router-dom";
import { toast } from "sonner";
import type { ShipData } from "@/types";

export const handleViewMap = (
  navigate: NavigateFunction,
  prediction: { total: number; remaining: number } | null,
  routeLabel: string,

  shipData: ShipData[]
) => {
  if (!shipData || shipData.length === 0) {
    toast.info("Please upload a CSV file first", {
      description:
        "You need to provide data to visualize the route on the map.",
    });
    return;
  }

  navigate("/map", {
    state: {
      prediction,
      routeLabel,
      shipData,
    },
  });
};
