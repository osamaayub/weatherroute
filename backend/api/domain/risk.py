from typing import Literal, Sequence, TypedDict


RiskLevel = Literal["low", "moderate", "high", "severe", "no_travel"]
RISK_RANK = {"low": 1, "moderate": 2, "high": 3, "severe": 4, "no_travel": 5}


class RiskCheckpoint(TypedDict):
    distance_miles: float
    risk: RiskLevel


def classify_weather(
    wind_mph: float,
    rain_in_hr: float,
    snow_in_hr: float,
    load_weight_lb: float,
) -> RiskLevel:
    if wind_mph >= 55:
        wind_risk = "no_travel"
    elif wind_mph >= 45:
        wind_risk = "no_travel" if load_weight_lb > 30000 else "severe"
    elif wind_mph >= 35:
        wind_risk = "severe" if load_weight_lb > 40000 else "high"
    elif wind_mph >= 25:
        wind_risk = "moderate"
    else:
        wind_risk = "low"

    if rain_in_hr > 1:
        rain_risk = "no_travel"
    elif rain_in_hr >= 0.5:
        rain_risk = "severe"
    elif rain_in_hr >= 0.25:
        rain_risk = "high"
    elif rain_in_hr >= 0.1:
        rain_risk = "moderate"
    else:
        rain_risk = "low"

    if snow_in_hr > 3:
        snow_risk = "no_travel"
    elif snow_in_hr >= 2:
        snow_risk = "severe"
    elif snow_in_hr >= 1:
        snow_risk = "high"
    elif snow_in_hr >= 0.5:
        snow_risk = "moderate"
    else:
        snow_risk = "low"

    return max((wind_risk, rain_risk, snow_risk), key=RISK_RANK.get)


def summarize_route(
    checkpoints: Sequence[RiskCheckpoint],
    route_miles: float,
) -> dict[str, float | RiskLevel]:
    miles_by_risk = {risk: 0.0 for risk in RISK_RANK}
    weighted_risk = 0.0
    for index, checkpoint in enumerate(checkpoints[:-1]):
        segment_miles = checkpoints[index + 1]["distance_miles"] - checkpoint["distance_miles"]
        risk = checkpoint["risk"]
        miles_by_risk[risk] += segment_miles
        weighted_risk += RISK_RANK[risk] * segment_miles

    dominant_risk = max(
        (point["risk"] for point in checkpoints),
        key=RISK_RANK.get,
        default="low",
    )
    average_risk = weighted_risk / route_miles if route_miles else RISK_RANK["low"]
    return {
        "low_miles": round(miles_by_risk["low"], 1),
        "moderate_miles": round(miles_by_risk["moderate"], 1),
        "high_miles": round(miles_by_risk["high"], 1),
        "severe_miles": round(miles_by_risk["severe"], 1),
        "no_travel_miles": round(miles_by_risk["no_travel"], 1),
        "average_risk": round(average_risk, 3),
        "dominant_risk": dominant_risk,
    }
