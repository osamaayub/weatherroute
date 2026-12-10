export type RiskLevel = "low" | "moderate" | "high" | "severe" | "no_travel";

export interface TripFormValues {
  origin: string;
  destination: string;
  departure_at: string;
  load_weight_lb: string;
  interval_miles: string;
}

export interface TripRequest {
  origin: string;
  destination: string;
  departure_at: string;
  load_weight_lb: number;
  interval_miles: number;
  forecast_offset_hours: number;
}

export interface CheckpointWeather {
  wind_mph: number;
  rain_in_hr: number;
  snow_in_hr: number;
}

export interface RouteCheckpoint {
  distance_miles: number;
  latitude: number;
  longitude: number;
  eta: string;
  forecast_at: string;
  weather: CheckpointWeather;
  risk: RiskLevel;
}

export interface RouteSummary {
  low_miles: number;
  moderate_miles: number;
  high_miles: number;
  severe_miles: number;
  no_travel_miles: number;
  average_risk: number;
  dominant_risk: RiskLevel;
}

export interface DrivingDirection {
  instruction: string;
  distance_miles: number;
  duration_seconds: number;
  eta: string;
  latitude: number;
  longitude: number;
}

export type RouteCoordinate = [longitude: number, latitude: number];

export interface RouteOption {
  id: string;
  name: string;
  distance_miles: number;
  duration_seconds: number;
  eta: string;
  geometry: RouteCoordinate[];
  checkpoints: RouteCheckpoint[];
  directions: DrivingDirection[];
  summary: RouteSummary;
  recommended?: boolean;
}

export interface TripAnalysis {
  origin_label: string;
  destination_label: string;
  checkpoint_interval_miles: number;
  forecast_offset_hours: number;
  routes: RouteOption[];
}

export interface RouteForecastUpdate {
  id: string;
  distance_miles: number;
  duration_seconds: number;
  checkpoints: RouteCheckpoint[];
  summary: RouteSummary;
  recommended: boolean;
}

export interface TripForecastResponse {
  forecast_offset_hours: number;
  routes: RouteForecastUpdate[];
}
