"""Join assignment locations to RuneLite dungeon names without guessing from nearby landmarks."""

import re
from collections import defaultdict

from .assignments import Place

ENTRY = re.compile(r'([A-Z0-9_]+)\("([^"]+)", new WorldPoint\((\d+), (\d+), ([0-3])\)\)[,;]')


def parse_entrances(source: str) -> dict[str, list[dict]]:
    result = defaultdict(list)
    seen = set()
    for line in source.splitlines():
        if "new WorldPoint" not in line:
            continue
        match = ENTRY.fullmatch(line.strip())
        if not match:
            raise ValueError(f"Unexpected RuneLite dungeon entry: {line}")
        key, name, x, y, plane = match.groups()
        if key in seen:
            raise ValueError(f"Duplicate RuneLite entrance: {key}")
        seen.add(key)
        result[name.casefold()].append({"id": key, "x": int(x), "y": int(y), "plane": int(plane)})
    if not result:
        raise ValueError("No RuneLite dungeon entrances found")
    for entries in result.values():
        entries.sort(key=lambda e: e["id"])
    return dict(result)


def place_name(place: Place) -> str:
    # Accept a linked dungeon with an explicit floor or room. A link alone
    # can point at a landmark such as the mine in "Near Abandoned Mine".
    label, page = place.label, place.page
    if page and (
        label.replace("&", "and").casefold() == page.casefold()
        or label.startswith((page + " (", page + " - "))
    ):
        return page
    return label


class Locations:
    def __init__(self, entrances: dict, aliases: dict):
        self.entrances = entrances
        self.aliases = aliases
        self.records = {}
        for name, target in aliases.items():
            if target.casefold() not in entrances or name.casefold() in entrances:
                raise ValueError(f"Check entrance alias: {name} → {target}")

    def check_aliases(self) -> None:
        unused = self.aliases.keys() - {place["name"] for place in self.records.values()}
        if unused:
            raise ValueError(f"Stale entrance aliases: {sorted(unused)}")

    def reference(self, place: Place) -> dict:
        name = place_name(place)
        key = re.sub("[^a-z0-9]+", "-", name.casefold()).strip("-")
        if not key:
            raise ValueError(f"Invalid location: {name}")
        dungeon = self.aliases.get(name, name)
        record = self.records.setdefault(
            key,
            {
                "name": name,
                "entrances": self.entrances.get(dungeon.casefold(), []),
            },
        )
        if record["name"].casefold() != name.casefold():
            raise ValueError(f"Location key collision: {record['name']} / {name}")

        # Prefer a direct article over an incidental link on another row.
        if place.page and (place.page == name or "wikiPage" not in record):
            record["wikiPage"] = place.page
        ref = {"location": key}
        if place.label != record["name"]:
            ref["label"] = place.label
        return ref


def describe(entrances: list[dict]) -> str:
    return ", ".join(f"{e['id']} ({e['x']}, {e['y']}, {e['plane']})" for e in entrances) or "none"


def entrance_report(previous: dict, current: dict) -> str:
    changes = []
    for key in sorted(previous.keys() | current.keys()):
        before = previous.get(key, {}).get("entrances", [])
        after = current.get(key, {}).get("entrances", [])
        if before != after:
            changes.append(f"{key}: {describe(before)} → {describe(after)}")

    multiple, layers, unresolved = [], [], []
    for record in current.values():
        name, entrances = record["name"], record["entrances"]
        if not entrances:
            unresolved.append(name)
        if len(entrances) > 1:
            multiple.append(f"{name}: {describe(entrances)}")
        # Review hint only. Plane 0 can still be inside another map.
        for point in entrances:
            if point["plane"] or point["y"] >= 5000:
                layers.append(f"{name}: {describe([point])}")

    lines = []
    for title, entries in [
        ("Entrance changes", changes),
        ("Multiple entrances", multiple),
        ("Check map layer", layers),
        ("No entrance match", unresolved),
    ]:
        lines.extend([f"{title} ({len(entries)})", *entries, ""])
    return "\n".join(lines)
