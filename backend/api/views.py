import json

from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .providers.common import ProviderError
from .serializers import parse_trip_analysis_request, parse_trip_forecast_request
from .services import analyze_trip_data, refresh_trip_forecast_data


def health(request: HttpRequest) -> JsonResponse:
    return JsonResponse({"status": "ok"})


@csrf_exempt
def analyze_trip(request: HttpRequest) -> JsonResponse:
    if request.method != "POST":
        return JsonResponse({"error": "Use POST to analyze a trip."}, status=405)

    try:
        try:
            request_data = json.loads(request.body)
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise ValueError("Request body must be valid JSON.") from error
        payload = parse_trip_analysis_request(request_data)
        result = analyze_trip_data(
            origin=payload.origin,
            destination=payload.destination,
            departure_at=payload.departure_at,
            load_weight_lb=payload.load_weight_lb,
            interval_miles=payload.interval_miles,
            forecast_offset_hours=payload.forecast_offset_hours,
        )
        return JsonResponse(result)
    except (ValueError, TypeError, KeyError) as error:
        return JsonResponse({"error": str(error)}, status=400)
    except ProviderError as error:
        return JsonResponse({"error": str(error)}, status=502)


@csrf_exempt
def refresh_trip_forecast(request: HttpRequest) -> JsonResponse:
    if request.method != "POST":
        return JsonResponse({"error": "Use POST to refresh the forecast."}, status=405)

    try:
        try:
            request_data = json.loads(request.body)
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise ValueError("Request body must be valid JSON.") from error
        payload = parse_trip_forecast_request(request_data)
        result = refresh_trip_forecast_data(payload)
        return JsonResponse(result)
    except (ValueError, TypeError, KeyError) as error:
        return JsonResponse({"error": str(error)}, status=400)
    except ProviderError as error:
        return JsonResponse({"error": str(error)}, status=502)
