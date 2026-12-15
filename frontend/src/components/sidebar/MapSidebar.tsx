import { Toggle } from "@/components/ui/toggle";
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuItem,
} from "@/components/ui/sidebar";
import * as turf from "@turf/turf";
import type { ShipData } from "@/types";
import routeHamburgBremerhaven from "../../assets/route-hh-bhv.json";
import routeRotterdamFelixstowe from "../../assets/route-rtm-flx.json";
import { Button } from "@/components/ui/button";
import { Link } from "react-router-dom";
import BlobBackground from "../BlobBackground";
import { Separator } from "@/components/ui/separator";
import { SiteHeader } from "./SiteHeader";
import shipTypeData from "../../assets/shiptypes.json";

interface AppSidebarProps {
  shipData?: ShipData[];
  prediction?: { total: number; remaining: number };
  isSeaMapVisible: boolean;
  setIsSeaMapVisible: (value: boolean) => void;
}

const getShipTypeDetails = (typeNumber: number | undefined) => {
  if (typeNumber === undefined || typeNumber === null) {
    return null;
  }

  for (const typeInfo of shipTypeData.aisShipTypes) {
    const { typeNumberRange } = typeInfo;
    if (typeNumberRange.includes("-")) {
      const [start, end] = typeNumberRange.split("-").map(Number);
      if (typeNumber >= start && typeNumber <= end) {
        return typeInfo;
      }
    } else if (Number(typeNumberRange) === typeNumber) {
      return typeInfo;
    }
  }

  return null;
};

export function AppSidebar({
  shipData,
  prediction,
  isSeaMapVisible,
  setIsSeaMapVisible,
}: AppSidebarProps) {
  const routeInfo = shipData?.[0];
  // Uploaded files use the raw AIS columns (StartPort/EndPort, Latitude/Longitude).
  const portName = (value: unknown) => {
    const text = String(value ?? "").trim().toLowerCase();
    return text.charAt(0).toUpperCase() + text.slice(1);
  };
  const routeName =
    routeInfo?.routeLabel ||
    (routeInfo?.StartPort && routeInfo?.EndPort
      ? `${portName(routeInfo.StartPort)}–${portName(routeInfo.EndPort)}`
      : undefined);
  const lastRow = shipData && shipData.length > 0 ? shipData[shipData.length - 1] : undefined;
  const lastLat = Number(lastRow?.Latitude ?? lastRow?.lat);
  const lastLon = Number(lastRow?.Longitude ?? lastRow?.lon);
  const displayLabel = `Calculation Details for Route: ${routeName || "N/A"}`;

  let coveredDistance = 0;
  let remainingDistance = 0;
  let totalDistance = 0;

  const routeGeoJson =
    routeName === "Felixstowe–Rotterdam"
      ? routeRotterdamFelixstowe
      : routeName === "Bremerhaven–Hamburg"
      ? routeHamburgBremerhaven
      : null;

  if (routeGeoJson && shipData && shipData.length > 0) {
    const lastShipPoint = [lastLon, lastLat];
    const routeLine = turf.lineString(routeGeoJson.geometry.coordinates);
    const nearest = turf.nearestPointOnLine(routeLine, lastShipPoint);
    // The route files are drawn in one direction only; use the trip's own ports so that
    // covered and remaining distance are not swapped (e.g. Felixstowe -> Rotterdam).
    const startPoint = [Number(routeInfo?.StartLongitude), Number(routeInfo?.StartLatitude)];
    const endPoint = [Number(routeInfo?.EndLongitude), Number(routeInfo?.EndLatitude)];

    const coveredLine = turf.lineSlice(
      startPoint,
      nearest.geometry.coordinates,
      routeLine
    );
    coveredDistance = turf.length(coveredLine, { units: "kilometers" });

    const remainingLine = turf.lineSlice(
      nearest.geometry.coordinates,
      endPoint,
      routeLine
    );
    remainingDistance = turf.length(remainingLine, { units: "kilometers" });
    totalDistance = turf.length(
      turf.lineString(routeGeoJson.geometry.coordinates),
      { units: "kilometers" }
    );
  }

  const formatTime = (totalMinutes: number) => {
    if (isNaN(totalMinutes) || totalMinutes < 0) return "-";
    const hours = Math.floor(totalMinutes / 60);
    const minutes = Math.round(totalMinutes % 60);
    return `${hours}h ${minutes}m`;
  };

  const shipTypeDetails = getShipTypeDetails(
    routeInfo?.shiptype !== undefined && routeInfo?.shiptype !== null
      ? Number(routeInfo.shiptype)
      : undefined
  );

  const currentShipPosition =
    shipData && shipData.length > 0
      ? {
          Latitude: lastLat,
          Longitude: lastLon,
        }
      : null;

  return (
    // The sidebar starts below the 88px page header and ends at the bottom of the viewport.
    <Sidebar className="top-[88px] h-[calc(100svh-88px)]">
      <SidebarContent className="flex h-full flex-col overflow-hidden">
        <SiteHeader />

        {/* Scrolls on its own and fades out at both edges, ending just above the footer line. */}
        <div className="min-h-0 flex-1 overflow-y-auto pt-3 pb-6 [mask-image:linear-gradient(to_bottom,transparent,black_0.75rem,black_calc(100%-2.5rem),transparent)]">
          {!shipData || shipData.length === 0 ? (
            <div className="flex flex-col items-center justify-center p-4 text-center h-full">
              <h3 className="mb-2 text-lg font-semibold">No Data Available</h3>
              <p className="text-muted-foreground text-sm">
                Upload a CSV file on the homepage to see route details.
              </p>
            </div>
          ) : (
            <SidebarGroup>
              {prediction && (
                <>
                  <SidebarGroupLabel>{displayLabel}</SidebarGroupLabel>
                  <SidebarGroupContent>
                    <div className="space-y-2 p-4 text-sm">
                      <div className="flex justify-between">
                        <span>ETA total:</span>
                        <span className="font-medium">
                          {prediction ? formatTime(prediction.total) : "-"}
                        </span>
                      </div>

                      <div className="flex justify-between">
                        <span>ETA remaining:</span>
                        <span className="font-medium">
                          {prediction ? formatTime(prediction.remaining) : "-"}
                        </span>
                      </div>

                      <div className="flex justify-between">
                        <span>Strecke zurückgelegt:</span>
                        <span className="font-medium">
                          {coveredDistance.toFixed(2)} km
                        </span>
                      </div>

                      <div className="flex justify-between">
                        <span>Strecke verbleibend:</span>
                        <span className="font-medium">
                          {remainingDistance.toFixed(2)} km
                        </span>
                      </div>
                    </div>
                    <Separator className="my-4" />
                  </SidebarGroupContent>
                </>
              )}
              <SidebarMenu>
                <SidebarMenuItem>
                  <Toggle
                    pressed={isSeaMapVisible}
                    onPressedChange={setIsSeaMapVisible}
                    aria-label="Toggle Sea Map Overlay"
                    className="h-15 w-full space-y-4 gap-2 rounded-lg p-4"
                  >
                    Sea Map Overlay
                  </Toggle>
                </SidebarMenuItem>
              </SidebarMenu>
              <Separator className="my-4" />

              <SidebarGroupLabel>Ship Details</SidebarGroupLabel>
              <SidebarGroupContent>
                <div className="space-y-2 p-4 text-sm">
                  {routeInfo ? (
                    <>
                      <div className="flex justify-between">
                        <span>Name:</span>
                        <span className="font-medium">
                          {routeInfo.Name ?? "-"}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>MMSI:</span>
                        <span className="font-medium">
                          {routeInfo.MMSI ?? "-"}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>Callsign:</span>
                        <span className="font-medium">
                          {routeInfo.Callsign ?? "-"}
                        </span>
                      </div>

                      <div className="flex justify-between">
                        <span>Length:</span>
                        <span className="font-medium">
                          {routeInfo.Length ? `${routeInfo.Length}m` : "-"}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>Breadth:</span>
                        <span className="font-medium">
                          {routeInfo.Breadth ? `${routeInfo.Breadth}m` : "-"}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>Draught:</span>
                        <span className="font-medium">
                          {routeInfo.Draught ? `${routeInfo.Draught}m` : "-"}
                        </span>
                      </div>
                    </>
                  ) : (
                    <p>No ship details available.</p>
                  )}
                </div>
                <Separator className="my-4" />
              </SidebarGroupContent>
              <SidebarGroupLabel>Ship Type</SidebarGroupLabel>
              <SidebarGroupContent>
                {" "}
                <div className="space-y-2 p-4 text-sm">
                  {routeInfo ? (
                    <>
                      <div className="flex justify-between">
                        <span>Ship Type:</span>
                        <span className="font-medium">
                          {shipTypeDetails?.typeName ??
                            routeInfo.shiptype ??
                            "-"}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>Type Summary:</span>
                        <span className="font-medium">
                          {shipTypeDetails?.aisTypeSummary ?? "-"}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>Type ID:</span>
                        <span className="font-medium">
                          {routeInfo.shiptype ? `${routeInfo.shiptype}` : "-"}
                        </span>
                      </div>
                    </>
                  ) : (
                    <p>No ship details available.</p>
                  )}
                </div>
                <Separator className="my-4" />
              </SidebarGroupContent>
              <SidebarGroupLabel>Route Details</SidebarGroupLabel>
              <SidebarGroupContent>
                <div className="space-y-2 p-4 text-sm">
                  {routeInfo && currentShipPosition ? (
                    <>
                      <div className="flex justify-between">
                        <span>Start Port:</span>
                        <span className="font-medium ">
                          {routeInfo.StartPort ?? "-"}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>End Port:</span>
                        <span className="font-medium ">
                          {routeInfo.EndPort ?? "-"}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>Total Distance:</span>
                        <span className="font-medium">
                          {totalDistance > 0
                            ? `${totalDistance.toFixed(2)} km`
                            : "-"}
                        </span>
                      </div>
                      <div className="flex  justify-between">
                        <span>Start Coords:</span>
                        <span className="font-mono text-xs">
                          {routeInfo.StartLatitude?.toFixed(4)},{" "}
                          {routeInfo.StartLongitude?.toFixed(4)}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>End Coords:</span>
                        <span className="font-mono text-xs">
                          {routeInfo.EndLatitude?.toFixed(4)},{" "}
                          {routeInfo.EndLongitude?.toFixed(4)}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>Current Coords:</span>
                        <span className="font-mono text-xs">
                          {currentShipPosition.Latitude?.toFixed(4)},{" "}
                          {currentShipPosition.Longitude?.toFixed(4)}
                        </span>
                      </div>
                    </>
                  ) : (
                    <p>No route details available.</p>
                  )}
                </div>
              </SidebarGroupContent>
            </SidebarGroup>
          )}
        </div>

        <SidebarFooter className="shrink-0 border-t border-border bg-sidebar p-4 space-y-4">
          <Link to="/" className="block w-full">
            <Button
              variant="outline"
              className="h-20 w-full text-lg font-light"
            >
              Back to Home
            </Button>
          </Link>

          {prediction && (
            <Link
              to="/ensemble"
              className="relative block h-20 w-full overflow-hidden rounded-lg shadow-2xl shadow-accent/80"
            >
              <BlobBackground />
              <div className="flex h-full w-full cursor-pointer items-center justify-center text-center backdrop-blur-lg transition-colors duration-300 hover:bg-primary/10">
                <p className="m-0 text-lg font-thin">View Ensemble Metrics</p>
              </div>
            </Link>
          )}
        </SidebarFooter>
      </SidebarContent>
    </Sidebar>
  );
}
