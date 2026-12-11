import { useCallback, useEffect, useRef, useState } from "react";
import { useDebouncedValue } from "../../../hooks";
import { analyzeTrip, refreshTripForecast } from "../api";
import { cacheTripAnalysis, getCachedTripAnalysis } from "../api/tripAnalysisCache";
import type { TripAnalysis, TripRequest } from "../types";
import type { TripForecastResponse } from "../types";

interface TripAnalysisState {
  analysis: TripAnalysis | null;
  error: string;
  isLoading: boolean;
  submitTrip: (query: TripRequest, forecastOffset: number) => void;
  retry: (forecastOffset: number) => void;
}

function mergeForecastUpdate(
  analysis: TripAnalysis,
  update: TripForecastResponse,
): TripAnalysis {
  const routesById = new Map(analysis.routes.map((route) => [route.id, route]));
  const routes = update.routes.map((routeUpdate) => {
    const route = routesById.get(routeUpdate.id);
    if (!route) {
      throw new Error("The server returned forecast data for an unknown route.");
    }
    return {
      ...route,
      checkpoints: routeUpdate.checkpoints,
      summary: routeUpdate.summary,
      recommended: routeUpdate.recommended,
    };
  });

  if (routes.length !== analysis.routes.length) {
    throw new Error("The server returned an incomplete forecast update.");
  }

  return {
    ...analysis,
    forecast_offset_hours: update.forecast_offset_hours,
    routes,
  };
}

export function useTripAnalysis(forecastOffset: number): TripAnalysisState {
  const debouncedForecastOffset = useDebouncedValue(forecastOffset, 500);
  const [analysis, setAnalysis] = useState<TripAnalysis | null>(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const lastQueryRef = useRef<TripRequest | null>(null);
  const requestRef = useRef<AbortController | null>(null);
  const lastForecastOffsetRef = useRef<number | null>(null);

  const runAnalysis = useCallback(
    async (query: TripRequest, offset: number) => {
      requestRef.current?.abort();
      requestRef.current = null;
      const cachedAnalysis = getCachedTripAnalysis(query, offset);
      if (cachedAnalysis) {
        setAnalysis(cachedAnalysis);
        setError("");
        setIsLoading(false);
        return;
      }

      const controller = new AbortController();
      requestRef.current = controller;
      setIsLoading(true);
      setError("");

      try {
        const result = await analyzeTrip(
          { ...query, forecast_offset_hours: offset },
          controller.signal,
        );
        cacheTripAnalysis(query, offset, result);
        setAnalysis(result);
      } catch (requestError: unknown) {
        if (
          !(requestError instanceof DOMException && requestError.name === "AbortError")
        ) {
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Unable to analyze this trip.",
          );
          setAnalysis(null);
        }
      } finally {
        if (requestRef.current === controller) {
          setIsLoading(false);
        }
      }
    },
    [],
  );

  const runForecastRefresh = useCallback(
    async (query: TripRequest, currentAnalysis: TripAnalysis, offset: number) => {
      requestRef.current?.abort();
      requestRef.current = null;
      const cachedAnalysis = getCachedTripAnalysis(query, offset);
      if (cachedAnalysis) {
        setAnalysis(cachedAnalysis);
        setError("");
        setIsLoading(false);
        return;
      }

      const controller = new AbortController();
      requestRef.current = controller;
      setIsLoading(true);
      setError("");

      try {
        const forecast = await refreshTripForecast(
          currentAnalysis,
          query.load_weight_lb,
          offset,
          controller.signal,
        );
        const updatedAnalysis = mergeForecastUpdate(currentAnalysis, forecast);
        cacheTripAnalysis(query, offset, updatedAnalysis);
        setAnalysis(updatedAnalysis);
      } catch (requestError: unknown) {
        if (
          !(requestError instanceof DOMException && requestError.name === "AbortError")
        ) {
          // Keep the routes on screen. A failed forecast hour should not throw
          // away a trip that was already analysed; the user can retry.
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Unable to update this forecast.",
          );
        }
      } finally {
        if (requestRef.current === controller) {
          setIsLoading(false);
        }
      }
    },
    [],
  );

  useEffect(() => {
    if (lastForecastOffsetRef.current === debouncedForecastOffset) {
      return undefined;
    }

    if (!lastQueryRef.current || !analysis) return undefined;
    lastForecastOffsetRef.current = debouncedForecastOffset;
    const query = lastQueryRef.current;
    void runForecastRefresh(query, analysis, debouncedForecastOffset);
  }, [analysis, debouncedForecastOffset, runForecastRefresh]);

  useEffect(
    () => () => {
      requestRef.current?.abort();
    },
    [],
  );

  const submit = useCallback(
    (query: TripRequest, offset: number) => {
      lastQueryRef.current = query;
      lastForecastOffsetRef.current = offset;
      setAnalysis(null);
      setError("");
      void runAnalysis(query, offset);
    },
    [runAnalysis],
  );

  const retry = useCallback(
    (offset: number) => {
      const query = lastQueryRef.current;
      if (!query) return;
      lastForecastOffsetRef.current = offset;
      if (analysis) {
        void runForecastRefresh(query, analysis, offset);
      } else {
        void runAnalysis(query, offset);
      }
    },
    [analysis, runAnalysis, runForecastRefresh],
  );

  return { analysis, error, isLoading, submitTrip: submit, retry };
}
