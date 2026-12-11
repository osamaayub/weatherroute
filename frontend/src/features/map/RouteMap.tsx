import { memo, useEffect, useMemo, useRef } from "react";
import "leaflet/dist/leaflet.css";
import {
  CircleMarker,
  MapContainer,
  Popup,
  Polyline,
  TileLayer,
  useMap,
} from "react-leaflet";
import type { RiskLevel, RouteOption } from "../trips/types";
import { formatNumber, formatTime } from "../trips/utils/format";
import { createRiskHeatLayer, type RiskHeatPoint } from "./riskHeatLayer";

const routeColors = ["#27c5a5", "#ffb454", "#8e9cff"];
const riskColors: Record<RiskLevel, string> = {
  low: "#36c99a",
  moderate: "#f5c451",
  high: "#f28a45",
  severe: "#ee5e68",
  no_travel: "#b84251",
};
const riskLabels: Record<RiskLevel, string> = {
  low: "Low",
  moderate: "Moderate",
  high: "High",
  severe: "Severe",
  no_travel: "No travel",
};
const riskRank: Record<RiskLevel, number> = {
  low: 1,
  moderate: 2,
  high: 3,
  severe: 4,
  no_travel: 5,
};
const HEAT_SAMPLE_MILES = 5;
const HEAT_PANE = "riskHeatPane";
type MapPosition = [latitude: number, longitude: number];

interface RiskCorridorSegment {
  risk: RiskLevel;
  positions: MapPosition[];
}

function distanceMiles(
  first: [number, number],
  second: [number, number],
): number {
  const radians = (degrees: number) => (degrees * Math.PI) / 180;
  const [longitude1, latitude1] = first;
  const [longitude2, latitude2] = second;
  const deltaLatitude = radians(latitude2 - latitude1);
  const deltaLongitude = radians(longitude2 - longitude1);
  const value =
    Math.sin(deltaLatitude / 2) ** 2 +
    Math.cos(radians(latitude1)) *
      Math.cos(radians(latitude2)) *
      Math.sin(deltaLongitude / 2) ** 2;
  return 3958.7613 * 2 * Math.atan2(Math.sqrt(value), Math.sqrt(1 - value));
}

function routeHeatPoints(
  route: RouteOption,
  emphasized: boolean,
): RiskHeatPoint[] {
  if (!route.geometry.length || !route.checkpoints.length) return [];

  const cumulativeMiles = [0];
  for (let index = 1; index < route.geometry.length; index += 1) {
    cumulativeMiles.push(
      cumulativeMiles[index - 1] +
        distanceMiles(route.geometry[index - 1], route.geometry[index]),
    );
  }

  const measuredLength = cumulativeMiles[cumulativeMiles.length - 1];
  if (!measuredLength) return [];

  const points: RiskHeatPoint[] = [];
  let nextSample = 0;
  let checkpointIndex = 0;
  for (let index = 0; index < route.geometry.length; index += 1) {
    const distance = (cumulativeMiles[index] / measuredLength) * route.distance_miles;
    if (distance < nextSample && index !== route.geometry.length - 1) continue;

    while (
      checkpointIndex < route.checkpoints.length - 1 &&
      route.checkpoints[checkpointIndex + 1].distance_miles <= distance
    ) {
      checkpointIndex += 1;
    }

    const [longitude, latitude] = route.geometry[index];
    const risk = route.checkpoints[checkpointIndex].risk;
    points.push({
      latitude,
      longitude,
      color: riskColors[risk],
      rank: riskRank[risk],
      weight: emphasized ? 1 : 0.5,
    });
    nextSample = distance + HEAT_SAMPLE_MILES;
  }
  return points;
}

function routeRiskSegments(route: RouteOption): RiskCorridorSegment[] {
  if (!route.geometry.length || !route.checkpoints.length) return [];

  const cumulativeMiles = [0];
  for (let index = 1; index < route.geometry.length; index += 1) {
    cumulativeMiles.push(
      cumulativeMiles[index - 1] +
        distanceMiles(route.geometry[index - 1], route.geometry[index]),
    );
  }

  const measuredLength = cumulativeMiles[cumulativeMiles.length - 1];
  if (!measuredLength) return [];

  const segments: RiskCorridorSegment[] = [];
  let checkpointIndex = 0;
  let currentRisk = route.checkpoints[0].risk;
  let positions: MapPosition[] = [
    [route.geometry[0][1], route.geometry[0][0]],
  ];

  for (let index = 1; index < route.geometry.length; index += 1) {
    const distance = (cumulativeMiles[index] / measuredLength) * route.distance_miles;
    while (
      checkpointIndex < route.checkpoints.length - 1 &&
      route.checkpoints[checkpointIndex + 1].distance_miles <= distance
    ) {
      checkpointIndex += 1;
    }

    const nextPosition: MapPosition = [
      route.geometry[index][1],
      route.geometry[index][0],
    ];
    const nextRisk = route.checkpoints[checkpointIndex].risk;
    if (nextRisk !== currentRisk) {
      positions.push(nextPosition);
      if (positions.length > 1) segments.push({ risk: currentRisk, positions });
      positions = [
        [route.geometry[index - 1][1], route.geometry[index - 1][0]],
        nextPosition,
      ];
      currentRisk = nextRisk;
    } else {
      positions.push(nextPosition);
    }
  }

  if (positions.length > 1) segments.push({ risk: currentRisk, positions });
  return segments;
}

function WeatherHeatmap({
  routes,
  selectedRouteId,
}: {
  routes: RouteOption[];
  selectedRouteId: string | null;
}) {
  const map = useMap();
  const heatPoints = useMemo(
    () =>
      routes.flatMap((route) =>
        routeHeatPoints(route, route.id === selectedRouteId),
      ),
    [routes, selectedRouteId],
  );

  useEffect(() => {
    if (!heatPoints.length) return undefined;

    // Its own pane keeps the heat surface under the route lines and markers.
    if (!map.getPane(HEAT_PANE)) {
      const pane = map.createPane(HEAT_PANE);
      pane.style.zIndex = "350";
      pane.style.pointerEvents = "none";
    }
    const layer = createRiskHeatLayer(heatPoints, { pane: HEAT_PANE });
    map.addLayer(layer);
    return () => {
      map.removeLayer(layer);
    };
  }, [heatPoints, map]);

  return null;
}

function MapBounds({ routes }: { routes: RouteOption[] }) {
  const map = useMap();
  const fittedGeometryRef = useRef("");

  useEffect(() => {
    const geometryKey = routes
      .map((route) => {
        const first = route.geometry[0]?.join(",") ?? "";
        const last = route.geometry[route.geometry.length - 1]?.join(",") ?? "";
        return `${route.id}:${route.geometry.length}:${first}:${last}`;
      })
      .join("|");
    if (geometryKey === fittedGeometryRef.current) return;
    fittedGeometryRef.current = geometryKey;

    const points = routes.flatMap((route) =>
      route.geometry.map(([longitude, latitude]) => [latitude, longitude] as [number, number]),
    );
    if (points.length) map.fitBounds(points, { padding: [48, 48], maxZoom: 7 });
  }, [map, routes]);

  return null;
}

function RouteMapComponent({
  routes,
  selectedRouteId,
}: {
  routes: RouteOption[];
  selectedRouteId: string | null;
}) {
  const riskSegments = useMemo(
    () =>
      routes.flatMap((route) =>
        routeRiskSegments(route).map((segment, index) => ({
          ...segment,
          key: `${route.id}-${index}`,
          routeId: route.id,
        })),
      ),
    [routes],
  );

  return (
    <MapContainer
      center={[39.5, -98.35]}
      zoom={4}
      preferCanvas
      scrollWheelZoom
      className="map-canvas"
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <WeatherHeatmap routes={routes} selectedRouteId={selectedRouteId} />
      {riskSegments.map((segment) => {
        const isSelected = segment.routeId === selectedRouteId;
        return (
          <Polyline
            key={segment.key}
            positions={segment.positions}
            pathOptions={{
              color: riskColors[segment.risk],
              weight: isSelected ? 15 : 11,
              opacity: isSelected ? 0.48 : 0.28,
              lineCap: "round",
              lineJoin: "round",
            }}
            interactive={false}
          />
        );
      })}
      {routes.map((route, index) => {
        const isSelected = route.id === selectedRouteId;
        const positions = route.geometry.map(([longitude, latitude]) => [
          latitude,
          longitude,
        ] as [number, number]);
        return (
          <Polyline
            key={route.id}
            positions={positions}
            pathOptions={{
              color: routeColors[index % routeColors.length],
              weight: isSelected ? 6 : 3,
              opacity: isSelected ? 0.94 : 0.42,
            }}
          />
        );
      })}
      {routes.map((route) =>
        route.checkpoints.map((checkpoint, index) => {
          const color = riskColors[checkpoint.risk];
          const isSelected = route.id === selectedRouteId;
          return (
            <CircleMarker
              key={`${route.id}-${index}`}
              center={[checkpoint.latitude, checkpoint.longitude]}
              radius={isSelected ? 7 : 5}
              pathOptions={{
                color,
                fillColor: color,
                fillOpacity: isSelected ? 0.95 : 0.72,
                opacity: 0.95,
                weight: isSelected ? 2 : 1,
              }}
            >
              <Popup>
                <strong>{route.name} · {riskLabels[checkpoint.risk]} risk</strong>
                <br />
                Mile {formatNumber(checkpoint.distance_miles)} · ETA{" "}
                {formatTime(checkpoint.eta)}
                <br />
                Wind {Math.round(checkpoint.weather.wind_mph)} mph · Rain{" "}
                {checkpoint.weather.rain_in_hr.toFixed(2)} in/hr · Snow{" "}
                {checkpoint.weather.snow_in_hr.toFixed(2)} in/hr
              </Popup>
            </CircleMarker>
          );
        }),
      )}
      {routes.length > 0 && <MapBounds routes={routes} />}
    </MapContainer>
  );
}

export const RouteMap = memo(RouteMapComponent);
