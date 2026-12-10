import { useCallback, useEffect, useRef, useState } from "react";
import { useDebouncedValue } from "../../../hooks";
import { analyzeTrip } from "../api";
import { cacheTripAnalysis, getCachedTripAnalysis } from "../api/tripAnalysisCache";
import type { TripAnalysis, TripRequest } from "../types";

interface TripAnalysisState {
  analysis: TripAnalysis | null;
  error: string;
  isLoading: boolean;
  submitTrip: (query: TripRequest, forecastOffset: number) => void;
  retry: (forecastOffset: number) => void;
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

  useEffect(() => {
    if (lastForecastOffsetRef.current === debouncedForecastOffset) {
      return undefined;
    }

    if (!lastQueryRef.current) return undefined;
    lastForecastOffsetRef.current = debouncedForecastOffset;
    const query = lastQueryRef.current;
    void runAnalysis(query, debouncedForecastOffset);
  }, [debouncedForecastOffset, runAnalysis]);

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
      if (query) void runAnalysis(query, offset);
    },
    [runAnalysis],
  );

  return { analysis, error, isLoading, submitTrip: submit, retry };
}
