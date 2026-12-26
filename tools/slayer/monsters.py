"""Keep Bucket versions separate, including versions eligible for several assignments."""

import re
from collections import defaultdict

SPECIAL_MODE = re.compile(
    r"\b((?<!post-)Quest|Deadman|Echo|Leagues?|PvM Arena|Unused)\b", re.IGNORECASE
)


def values(row: dict, field: str) -> list[str]:
    entries = row.get(field, [])
    if not isinstance(entries, list) or not all(isinstance(v, str) for v in entries):
        raise ValueError(f"{row['page_name']}: invalid Bucket {field}")
    # MediaWiki strip markers can follow a value that has a footnote.
    cleaned = {re.sub(r"\x7f.*?\x7f", "", v).strip() for v in entries}
    if "" in cleaned:
        raise ValueError(f"{row['page_name']}: empty Bucket {field}")
    return sorted(cleaned)


def index_versions(rows: list[dict]) -> dict:
    index = defaultdict(lambda: defaultdict(list))
    for row in rows:
        page = row["page_name"]
        # A visible anchor may repeat across levels, as on the Skeleton page.
        label = row.get("page_name_sub", "").partition("#")[2] or row.get("version_anchor", "")
        if SPECIAL_MODE.search(label):
            continue
        for category in values(row, "slayer_category"):
            if category.casefold() not in {"no", "none"}:
                index[category.casefold()][page].append((label or "default", row))
    return index


def version_details(row: dict) -> dict:
    page = row["page_name"]
    ids = values(row, "id")
    if not ids or not all(n.isdecimal() for n in ids):
        raise ValueError(f"{page}: missing or invalid NPC ids")
    styles = values(row, "attack_style")
    if not styles:
        raise ValueError(f"{page}: missing attack styles")
    result = {
        "npcIds": sorted(map(int, ids)),
        "categories": values(row, "slayer_category"),
        "attackStyles": styles,
        "attributes": values(row, "attribute"),
    }
    for source, key in [
        ("combat_level", "combatLevel"),
        ("hitpoints", "hitpoints"),
        ("slayer_experience", "slayerXp"),
    ]:
        if source == "slayer_experience" and source not in row:
            continue
        value = row.get(source)
        if type(value) not in (int, float) or value < 0:
            raise ValueError(f"{page}: missing or invalid {source}")
        result[key] = value
    return result


def select_image(page: str, rows: dict, preferred: str | None) -> str:
    """Resolve artwork only from versions eligible for at least one assignment."""
    if preferred is not None:
        if preferred not in rows:
            raise ValueError(f"{page}: unknown image version {preferred}")
        candidates = [rows[preferred]]
    else:
        candidates = [row for row in rows.values() if row.get("default_version") is True]

    titles = set()
    for row in candidates:
        images = values(row, "image")
        if len(images) != 1:
            raise ValueError(f"{page}: expected one image per version")
        titles.add(images[0])
    if len(titles) != 1:
        raise ValueError(f"{page}: choose an image version from {sorted(rows)}")
    return titles.pop()
