import json
import time
import urllib.error
import urllib.request


USER_AGENT = "WeatherRouteDemo/1.0 (weather-aware truck routing assessment)"
MAX_RATE_LIMIT_RETRIES = 2
MAX_RETRY_AFTER_SECONDS = 5


class ProviderError(Exception):
    pass


def get_json(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")[:240]
            if error.code == 429 and attempt < MAX_RATE_LIMIT_RETRIES:
                retry_after = error.headers.get("Retry-After") if error.headers else None
                try:
                    delay = float(retry_after)
                except (TypeError, ValueError):
                    delay = 2**attempt
                time.sleep(min(max(delay, 0), MAX_RETRY_AFTER_SECONDS))
                continue
            raise ProviderError(
                f"A weather or routing provider returned HTTP {error.code}: {detail}"
            ) from error
        except (urllib.error.URLError, TimeoutError) as error:
            raise ProviderError(
                "A weather or routing provider could not be reached. Check the connection and try again."
            ) from error
        except json.JSONDecodeError as error:
            raise ProviderError("A weather or routing provider returned invalid data.") from error
