from io import BytesIO
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError

from tools.slayer.sources import bucket_rows, download, dungeon_source
from tools.slayer.tests.fixtures import version


class DownloadTests(TestCase):
    @patch("tools.slayer.sources.opener.open")
    def test_oversize_response_is_rejected(self, read):
        read.return_value = BytesIO(b"12345")
        with self.assertRaises(ValueError):
            download("https://oldschool.runescape.wiki/api.php", limit=4)

    @patch("tools.slayer.sources.time.sleep")
    @patch("tools.slayer.sources.opener.open")
    def test_back_off_before_retrying(self, read, sleep):
        url = "https://oldschool.runescape.wiki/api.php"
        read.side_effect = [
            HTTPError(url, 429, "Slow down", {"Retry-After": "3"}, None),
            BytesIO(b"ok"),
        ]
        self.assertEqual(b"ok", download(url, limit=4))
        sleep.assert_called_once_with(3)

    @patch("tools.slayer.sources.request")
    def test_pagination_keeps_versions_and_detects_repeated_pages(self, request):
        request.side_effect = [{"bucket": [version()]}, {"bucket": []}]
        self.assertEqual([version()], bucket_rows(1))
        self.assertIn("offset(1)", request.call_args.kwargs["query"])
        request.side_effect = [{"bucket": [version()]}] * 2
        with self.assertRaises(ValueError):
            bucket_rows(1)

    @patch("tools.slayer.sources.download", return_value=b"different revision")
    def test_pinned_source_must_match_checksum(self, download):
        with self.assertRaisesRegex(ValueError, "checksum"):
            dungeon_source()
