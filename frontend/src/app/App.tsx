import { memo, useCallback, useState, type ChangeEvent } from "react";
import { BrandHeader } from "./BrandHeader";
import { MapPanel } from "./MapPanel";
import {
  RouteComparison,
  TripForm,
  useTripAnalysis,
  localDateTime,
} from "../features/trips";
import type { TripFormValues, TripRequest } from "../features/trips";

function AppComponent() {
  const [form, setForm] = useState<TripFormValues>({
    origin: "Chicago, IL",
    destination: "Denver, CO",
    departure_at: localDateTime(),
    load_weight_lb: "24000",
    interval_miles: "25",
  });
  const [forecastOffset, setForecastOffset] = useState(0);
  const [selectedRouteId, setSelectedRouteId] = useState<string | null>(null);
  const { analysis, error, isLoading, submitTrip: analyze, retry } =
    useTripAnalysis(forecastOffset);

  const updateForm = useCallback(
    (event: ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
      const { name, value } = event.target;
      setForm((current) => ({ ...current, [name]: value }));
    },
    [],
  );
  const updateDeparture = useCallback((value: string) => {
    setForm((current) => ({ ...current, departure_at: value }));
  }, []);

  const submitTrip = useCallback(
    (query: TripRequest) => {
      setSelectedRouteId(null);
      setForecastOffset(0);
      analyze(query, 0);
    },
    [analyze],
  );

  const selectRoute = useCallback((routeId: string) => {
    setSelectedRouteId(routeId);
  }, []);
  const retryAnalysis = useCallback(
    () => retry(forecastOffset),
    [retry, forecastOffset],
  );

  const selectedRoute =
    analysis?.routes.find((route) => route.id === selectedRouteId) ??
    analysis?.routes.find((route) => route.recommended) ??
    analysis?.routes[0];

  return (
    <main className="app-shell flex min-h-screen flex-col bg-[#0b1720]">
      <BrandHeader />
      <div className="workspace grid min-h-0 flex-1 grid-cols-1 lg:grid-cols-[398px_minmax(0,1fr)]">
        <aside className="sidebar z-[2] overflow-y-auto border-r border-white/10 bg-[#101e28] px-6 py-7">
          <div className="intro mb-6">
            <p className="eyebrow">PLAN WITH CONFIDENCE</p>
            <h1>Safer miles<br />start here.</h1>
            <p className="intro-copy">
              Compare the weather along your route before the wheels turn.
            </p>
          </div>
          <TripForm
            values={form}
            isLoading={isLoading}
            onChange={updateForm}
            onDepartureChange={updateDeparture}
            onSubmit={submitTrip}
          />
          {analysis && (
            <RouteComparison
              routes={analysis.routes}
              origin={analysis.origin_label}
              destination={analysis.destination_label}
              selectedRouteId={selectedRoute?.id ?? null}
              onSelectRoute={selectRoute}
            />
          )}
        </aside>
        <MapPanel
          routes={analysis?.routes ?? []}
          selectedRouteId={selectedRoute?.id ?? null}
          checkpointInterval={analysis?.checkpoint_interval_miles ?? null}
          forecastOffset={forecastOffset}
          isLoading={isLoading}
          error={error}
          onSelectRoute={selectRoute}
          onForecastChange={setForecastOffset}
          onRetry={retryAnalysis}
        />
      </div>
    </main>
  );
}

export const App = memo(AppComponent);
