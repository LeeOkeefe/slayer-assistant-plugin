from unittest import TestCase
from unittest.mock import patch

from tools.slayer import images
from tools.slayer.tests.fixtures import image_page, png

CRAB = "File:Sand Crab.png"
WIKI = "https://oldschool.runescape.wiki/images/thumb/"


class ImageTests(TestCase):
    @patch("tools.slayer.sources.download")
    @patch("tools.slayer.sources.request")
    def test_matches_by_title_across_batches_and_downloads_each_file_once(self, request, download):
        files = {f"bat_{i}.png": f"File:Bat {i}.png" for i in range(26)}
        files["shared.png"] = files["bat_0.png"]

        def metadata(**params):
            titles = params["titles"].split("|")
            pages = [image_page(t, WIKI + t.removeprefix("File:Bat ")) for t in reversed(titles)]
            return {"query": {"pages": pages}}

        def thumbnail(url, limit):
            index = int(url.removeprefix(WIKI).removesuffix(".png"))
            return png((32, 32 + index))

        request.side_effect = metadata
        download.side_effect = thumbnail
        results = images.fetch_images(files)
        self.assertEqual(files.keys(), results.keys())
        self.assertEqual(png((32, 57)), results["bat_25.png"].data)
        self.assertEqual(png((32, 32)), results["shared.png"].data)
        self.assertEqual("2026-12-01T12:34:56Z", results["bat_0.png"].timestamp)
        self.assertEqual(26, download.call_count)
        self.assertEqual(2, request.call_count)

    @patch("tools.slayer.sources.download")
    @patch("tools.slayer.sources.request")
    def test_rejects_missing_or_external_thumbnails_before_downloading(self, request, download):
        for pages in ([], [{"title": CRAB}], [image_page(CRAB, "https://example.org/a.png")]):
            request.return_value = {"query": {"pages": pages}}
            with self.assertRaisesRegex(ValueError, "Sand Crab"):
                images.fetch_images({"crabs.png": CRAB})
        download.assert_not_called()

    @patch("tools.slayer.sources.request")
    def test_file_title_cannot_inject_another_query_title(self, request):
        with self.assertRaises(ValueError):
            images.fetch_images({"crabs.png": CRAB + "|File:Other.png"})
        request.assert_not_called()

    @patch("tools.slayer.sources.download")
    @patch("tools.slayer.sources.request")
    def test_invalid_portraits_identify_the_wiki_file(self, request, download):
        request.return_value = {"query": {"pages": [image_page(CRAB, WIKI + "Crab.png")]}}
        for data in (b"html", png()[:-1], png((129, 20)), png(visible=False)):
            download.return_value = data
            with self.subTest(length=len(data)), self.assertRaisesRegex(ValueError, "Sand Crab"):
                images.fetch_images({"crabs.png": CRAB})
