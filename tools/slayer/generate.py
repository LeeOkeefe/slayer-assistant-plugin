"""Refresh the bundled catalogue manually. The plugin never runs this code."""

import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.slayer import sources
from tools.slayer.assignments import GENERIC_LOCATIONS
from tools.slayer.attribution import runelite_licence, source_notice
from tools.slayer.catalogue import Catalogue, build_catalogue
from tools.slayer.images import fetch_images
from tools.slayer.locations import entrance_report

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "src/main/resources/data"


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def has_specific_locations(task: dict) -> bool:
    generic = {place.replace(" ", "-") for place in GENERIC_LOCATIONS}
    return any(ref["location"] not in generic for ref in task["locations"])


def validate_assignment(name: str, task: dict, catalogue: Catalogue) -> None:
    if not 1 <= task["levelRequired"] <= 99 or not task["masters"] or not task["locations"]:
        raise ValueError(f"{name}: invalid level, masters or locations")
    targets = {target["monster"] for target in task["targets"]}
    if not targets or len(targets) != len(task["targets"]):
        raise ValueError(f"{name}: missing or duplicate targets")
    for ref in task["locations"]:
        if "monster" in ref and ref["monster"] not in targets:
            raise ValueError(f"{name}: location for unrelated monster {ref['monster']}")
        if ref["location"] not in catalogue.locations:
            raise ValueError(f"{name}: missing location {ref['location']}")
    for target in task["targets"]:
        monster = target["monster"]
        versions = catalogue.monsters[monster]["versions"]
        if not versions or not set(target.get("versions", [])) <= versions.keys():
            raise ValueError(f"{name}: invalid versions for {monster}")


def validate(catalogue: Catalogue, data: Path) -> None:
    existing = data / "assignments.json"
    previous = read(existing) if existing.exists() else {}
    names = set()
    target_names = set()
    for name, task in catalogue.assignments.items():
        for label in [name, *task["aliases"]]:
            if label.casefold() in names:
                raise ValueError(f"Duplicate name or alias: {label}")
            names.add(label.casefold())
        validate_assignment(name, task, catalogue)
        if name in previous:
            old = previous[name]
            if old["itemsRequired"] and not task["itemsRequired"]:
                raise ValueError(f"{name}: lost all required items")
            if has_specific_locations(old) and not has_specific_locations(task):
                raise ValueError(f"{name}: lost all specific locations")
        for target in task["targets"]:
            monster = target["monster"]
            target_names.add(monster.casefold())
            target_names.update(alias.casefold() for alias in target.get("aliases", []))

    for monster, entry in catalogue.monsters.items():
        for version in entry["versions"].values():
            if "location" in version and version["location"] not in catalogue.locations:
                raise ValueError(f"{monster}: missing location {version['location']}")

    if not names:
        raise ValueError("No assignments")
    expected = {monster["image"] for monster in catalogue.monsters.values()}
    if expected != catalogue.image_sources.keys() or len(expected) != len(catalogue.monsters):
        raise ValueError("Expected one portrait per monster")

    # An alias can move from an assignment to a target, e.g. Rune dragons.
    previous_aliases = {alias for task in previous.values() for alias in task["aliases"]}
    legacy = data / "tasks.json"
    if legacy.exists():
        previous_aliases.update(read(legacy))
    searchable = names | target_names
    missing = [name for name in previous if name.casefold() not in names]
    missing.extend(
        sorted(alias for alias in previous_aliases if alias.casefold() not in searchable)
    )
    if missing:
        raise ValueError(f"Missing assignments or aliases: {missing}")


def removal_report(previous: dict, current: dict) -> str:
    removed = sorted(previous.keys() - current.keys())
    versions = []
    for name in sorted(previous.keys() & current.keys()):
        lost = previous[name]["versions"].keys() - current[name]["versions"].keys()
        versions.extend(f"{name} — {key}" for key in sorted(lost))

    return "\n".join(
        [
            f"Removed monsters ({len(removed)})",
            *removed,
            f"Removed versions ({len(versions)})",
            *versions,
        ]
    )


def retired_portraits(data: Path, catalogue: Catalogue) -> list[Path]:
    previous = data / "monsters.json"
    if not previous.exists():
        return []
    # Never sweep the directory. Only the previous catalogue can retire a portrait.
    old = {monster["image"] for monster in read(previous).values()}
    paths = []
    for name in sorted(old - catalogue.image_sources.keys()):
        if not re.fullmatch(r"[a-z0-9_]+\.png", name):
            raise ValueError(f"Unsafe previous image filename: {name}")
        path = data / "images" / name
        if path.is_file():
            paths.append(path)
    return paths


def json_bytes(records: dict) -> bytes:
    text = json.dumps(records, indent=2, ensure_ascii=False, allow_nan=False)
    return (text + "\n").encode("utf-8")


def publish(catalogue: Catalogue, dungeon_source: str, data: Path) -> list[str]:
    """Validate and stage all files before replacing any checked-in resource."""
    validate(catalogue, data)
    if (data / "images").is_symlink():
        raise ValueError("Expected a local images directory")
    retired = retired_portraits(data, catalogue)
    licence = runelite_licence(dungeon_source)
    portraits = fetch_images(catalogue.image_sources)
    notice = source_notice(catalogue, licence, portraits)
    files = {
        "SOURCES.md": notice.encode("utf-8"),
        "assignments.json": json_bytes(catalogue.assignments),
        "monsters.json": json_bytes(catalogue.monsters),
        "locations.json": json_bytes(catalogue.locations),
    }
    for filename, portrait in portraits.items():
        files[f"images/{filename}"] = portrait.data

    changed = []
    data.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=data) as temp:
        staging = Path(temp)
        (staging / "images").mkdir()
        for name, content in files.items():
            path = data / name
            if not path.exists() or path.read_bytes() != content:
                (staging / name).write_bytes(content)
                changed.append(name)
        (data / "images").mkdir(exist_ok=True)
        for name in changed:
            (staging / name).replace(data / name)
    for path in retired:
        path.unlink()
        changed.append(path.relative_to(data).as_posix())
    return changed


def write_review_reports(catalogue: Catalogue) -> None:
    reviews = ROOT / "build/slayer"
    reviews.mkdir(parents=True, exist_ok=True)
    locations = DATA / "locations.json"
    entrances = entrance_report(read(locations) if locations.exists() else {}, catalogue.locations)
    (reviews / "entrances.txt").write_text(entrances, encoding="utf-8")
    monsters = DATA / "monsters.json"
    removals = removal_report(read(monsters) if monsters.exists() else {}, catalogue.monsters)
    heading = (
        f"Wiki alternatives to review, including special encounters ({len(catalogue.candidates)})"
    )
    candidates = "\n".join([heading, *catalogue.candidates])
    (reviews / "catalogue.txt").write_text(f"{removals}\n\n{candidates}\n", encoding="utf-8")
    print(removals)


def main() -> None:
    dungeon_source = sources.dungeon_source()
    snapshot = sources.fetch_wiki()
    catalogue = build_catalogue(
        snapshot,
        dungeon_source,
        read(HERE / "overrides.json"),
        read(HERE / "entrance_aliases.json"),
        read(HERE / "image_versions.json"),
    )
    write_review_reports(catalogue)
    changed = publish(catalogue, dungeon_source, DATA)
    if changed:
        noun = "file" if len(changed) == 1 else "files"
        print(f"Updated {len(changed)} {noun}")
    else:
        print("Catalogue unchanged")
    pins = sum(len(place["entrances"]) for place in catalogue.locations.values())
    print(
        f"{len(catalogue.assignments)} assignments, {len(catalogue.image_sources)} portraits, "
        f"{len(catalogue.monsters)} monsters, {len(catalogue.locations)} locations, "
        f"{pins} entrance candidates"
    )
    print("Review build/slayer/catalogue.txt and build/slayer/entrances.txt")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError) as error:
        sys.exit(f"Catalogue generation failed: {error}")
