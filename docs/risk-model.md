# Risk model

This document is the specification for how WeatherRoute turns a forecast into a recommendation. Every rule here is implemented in `backend/api/domain/risk.py` and `backend/api/services/trip_analysis.py` and covered by tests in `backend/api/tests/`.

## 1. Inputs per checkpoint

| Input | Source | Unit after normalisation |
|---|---|---|
| Wind | Open-Meteo `wind_speed_10m`, requested in mph | mph (sustained, 10 m) |
| Rain | Open-Meteo `rain + showers`, returned in mm | in/hr (`mm / 25.4`) |
| Snow | Open-Meteo `snowfall`, returned in cm | in/hr (`cm / 2.54`) |
| Load | Request body | lb |

Open-Meteo hourly precipitation is the amount that fell during the preceding hour, so it is already a per-hour rate.

The forecast value is taken at the **nearest whole hour** to `eta + forecast_offset_hours` (minute 30 or later rounds up). Values are not interpolated.

## 2. Thresholds

| Condition | Low | Moderate | High | Severe | No Travel |
|---|---|---|---|---|---|
| Wind (mph) | < 25 | 25 to < 35 | 35 to < 45 | 45 to < 55 | ≥ 55 |
| Rain (in/hr) | < 0.10 | 0.10 to < 0.25 | 0.25 to < 0.50 | 0.50 to ≤ 1.00 | > 1.00 |
| Snow (in/hr) | < 0.5 | 0.5 to < 1.0 | 1.0 to < 2.0 | 2.0 to ≤ 3.0 | > 3.0 |

### Boundary decisions

The brief's ranges share their end points ("25-34", "0.10-0.25"). Forecast values are decimals, so each edge needs exactly one owner:

- Every lower bound is **inclusive**. 35.0 mph is High, 0.25 in/hr rain is High, 1.0 in/hr snow is High.
- The top of the Severe band is **inclusive for rain and snow** because the brief defines No Travel as strictly greater (`> 1.00`, `> 3.0`). 1.00 in/hr rain is Severe; 1.01 is No Travel.
- Wind No Travel is `≥ 55` as written in the brief.

## 3. Load rules

Load weight only affects wind.

| Wind | Load | Result |
|---|---|---|
| ≥ 55 mph | any | No Travel |
| 45 to < 55 mph | > 30,000 lb | No Travel (otherwise Severe) |
| 35 to < 45 mph | > 40,000 lb | Severe (otherwise High) |
| < 35 mph | any | Base wind band |

"More than" is literal. A load of exactly 30,000 lb in 50 mph wind is Severe, not No Travel.

## 4. Checkpoint level

```
level = max(wind_level_after_load_rules, rain_level, snow_level)
```

## 5. Checkpoint placement and mileage

Checkpoints sit at mile 0, then every `interval_miles` (10, 25 or 50), then at the destination even when the final gap is shorter.

Each checkpoint's level is applied to the road **from that checkpoint to the next one**. The destination checkpoint covers zero miles. The per-level miles therefore sum to the route length.

```
checkpoints:   0     25     50   62 (destination)
level:        Low   High   Low   Low
miles:        25    25     12     0     -> Low 37, High 25
```

## 6. Route summary

| Field | Definition |
|---|---|
| `<level>_miles` | Miles assigned to each level, rounded to 0.1 |
| `average_risk` | Distance-weighted mean on a 1 to 5 scale (Low 1 ... No Travel 5) |
| `dominant_risk` | Worst level at any checkpoint, including the destination |

## 7. Recommendation order

Routes are sorted by this tuple; the first route is recommended.

1. Fewest **No Travel** miles
2. Fewest **Severe** miles
3. Fewest **High** miles
4. Lowest `average_risk`
5. Shortest duration

The brief lists Severe first. No Travel is ranked ahead of it because otherwise a route with 50 miles of No Travel and zero Severe miles would beat a route with 5 Severe miles and no No Travel. This is stricter than the brief, never looser. See `test_recommendation.py`.

The ordering is deterministic and lexicographic. A route with 0.1 fewer Severe miles wins regardless of how much longer it takes. That is the behaviour the brief asks for; a production system would likely want a tolerance or a cost function instead.

## 8. Worked example

Load 42,000 lb. A checkpoint forecasts 41 mph wind, 0.05 in/hr rain, 1.2 in/hr snow.

| Factor | Value | Level |
|---|---|---|
| Wind base band | 41 mph | High |
| Load rule | 35 to < 45 mph and > 40,000 lb | **Severe** |
| Rain | 0.05 in/hr | Low |
| Snow | 1.2 in/hr | High |
| **Checkpoint** | | **Severe** |

With 25-mile spacing that checkpoint contributes 25 Severe miles to its route.
