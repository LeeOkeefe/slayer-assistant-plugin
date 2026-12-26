"""Network boundary for the maintainer's importer."""

import hashlib
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = "https://oldschool.runescape.wiki/api.php"
AGENT = "SlayerAssistant/1.0 (https://github.com/LeeOkeefe/slayer-assistant-plugin)"
RUNELITE_VERSION = "1.13.10"
DUNGEON_SOURCE = (
    f"https://raw.githubusercontent.com/runelite/runelite/runelite-parent-{RUNELITE_VERSION}/"
    "runelite-client/src/main/java/net/runelite/client/plugins/worldmap/DungeonLocation.java"
)
DUNGEON_SHA256 = "1887d21d8e7f156c1bdad4554db6e36b0fa999984362714caeba62229dc62752"

FIELDS = (
    "page_name",
    "page_name_sub",
    "image",
    "default_version",
    "combat_level",
    "hitpoints",
    "slayer_experience",
    "version_anchor",
    "id",
    "slayer_category",
    "attribute",
    "attack_style",
)


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


opener = build_opener(NoRedirects)


def download(url: str, limit: int) -> bytes:
    """Read a bounded response, respecting Retry-After on transient errors."""
    req = Request(url, headers={"User-Agent": AGENT})
    for attempt in range(3):
        delay = 2**attempt
        try:
            with opener.open(req, timeout=30) as response:
                data = response.read(limit + 1)
            if len(data) > limit:
                raise ValueError(f"Response exceeds {limit} bytes")
            return data
        except HTTPError as error:
            error.close()
            if error.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            retry = error.headers.get("Retry-After")
            if retry:
                if not retry.isdigit() or int(retry) > 60:
                    raise
                delay = max(delay, int(retry))
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(delay)
    raise RuntimeError("Download retries exhausted")


def request(**params):
    url = API + "?" + urlencode(dict(format="json", formatversion=2, **params))
    data = json.loads(download(url, limit=16 * 1024 * 1024))
    if not isinstance(data, dict) or "error" in data or "warnings" in data:
        raise ValueError(f"Wiki {params['action']} rejected request: {str(data)[:400]}")
    return data


def bucket_rows(limit=5000):
    rows = []
    fields = ",".join(f"'{field}'" for field in FIELDS)
    query = f"bucket('infobox_monster').select({fields}).limit({limit})"
    previous = None
    while True:
        offset = f".offset({len(rows)})" if rows else ""
        page = request(action="bucket", query=query + offset + ".run()").get("bucket")
        if not isinstance(page, list) or len(page) > limit or page == previous:
            raise ValueError("Invalid or repeated infobox_monster page")
        rows.extend(page)
        if len(page) < limit:
            return rows
        previous = page


def dungeon_source() -> str:
    data = download(DUNGEON_SOURCE, limit=1024 * 1024)
    if hashlib.sha256(data).hexdigest() != DUNGEON_SHA256:
        raise ValueError("Unexpected RuneLite DungeonLocation.java checksum")
    return data.decode("utf-8")


def fetch_wiki() -> dict:
    result = {}
    for key, page in (("tasks", "Slayer_task"), ("metals", "Slayer_task/Metal_dragons")):
        parsed = request(action="parse", page=page, prop="text")["parse"]
        result[key] = parsed["text"]
    result["rows"] = bucket_rows()
    return result
