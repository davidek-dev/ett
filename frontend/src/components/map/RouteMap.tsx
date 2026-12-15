import React, { useMemo } from "react";
import {
  MapContainer,
  TileLayer,
  Marker,
  Polyline,
  Popup,
} from "react-leaflet";
import L from "leaflet";
import type { LatLngExpression } from "leaflet";
import "leaflet/dist/leaflet.css";
import * as turf from "@turf/turf";
import type { Feature, LineString } from "geojson";
import type { ShipData } from "@/types";
import shipIconUrl from "../../assets/ship-icon.png";
import markerIconUrl from "../../assets/marker.png";

import routeHamburgBremerhaven from "../../assets/route-hh-bhv.json";
import routeRotterdamFelixstowe from "../../assets/route-rtm-flx.json";

interface RouteMapProps {
  shipData: ShipData[];
  isSeaMapVisible: boolean;
  prediction?: { total: number; remaining: number } | null;
}

// Stadia Maps works without a key on localhost and on domains registered in the Stadia dashboard
// (recommended for production). A key is optional and only read from the environment, never from Git.
const STADIA_API_KEY = import.meta.env.VITE_STADIA_API_KEY as string | undefined;
const TILE_URL = `https://tiles.stadiamaps.com/tiles/alidade_smooth_dark/{z}/{x}/{y}{r}.png${
  STADIA_API_KEY ? `?api_key=${STADIA_API_KEY}` : ""
}`;

const shipIcon = L.icon({
  iconUrl: shipIconUrl,
  iconSize: [52, 52],
  iconAnchor: [16, 16],
});

const customMarkerIcon = L.icon({
  iconUrl: markerIconUrl,
  iconSize: [48, 50],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
});

const RouteMap: React.FC<RouteMapProps> = ({
  shipData,
  isSeaMapVisible,
  prediction,
}) => {
  const routeInfo = shipData?.[0];
  const currentShipPosition = shipData?.[shipData.length - 1];

  const routePaths = useMemo(() => {
    if (!routeInfo) {
      return { completed: [], remaining: [] };
    }
    const {
      StartPort,
      EndPort,
      StartLatitude,
      StartLongitude,
      EndLatitude,
      EndLongitude,
    } = routeInfo;

    const isHamburgRoute =
      StartPort.toLowerCase().includes("hamburg") ||
      EndPort.toLowerCase().includes("hamburg");
    const routeGeoJson = isHamburgRoute
      ? routeHamburgBremerhaven.geometry
      : routeRotterdamFelixstowe.geometry;

    const routeLine = turf.lineString(routeGeoJson.coordinates);

    const toLeafletPath = (slice: Feature<LineString>): LatLngExpression[] => {
      return slice.geometry.coordinates.map(
        (p: number[]) => [p[1], p[0]] as LatLngExpression
      );
    };

    if (!prediction || !currentShipPosition) {
      return {
        completed: toLeafletPath(routeLine),
        remaining: [],
      };
    }

    const { Latitude, Longitude } = currentShipPosition;
    if (!Latitude || !Longitude) {
      return { completed: toLeafletPath(routeLine), remaining: [] };
    }

    const currentPosition = turf.point([Longitude, Latitude]);
    const snappedPoint = turf.nearestPointOnLine(routeLine, currentPosition);
    const startPoint = turf.point([StartLongitude, StartLatitude]);
    const endPoint = turf.point([EndLongitude, EndLatitude]);

    const completedSlice = turf.lineSlice(startPoint, snappedPoint, routeLine);
    const remainingSlice = turf.lineSlice(snappedPoint, endPoint, routeLine);

    return {
      completed: toLeafletPath(completedSlice),
      remaining: toLeafletPath(remainingSlice),
    };
  }, [routeInfo, currentShipPosition, prediction]);

  if (!routeInfo) {
    return (
      <MapContainer
        center={[54.5, 10.0]}
        zoom={7}
        scrollWheelZoom={true}
        className="z-0 h-full w-full"
      >
        <TileLayer
          url={TILE_URL}
          attribution='&copy; <a href="https://www.stadiamaps.com/" target="_blank">Stadia Maps</a>, &copy; <a href="https://openmaptiles.org/" target="_blank">OpenMapTiles</a> &copy; <a href="https://www.openstreetmap.org/copyright" target="_blank">OpenStreetMap</a>'
        />
        {isSeaMapVisible && (
          <TileLayer
            url="https://tiles.openseamap.org/seamark/{z}/{x}/{y}.png"
            attribution='&copy; <a href="http://www.openseamap.org">OpenSeaMap</a>'
            opacity={1.0}
          />
        )}
      </MapContainer>
    );
  }

  const center: LatLngExpression = currentShipPosition
    ? [currentShipPosition.Latitude, currentShipPosition.Longitude]
    : [routeInfo.StartLatitude, routeInfo.StartLongitude];

  return (
    <MapContainer
      center={center}
      zoom={9}
      scrollWheelZoom={true}
      className="h-full w-full z-0"
    >
      <TileLayer
        url={TILE_URL}
        attribution='&copy; <a href="https://www.stadiamaps.com/" target="_blank">Stadia Maps</a>, &copy; <a href="https://openmaptiles.org/" target="_blank">OpenMapTiles</a> &copy; <a href="https://www.openstreetmap.org/copyright" target="_blank">OpenStreetMap</a>'
      />

      {isSeaMapVisible && (
        <TileLayer
          url="https://tiles.openseamap.org/seamark/{z}/{x}/{y}.png"
          attribution='&copy; <a href="http://www.openseamap.org">OpenSeaMap</a>'
          opacity={1.0}
        />
      )}

      <Polyline
        pathOptions={{ color: "var(--primary)", weight: 4 }}
        positions={routePaths.completed}
      />
      {prediction && routePaths.remaining.length > 0 && (
        <Polyline
          pathOptions={{
            color: "var(--secondary)",
            weight: 4,
            dashArray: "5, 10",
          }}
          positions={routePaths.remaining}
        />
      )}

      <Marker
        position={[routeInfo.StartLatitude, routeInfo.StartLongitude]}
        icon={customMarkerIcon}
      >
        <Popup>Start: {routeInfo.StartPort}</Popup>
      </Marker>
      <Marker
        position={[routeInfo.EndLatitude, routeInfo.EndLongitude]}
        icon={customMarkerIcon}
      >
        <Popup>Destination: {routeInfo.EndPort}</Popup>
      </Marker>
      {currentShipPosition && (
        <Marker
          position={[
            currentShipPosition.Latitude,
            currentShipPosition.Longitude,
          ]}
          icon={shipIcon}
        >
          <Popup>Current Position</Popup>
        </Marker>
      )}
    </MapContainer>
  );
};

export default RouteMap;
