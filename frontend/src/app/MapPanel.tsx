import { lazy, Suspense, type ChangeEvent, type CSSProperties } from "react";
import type { RiskLevel, RouteOption } from "../features/trips";
import { formatDuration, formatNumber, formatTime } from "../features/trips";

const RouteMap = lazy(() =>
  import("../features/map").then((module) => ({ default: module.RouteMap })),
);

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
const riskLevels: RiskLevel[] = ["low", "moderate", "high", "severe", "no_travel"];
const routeColors = ["#27c5a5", "#ffb454", "#8e9cff"];

interface MapPanelProps {
  routes: RouteOption[];
  selectedRouteId: string | null;
  checkpointInterval: number | null;
  forecastOffset: number;
  isLoading: boolean;
  error: string;
  onSelectRoute: (routeId: string) => void;
  onForecastChange: (offset: number) => void;
  onRetry: () => void;
}

function MapRouteSummaries({
  routes,
  selectedRouteId,
  onSelectRoute,
}: {
  routes: RouteOption[];
  selectedRouteId: string | null;
  onSelectRoute: (routeId: string) => void;
}) {
  return (
    <section className="map-route-summaries" aria-label="Route summaries on map">
      <h2>Route summaries</h2>
      <div className="map-route-summary-list">
        {routes.map((route, index) => (
          <button
            key={route.id}
            type="button"
            className={`map-route-summary${route.id === selectedRouteId ? " selected" : ""}`}
            style={{ "--route-color": routeColors[index % routeColors.length] } as CSSProperties}
            aria-pressed={route.id === selectedRouteId}
            onClick={() => onSelectRoute(route.id)}
          >
            <span className="map-route-summary-heading">
              <strong>{route.name}</strong>
              {route.recommended && <span className="best-tag">BEST</span>}
            </span>
            <span className="map-route-summary-stats">
              {formatNumber(route.distance_miles)} mi · {formatDuration(route.duration_seconds)} · ETA {formatTime(route.eta)}
            </span>
            <span className="map-route-summary-risk">
              Low {formatNumber(route.summary.low_miles)} · Moderate {formatNumber(route.summary.moderate_miles)}
            </span>
            <span className="map-route-summary-risk">
              High {formatNumber(route.summary.high_miles)} · Severe {formatNumber(route.summary.severe_miles)} · No travel {formatNumber(route.summary.no_travel_miles)} mi
            </span>
            <span className="map-route-summary-average">
              Average risk {route.summary.average_risk.toFixed(2)} / 5
            </span>
          </button>
        ))}
      </div>
    </section>
  );
}

function EmptyMapMessage({
  isLoading,
  error,
  onTryAgain,
}: {
  isLoading: boolean;
  error: string;
  onTryAgain: () => void;
}) {
  return (
    <div className="map-empty">
      <div className="empty-compass">
        <span className="compass-cross">+</span>
        <span className="compass-dot" />
      </div>
      {isLoading ? (
        <>
          <h2>Reading the road ahead</h2>
          <p>Finding route alternatives and checking forecast conditions.</p>
        </>
      ) : error ? (
        <>
          <h2>Route check couldn’t finish</h2>
          <p>{error}</p>
          <button type="button" className="retry-button" onClick={onTryAgain}>
            Try again
          </button>
        </>
      ) : (
        <>
          <h2>Your route, with the weather in view</h2>
          <p>Enter a trip to compare three distinct routes before you roll.</p>
          <span className="map-hint">Routes · checkpoint forecasts · road risk</span>
        </>
      )}
    </div>
  );
}

export function MapPanel({
  routes,
  selectedRouteId,
  checkpointInterval,
  forecastOffset,
  isLoading,
  error,
  onSelectRoute,
  onForecastChange,
  onRetry,
}: MapPanelProps) {
  const hasRoutes = routes.length > 0;

  function handleForecastChange(event: ChangeEvent<HTMLInputElement>) {
    onForecastChange(Number(event.target.value));
  }

  return (
    <section className="map-panel flex min-h-0 min-w-0 flex-col" aria-label="Route map">
      <div className="map-toolbar flex min-h-[62px] items-center justify-between gap-3 border-b border-white/10 bg-[#111f29] px-6">
        <div className="map-title flex items-center gap-2.5">
          <span className="map-title-icon">⌖</span>
          <div>
            <strong>{hasRoutes ? "Weather corridor" : "Route overview"}</strong>
            <span>
              {hasRoutes
                ? `Heatmap across ${routes.length} routes · ${checkpointInterval} mi checkpoints`
                : "Your route intelligence, at a glance"}
            </span>
          </div>
        </div>
        {hasRoutes && (
          <div className="heatmap-label" aria-label="Weather risk heatmap for all routes">
            <span className="heatmap-gradient" />
            <span>WEATHER HEATMAP</span>
          </div>
        )}
        <div className="map-legend flex flex-wrap items-center justify-end gap-3">
          {riskLevels.map((risk) => (
            <span key={risk}>
              <i style={{ backgroundColor: riskColors[risk] }} />
              {riskLabels[risk]}
            </span>
          ))}
        </div>
      </div>

      <div className="map-stage relative min-h-[360px] flex-1 overflow-hidden bg-slate-200">
        {hasRoutes && (
          <Suspense fallback={<div className="map-loading-placeholder" aria-label="Loading interactive map" />}>
            <RouteMap routes={routes} selectedRouteId={selectedRouteId} />
          </Suspense>
        )}
        {hasRoutes && (
          <MapRouteSummaries
            routes={routes}
            selectedRouteId={selectedRouteId}
            onSelectRoute={onSelectRoute}
          />
        )}
        {!hasRoutes && (
          <EmptyMapMessage isLoading={isLoading} error={error} onTryAgain={onRetry} />
        )}
        {hasRoutes && error && !isLoading && (
          <div
            className="absolute top-3 right-3 z-[500] flex max-w-[min(420px,calc(100%-24px))] items-center gap-2.5 rounded-[5px] border border-[#ee5e6880] bg-[#2a141ae8] px-2.5 py-2 text-[11px] text-[#f5d6d9]"
            role="alert"
          >
            <span>{error}</span>
            <button
              type="button"
              className="flex-none rounded border border-[#ee5e68] px-2 py-1 font-semibold text-white"
              onClick={onRetry}
            >
              Try again
            </button>
          </div>
        )}
        {hasRoutes && isLoading && (
          <div className="map-refreshing">
            <span className="button-spinner" /> Updating forecast
          </div>
        )}
        {hasRoutes && (
          <div className="map-attribution-note">
            Route data © OSRM contributors · Map © OpenStreetMap
          </div>
        )}
      </div>

      {hasRoutes ? (
        <div className="forecast-panel grid items-center gap-4 border-t border-white/10 bg-[#111f29] px-6 py-4">
          <div className="forecast-label flex items-center gap-2">
            <span className="forecast-icon">◷</span>
            <div>
              <strong>Forecast window</strong>
              <span>Shift conditions along the planned trip</span>
            </div>
          </div>
          <div className="forecast-slider-wrap min-w-0">
            <div className="forecast-slider-labels flex justify-between">
              <span>DEPARTURE</span>
              <span className="forecast-current">
                +{forecastOffset} <small>HRS</small>
              </span>
              <span>+48 HRS</span>
            </div>
            <input
              aria-label="Forecast hour offset"
              className="forecast-slider"
              type="range"
              min="0"
              max="48"
              step="1"
              value={forecastOffset}
              onChange={handleForecastChange}
              style={{ "--slider-progress": `${(forecastOffset / 48) * 100}%` } as CSSProperties}
            />
            <div className="forecast-ticks" aria-hidden="true">
              <i /><i /><i /><i /><i />
            </div>
          </div>
          <div className="forecast-foot">
            <span><i /> Forecast available through 48 hours</span>
            <span>Hourly forecast · Open-Meteo</span>
          </div>
        </div>
      ) : (
        <div className="map-footer">
          <span><i /> Forecast available through 48 hours</span>
          <span>Wind · Rain · Snow</span>
        </div>
      )}
    </section>
  );
}
