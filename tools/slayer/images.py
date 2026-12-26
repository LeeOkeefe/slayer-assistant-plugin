"""Fetch the Wiki's proportional thumbnails for the regular monster portraits."""

import re
from dataclasses import dataclass
from io import BytesIO
from itertools import batched

from PIL import Image

from . import sources

MAX_SIDE = 128
MAX_BYTES = 128 * 1024
PNG_END = bytes.fromhex("00000000 49454e44 ae426082")  # Empty IEND chunk and checksum


@dataclass(frozen=True)
class Portrait:
    data: bytes
    timestamp: str  # Wiki file revision, independent of when the importer runs.


def validate_png(data: bytes) -> None:
    # Pillow can accept a truncated IEND checksum.
    if not data.endswith(PNG_END):
        raise ValueError("Missing PNG end chunk")
    try:
        with Image.open(BytesIO(data), formats=["PNG"]) as image:
            if max(image.size) > MAX_SIDE or image.is_animated:
                raise ValueError("Unexpected thumbnail size or animation")
            image.verify()
        # Pillow requires reopening after verify() to decode the pixels.
        with Image.open(BytesIO(data), formats=["PNG"]) as image:
            low, high = image.convert("RGBA").getchannel("A").getextrema()
            if low != 0 or high == 0:
                raise ValueError("Expected a visible monster with a transparent background")
    except (OSError, SyntaxError, Image.DecompressionBombError) as error:
        raise ValueError("Invalid PNG thumbnail") from error


def image_info(titles: tuple[str, ...]) -> dict:
    for title in titles:
        if not re.fullmatch(r"File:[^|/]+\.png", title, re.IGNORECASE):
            raise ValueError(f"Expected a single Wiki PNG title, got {title}")
    response = sources.request(
        action="query",
        titles="|".join(titles),
        prop="imageinfo",
        iiprop="url|timestamp",
        iiurlwidth=MAX_SIDE,
        iiurlheight=MAX_SIDE,
    )
    # MediaWiki may return pages in any order.
    return {
        page["title"]: page["imageinfo"][0]
        for page in response["query"]["pages"]
        if page.get("imageinfo")
    }


def fetch_images(files: dict[str, str]) -> dict[str, Portrait]:
    """Request each distinct source once, then map it back to local filenames."""
    portraits = {}
    for batch in batched(sorted(set(files.values())), 25):
        metadata = image_info(batch)
        for title in batch:
            info = metadata.get(title, {})
            if not info.get("timestamp"):
                raise ValueError(f"Missing Wiki image metadata for {title}")
            url = info.get("thumburl", "")
            if not url.startswith("https://oldschool.runescape.wiki/images/"):
                raise ValueError(f"Expected a thumbnail on the OSRS Wiki for {title}")
            try:
                data = sources.download(url, limit=MAX_BYTES)
                validate_png(data)
                portraits[title] = Portrait(data, info["timestamp"])
            except (ValueError, OSError) as error:
                raise ValueError(f"Could not fetch {title}: {error}") from error
    return {filename: portraits[title] for filename, title in files.items()}
