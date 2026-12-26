"""Assemble the linked Slayer catalogue and select monster portraits."""

import re
from dataclasses import dataclass

from .assignments import (
    GENERIC_LOCATIONS,
    Alternative,
    Assignment,
    Place,
    parse_assignments,
    parse_metal_dragons,
)
from .locations import Locations, parse_entrances
from .monsters import index_versions, select_image, version_details


@dataclass
class Catalogue:
    assignments: dict
    monsters: dict
    locations: dict
    image_sources: dict[str, str]
    candidates: list[str]


def singular(name: str) -> str:
    if name == "Lizardmen":
        return "Lizardman"
    if name == "Jellies":
        return "Jelly"
    if name.endswith("ves"):
        return name[:-3] + "f"
    return name.removesuffix("s")


def plural(page: str) -> str:
    # Supply search aliases in the catalogue so the client never guesses spellings.
    page = page.removesuffix(" (monster)")
    if page == "Lizardman":
        return "Lizardmen"
    if page.lower().endswith("cyclops"):
        return page[:-1] + "es"
    if page.endswith((")", "s")) or page in {"Sea Snake Young", "Vyrewatch"}:
        return page
    if page.lower().endswith(("wolf", "dwarf", "calf")):
        return page[:-1] + "ves"
    if re.search(r"[^aeiou]y$", page, re.IGNORECASE):
        return page[:-1] + "ies"
    return page + "s"


def assignment_locations(
    task: Assignment, rule: dict, guide: dict, places: Locations
) -> list[dict]:
    if task.name == "Metal dragons":
        return [
            {**places.reference(place), "monster": dragon}
            for dragon, rooms in guide.items()
            for place in rooms
        ]
    locations = task.locations
    if "fallbackLocations" in rule:
        if any(place.label.casefold() not in GENERIC_LOCATIONS for place in locations):
            raise ValueError(f"{task.name}: remove stale fallbackLocations")
        locations = [Place(label) for label in rule["fallbackLocations"]]
    return [places.reference(place) for place in locations]


def merge_versions(index: dict, page: str, rows) -> None:
    versions = index.setdefault(page, {})
    for key, row in rows:
        if versions.setdefault(key, row) != row:
            raise ValueError(f"{page}: conflicting Bucket versions for {key}")


def eligible_versions(name: str, rule: dict, index: dict) -> dict:
    categories = [rule["category"]] if "category" in rule else [name, singular(name)]
    eligible = {}
    for category in categories:
        for page, rows in index.get(category.casefold(), {}).items():
            merge_versions(eligible, page, rows)
    return eligible


def targets_for(name: str, rule: dict, guide: dict, eligible: dict) -> dict:
    if name == "Metal dragons":
        pages = list(guide)
    elif "members" in rule:
        pages = rule["members"]
    else:
        base = singular(name)
        pages = [p for p in eligible if p.casefold() == base.casefold()]
        if len(pages) != 1:
            raise ValueError(f"{name}: expected one regular monster for {base}, got {pages}")
    missing = set(pages) - eligible.keys()
    if not pages or missing:
        raise ValueError(f"{name}: missing regular monsters {sorted(missing)}")
    return {page: eligible[page] for page in pages}


def is_candidate(alternative: Alternative, eligible: dict) -> bool:
    """Category membership is a review hint. Even some bosses share a regular category."""
    if alternative.superior or alternative.page not in eligible:
        return False
    versions = eligible[alternative.page].values()
    return not any("Bosses" in row["slayer_category"] for row in versions)


def target_records(name: str, members: dict, equipment: dict) -> list[dict]:
    if not isinstance(equipment, dict) or equipment.keys() - members.keys():
        raise ValueError(f"{name}: invalid itemsByMonster targets")
    targets = []
    for page, versions in members.items():
        target = {"monster": page, "versions": sorted(versions)}
        alias = plural(page)
        if alias.casefold() not in {page.casefold(), name.casefold()}:
            target["aliases"] = [alias]
        if page in equipment:
            items = equipment[page]
            if not isinstance(items, list) or not all(
                isinstance(i, str) and i.strip() for i in items
            ):
                raise ValueError(f"{name}: invalid itemsByMonster for {page}")
            target["itemsRequired"] = items
        targets.append(target)
    return targets


def validate_overrides(overrides: dict, tasks: set[str]) -> None:
    stale = overrides.keys() - tasks
    if stale:
        raise ValueError(f"Stale assignment overrides: {sorted(stale)}")
    for name, rule in overrides.items():
        unknown = rule.keys() - {
            "reason",
            "source",
            "category",
            "members",
            "fallbackLocations",
            "defaultMonster",
            "itemsRequired",
            "itemsByMonster",
        }
        if unknown:
            raise ValueError(f"{name}: unknown override fields {sorted(unknown)}")
        if not rule.get("reason") or not rule.get("source"):
            raise ValueError(f"{name}: include an override reason and source")
        for field in ("members", "fallbackLocations", "itemsRequired"):
            if field not in rule:
                continue
            values = rule[field]
            if (
                not isinstance(values, list)
                or not values
                or not all(isinstance(v, str) and v.strip() for v in values)
                or len(set(values)) != len(values)
            ):
                raise ValueError(f"{name}: invalid {field}")


def build_monsters(rows_by_page: dict, preferences: dict) -> tuple[dict, dict[str, str]]:
    stale = preferences.keys() - rows_by_page.keys()
    if stale:
        raise ValueError(f"Stale image versions: {sorted(stale)}")
    monsters = {}
    sources = {}
    for page, rows in sorted(rows_by_page.items()):
        stem = re.sub(r"[ ()-]+", "_", page.lower()).strip("_")
        filename = stem + ".png"
        if not re.fullmatch(r"[a-z0-9_]+", stem) or filename in sources:
            raise ValueError(f"{page}: invalid or duplicate image filename {filename}")
        monsters[page] = {
            "image": filename,
            "versions": {key: version_details(row) for key, row in sorted(rows.items())},
        }
        sources[filename] = select_image(page, rows, preferences.get(page))
    return monsters, sources


def build_catalogue(
    snapshot: dict, source: str, overrides: dict, aliases: dict, image_versions: dict | None = None
) -> Catalogue:
    tasks = parse_assignments(snapshot["tasks"])
    guide = parse_metal_dragons(snapshot["metals"])
    validate_overrides(overrides, {task.name for task in tasks})
    index = index_versions(snapshot["rows"])
    places = Locations(parse_entrances(source), aliases)
    assignments = {}
    rows_by_page = {}
    candidates = []
    for task in sorted(tasks, key=lambda t: t.name):
        name = task.name
        if name in assignments:
            raise ValueError(f"Duplicate assignment: {name}")
        rule = overrides.get(name, {})
        eligible = eligible_versions(name, rule, index)
        members = targets_for(name, rule, guide, eligible)
        default = rule.get("defaultMonster")
        if default is None and len(members) == 1:
            default = next(iter(members))
        if default not in members:
            raise ValueError(f"{name}: choose a defaultMonster from {list(members)}")
        for page, rows in members.items():
            merge_versions(rows_by_page, page, rows.items())

        linked = {page.casefold() for page in [task.page, *members]}
        alternatives = [alt for alt in task.alternatives if alt.page.casefold() not in linked]
        candidates.extend(
            f"{name} — {alt.page}" for alt in alternatives if is_candidate(alt, eligible)
        )

        alias = singular(name)
        assignments[name] = {
            "wikiPage": task.page,
            "defaultMonster": default,
            "levelRequired": task.level,
            "masters": task.masters,
            "itemsRequired": rule.get("itemsRequired", task.gear),
            "notes": task.notes,
            "aliases": [alias] if alias != name else [],
            "targets": target_records(name, members, rule.get("itemsByMonster", {})),
            "alternatives": [alt.page for alt in alternatives],
            "locations": assignment_locations(task, rule, guide, places),
        }
        labels = {alt.page: alt.label for alt in task.alternatives if alt.label}
        if labels:
            assignments[name]["variantLabels"] = labels

    places.check_aliases()
    monsters, image_sources = build_monsters(rows_by_page, image_versions or {})
    link_versions(assignments, monsters, places.records)
    return Catalogue(
        assignments=assignments,
        monsters=monsters,
        locations=dict(sorted(places.records.items())),
        image_sources=image_sources,
        candidates=sorted(candidates),
    )


def link_versions(assignments: dict, monsters: dict, locations: dict) -> None:
    for task in assignments.values():
        for target in task["targets"]:
            versions = monsters[target["monster"]]["versions"]
            # Bucket sometimes names a version after a place. Never infer a
            # location from level alone (two Dust devil versions are level 93).
            for ref in task["locations"]:
                if ref.get("monster", target["monster"]) != target["monster"]:
                    continue
                place = locations[ref["location"]]["name"]
                if place in target["versions"]:
                    versions[place]["location"] = ref["location"]
            # Only a subset needs an explicit version restriction.
            if set(target["versions"]) == versions.keys():
                del target["versions"]
