import type { TripAnalysis, TripRequest } from "../types";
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
