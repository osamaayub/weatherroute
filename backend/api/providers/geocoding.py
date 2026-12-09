from functools import lru_cache
import urllib.parse

from .common import get_json


@lru_cache(maxsize=256)
def _geocode_cached(place):
    if not place:
        raise ValueError("Enter both an origin and a destination.")
    query = urllib.parse.urlencode(
        {"q": place, "format": "jsonv2", "limit": 1, "addressdetails": 1}
    )
    results = get_json(f"https://nominatim.openstreetmap.org/search?{query}")
    if not results:
        raise ValueError(f"Could not find “{place}”. Try a city and state.")
    result = results[0]
    return {
        "latitude": float(result["lat"]),
        "longitude": float(result["lon"]),
        "label": result.get("display_name", place).split(", ", 2)[0],
    }


def geocode_place(place):
    return dict(_geocode_cached(place.strip()))
