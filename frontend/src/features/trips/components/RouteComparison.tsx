import { memo, type CSSProperties } from "react";
import type { RiskLevel, RouteOption } from "../types";
import { formatDuration, formatNumber, formatTime } from "../utils/format";

const routeColors = ["#27c5a5", "#ffb454", "#8e9cff"];
const riskLabels: Record<RiskLevel, string> = {
  low: "Low",
  moderate: "Moderate",
  high: "High",
  severe: "Severe",
  no_travel: "No travel",
};

interface RouteComparisonProps {
  routes: RouteOption[];
  origin: string;
  destination: string;
  selectedRouteId: string | null;
  onSelectRoute: (routeId: string) => void;
}

function RiskPill({ risk }: { risk: RiskLevel }) {
  return (
    <span className={`risk-pill risk-${risk}`}>
      <i />
      {riskLabels[risk]}
    </span>
  );
}

function RouteCard({
  route,
  index,
  isSelected,
  onSelect,
}: {
  route: RouteOption;
  index: number;
  isSelected: boolean;
  onSelect: () => void;
}) {
  const color = routeColors[index % routeColors.length];
  return (
    <button
      type="button"
      className={`route-card w-full rounded-md border border-white/10 bg-[#14232d] p-3 text-left transition hover:bg-[#182b36]${isSelected ? " selected" : ""}`}
      onClick={onSelect}
      aria-pressed={isSelected}
      style={{ "--route-color": color } as CSSProperties}
    >
      <div className="route-card-top flex items-center justify-between gap-2">
        <div className="route-name-wrap flex min-w-0 items-center gap-2">
          <span className="route-swatch" />
          <span className="route-name truncate">{route.name}</span>
          {route.recommended && <span className="best-tag">BEST</span>}
        </div>
        <span className={`risk-summary risk-${route.summary.dominant_risk}`}>
          {riskLabels[route.summary.dominant_risk]}
        </span>
      </div>
      <div className="route-stats flex justify-between">
        <span>{formatNumber(route.distance_miles)} mi</span>
        <span>{formatDuration(route.duration_seconds)}</span>
        <span>{formatTime(route.eta)}</span>
      </div>
      <div className="route-card-bottom flex flex-wrap gap-x-3 gap-y-2">
        <span>{formatNumber(route.summary.severe_miles)} severe mi</span>
        <span>{formatNumber(route.summary.high_miles)} high mi</span>
        {route.summary.no_travel_miles > 0 && (
          <span className="no-travel-count">
            {formatNumber(route.summary.no_travel_miles)} no-travel mi
          </span>
        )}
      </div>
    </button>
  );
}

function RouteComparisonComponent({
  routes,
  origin,
  destination,
  selectedRouteId,
  onSelectRoute,
}: RouteComparisonProps) {
  const selectedRoute = routes.find((route) => route.id === selectedRouteId);

  return (
    <section className="routes-section mt-6" aria-label="Route options">
      <div className="section-heading routes-heading mb-2 flex items-center gap-2">
        <span className="step-number">02</span>
        <span>Route comparison</span>
        <span className="route-count ml-auto">{routes.length} OPTIONS</span>
      </div>
      <p className="route-endpoints mb-2 ml-7 truncate">
        {origin} <span>→</span> {destination}
      </p>
      <div className="space-y-2">
        {routes.map((route, index) => (
          <RouteCard
            key={route.id}
            route={route}
            index={index}
            isSelected={route.id === selectedRouteId}
            onSelect={() => onSelectRoute(route.id)}
          />
        ))}
      </div>
      {routes.length < 3 && (
        <p className="provider-note">
          The routing provider returned {routes.length} viable alternatives for this trip.
        </p>
      )}

      {selectedRoute && (
        <div className="selected-detail mt-4">
          <div className="detail-heading flex justify-between">
            <span>CHECKPOINT CONDITIONS</span>
            <span>{selectedRoute.checkpoints.length} stops</span>
          </div>
          <div className="checkpoint-list mt-2 border-t border-white/10">
            {selectedRoute.checkpoints.map((checkpoint, index) => (
              <div
                className="checkpoint-row grid min-h-[39px] grid-cols-[50px_minmax(0,1fr)_46px] items-center gap-2"
                key={`${index}-${checkpoint.distance_miles}`}
              >
                <span className="checkpoint-mile">
                  {formatNumber(checkpoint.distance_miles)}
                  <small>mi</small>
                </span>
                <span className="checkpoint-weather flex min-w-0 items-center justify-between gap-1">
                  <RiskPill risk={checkpoint.risk} />
                  <small>{formatTime(checkpoint.eta)}</small>
                </span>
                <span className="checkpoint-wind">
                  {Math.round(checkpoint.weather.wind_mph)}
                  <small> mph</small>
                </span>
              </div>
            ))}
          </div>
          <p className="risk-note">
            Risk uses each checkpoint’s estimated arrival weather. The forecast slider shifts the weather check.
          </p>
          <details className="directions-panel mt-4">
            <summary className="flex cursor-pointer items-center justify-between">
              <span>TURN-BY-TURN DIRECTIONS</span>
              <span>{selectedRoute.directions.length} turns</span>
            </summary>
            <ol className="directions-list mt-2 max-h-72 overflow-y-auto">
              {selectedRoute.directions.map((direction, index) => (
                <li
                  className="direction-row grid grid-cols-[48px_minmax(0,1fr)_44px] items-start gap-2"
                  key={`${selectedRoute.id}-direction-${index}`}
                >
                  <span className="direction-time">{formatTime(direction.eta)}</span>
                  <span className="direction-instruction">{direction.instruction}</span>
                  <span className="direction-distance">
                    {formatNumber(direction.distance_miles)} mi
                  </span>
                </li>
              ))}
            </ol>
          </details>
        </div>
      )}
    </section>
  );
}

export const RouteComparison = memo(RouteComparisonComponent);
