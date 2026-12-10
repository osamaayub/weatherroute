import type {
  TripAnalysis,
  TripForecastResponse,
  TripRequest,
} from "../types";
import { postJson } from "../../../lib";

function isTripAnalysis(value: unknown): value is TripAnalysis {
  if (typeof value !== "object" || value === null || !("routes" in value)) {
    return false;
  }
  return (
    Array.isArray(value.routes) &&
    value.routes.length === 3 &&
    "origin_label" in value &&
    typeof value.origin_label === "string" &&
    "destination_label" in value &&
    typeof value.destination_label === "string" &&
    "checkpoint_interval_miles" in value &&
    typeof value.checkpoint_interval_miles === "number"
  );
}

export async function analyzeTrip(
  trip: TripRequest,
  signal?: AbortSignal,
): Promise<TripAnalysis> {
  const body = await postJson("/api/trips/analyze/", trip, signal);

  if (!isTripAnalysis(body)) {
    throw new Error("The server returned trip data in an unexpected format.");
  }
  return body;
}

function isTripForecastResponse(value: unknown): value is TripForecastResponse {
  if (
    typeof value !== "object" ||
    value === null ||
    !("routes" in value) ||
    !("forecast_offset_hours" in value) ||
    typeof value.forecast_offset_hours !== "number"
  ) {
    return false;
  }

  return (
    Array.isArray(value.routes) &&
    value.routes.length === 3 &&
    value.routes.every(
      (route) =>
        typeof route === "object" &&
        route !== null &&
        "id" in route &&
        typeof route.id === "string" &&
        "checkpoints" in route &&
        Array.isArray(route.checkpoints) &&
        "summary" in route &&
        typeof route.summary === "object" &&
        route.summary !== null &&
        "recommended" in route &&
        typeof route.recommended === "boolean",
    )
  );
}

export async function refreshTripForecast(
  analysis: TripAnalysis,
  loadWeightLb: number,
  forecastOffsetHours: number,
  signal?: AbortSignal,
): Promise<TripForecastResponse> {
  const body = await postJson(
    "/api/trips/forecast/",
    {
      load_weight_lb: loadWeightLb,
      forecast_offset_hours: forecastOffsetHours,
      routes: analysis.routes.map((route) => ({
        id: route.id,
        distance_miles: route.distance_miles,
        duration_seconds: route.duration_seconds,
        checkpoints: route.checkpoints.map(
          ({ distance_miles, latitude, longitude, eta }) => ({
            distance_miles,
            latitude,
            longitude,
            eta,
          }),
        ),
      })),
    },
    signal,
  );

  if (!isTripForecastResponse(body)) {
    throw new Error("The server returned forecast data in an unexpected format.");
  }
  return body;
}
