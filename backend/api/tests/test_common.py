import unittest
from io import BytesIO
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

from api.providers.common import ProviderError, get_json


URL = "https://provider.example/api"


def rate_limit_error(retry_after="0"):
    return HTTPError(
        URL,
        429,
        "Too Many Requests",
        {"Retry-After": retry_after} if retry_after is not None else {},
        BytesIO(b'{"reason":"Too many concurrent requests"}'),
    )


class ProviderRequestTests(unittest.TestCase):
    @patch("api.providers.common.time.sleep")
    @patch("api.providers.common.urllib.request.urlopen")
    def test_retries_rate_limited_request(self, urlopen, sleep):
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = b'{"ok":true}'
        urlopen.side_effect = [rate_limit_error(), response]

        result = get_json(URL)

        self.assertEqual(result, {"ok": True})
        self.assertEqual(urlopen.call_count, 2)
        sleep.assert_called_once_with(0)

    @patch("api.providers.common.time.sleep")
    @patch("api.providers.common.urllib.request.urlopen")
    def test_surfaces_error_after_bounded_rate_limit_retries(self, urlopen, sleep):
        urlopen.side_effect = [
            rate_limit_error(),
            rate_limit_error(),
            rate_limit_error(),
        ]

        with self.assertRaisesRegex(ProviderError, "HTTP 429"):
            get_json(URL)

        self.assertEqual(urlopen.call_count, 3)
        self.assertEqual(sleep.call_count, 2)


if __name__ == "__main__":
    unittest.main()
