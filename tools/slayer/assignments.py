"""Parse the assignment list and metal dragon guide by column heading."""

import re
from dataclasses import dataclass

from bs4 import BeautifulSoup, Tag

GENERIC_LOCATIONS = {"various locations throughout gielinor", "various locations", "varies"}


@dataclass(frozen=True)
class Place:
    label: str
    page: str | None = None


@dataclass(frozen=True)
class Alternative:
    page: str
    label: str | None = None
    superior: bool = False


@dataclass
class Assignment:
    name: str
    page: str
    level: int
    masters: list[str]
    gear: list[str]
    locations: list[Place]
    alternatives: list[Alternative]
    notes: dict[str, list[str]]


def unique(values):
    return list(dict.fromkeys(values))


def text(node):
    return " ".join(node.get_text().split())


def extract_notes(cell: Tag, references: dict[str, str], row_name: str) -> list[str]:
    """Remove citation markers while keeping floor ordinals such as 1st."""
    notes = []
    for marker in cell.select("sup"):
        if marker.find_parent(class_="floornumber-gb") and "floornumber-help" not in marker.get(
            "class", []
        ):
            continue
        link = marker.select_one('a[href^="#cite_note"]')
        if link:
            target = link["href"]
            note = references.get(target)
            if not note:
                raise ValueError(f"{row_name}: missing Wiki footnote {target}")
            notes.append(note)
        marker.decompose()
    return unique(notes)


def table(html: str, headings: tuple[str, ...]):
    soup = BeautifulSoup(html, "html.parser")
    for note in soup.select(".floornumber-us, .mw-editsection"):
        note.decompose()
    references = {}
    for item in soup.select('li[id^="cite_note"]'):
        body = item.select_one(".reference-text")
        if body:
            references["#" + item["id"]] = text(body)
    for candidate in soup.select("table.wikitable"):
        rows = candidate.find_all("tr")
        if not rows:
            continue
        columns = []
        for cell in rows[0].find_all("th"):
            skill = cell.select_one("[data-skill]")
            columns.append(skill["data-skill"] if skill else text(cell))
        if not set(headings).issubset(columns):
            continue
        if len(set(columns)) != len(columns) or len(rows) == 1:
            raise ValueError(f"Invalid Wiki table headers or empty table: {columns}")
        for row in rows[1:]:
            cells = row.find_all("td", recursive=False)
            if len(cells) != len(columns):
                raise ValueError(f"Incomplete Wiki row: {text(row)[:100]}")
            fields = dict(zip(columns, cells, strict=True))
            row_name = text(fields[headings[0]])
            notes = {}
            for heading, cell in fields.items():
                section = {"Required Items": "items", "Slayer master(s)": "masters"}.get(
                    heading, "general"
                )
                for note in extract_notes(cell, references, row_name):
                    notes.setdefault(section, []).append(note)
            yield fields, {key: unique(items) for key, items in notes.items()}
        return
    raise ValueError(f"Missing Wiki table with columns {headings}")


def locations(cell):
    values = []
    for item in cell.find_all("li"):
        links = item.select("a[title]")
        page = links[0]["title"] if len(links) == 1 else None
        values.append(Place(text(item), page))
    if not values or not all(place.label for place in values):
        raise ValueError("Missing location list")
    return unique(values)


def equipment(cell):
    # Some items have only a clickable image. Others have both an icon and text.
    for icon in cell.select(".plinkp-template"):
        link = icon.select_one("a[title]")
        if link:
            icon.replace_with(link["title"] + " / ")
    if text(cell) == "N/A":
        return []
    groups = []
    for item in cell.select(":scope > ul > li"):
        options = []
        for nested in item.find_all("ul"):
            options.extend(text(li) for li in nested.find_all("li"))
            nested.extract()
        label = text(item).replace(" / (", " (")
        parts = [label, *options]
        if not all(parts):
            raise ValueError("Empty equipment alternative")
        if "Anti-dragon shield" in parts:
            protection = (
                parts.pop(0) if label.startswith("Fire protection") else "Dragonfire protection"
            )
            groups.append(f"{protection} (options include {', '.join(parts)})")
        elif options and label == "Distanced attacks":
            groups.append(f"{label} ({' or '.join(options)})")
        else:
            groups.append(" or ".join(parts))
    if not groups and cell.find("a") and text(cell):
        return [text(cell)]
    if not groups:
        raise ValueError(f"Unrecognised equipment: {text(cell)}")
    return groups


def alternatives(cell: Tag, notes: dict[str, list[str]]) -> list[Alternative]:
    if text(cell) == "N/A":
        return []
    result = []
    for item in cell.find_all("li") or [cell]:
        links = [a for a in item.select("a[title]") if text(a)]
        description = text(item)
        if not links:
            raise ValueError("Missing links in alternatives")
        primary = links[0]
        label = None
        if re.fullmatch(r"Any other .+-class except .+", description, re.IGNORECASE):
            # Only the class is eligible. The remaining links name excluded monsters.
            if not description.startswith("Any other " + text(primary) + "-class except "):
                raise ValueError(f"Unrecognised alternatives: {description}")
            notes.setdefault("general", []).append(description)
        elif (
            len(links) == 1
            and description.startswith(text(primary) + " (")
            and description.endswith(")")
        ):
            label = description
        elif len(links) != 1 or description != text(primary):
            raise ValueError(f"Unrecognised alternatives: {description}")
        superior = item.select_one('a[title="Superior slayer monster"]') is not None
        result.append(Alternative(primary["title"], label, superior))
    return unique(result)


def parse_assignments(html: str) -> list[Assignment]:
    result = []
    headings = (
        "Task",
        "Slayer",
        "Superiors and alternatives",
        "Location",
        "Required Items",
        "Slayer master(s)",
    )
    for row, notes in table(html, headings):
        name = text(row["Task"])
        try:
            page = row["Task"].find("a")["title"]
            masters = unique(
                "Konar quo Maten" if a["title"] == "Konar" else a["title"]
                for a in row["Slayer master(s)"].select("a[title]")
            )
            result.append(
                Assignment(
                    name=name,
                    page=page,
                    level=int(text(row["Slayer"])),
                    masters=masters,
                    gear=equipment(row["Required Items"]),
                    locations=locations(row["Location"]),
                    alternatives=alternatives(row["Superiors and alternatives"], notes),
                    notes=notes,
                )
            )
        except (ValueError, KeyError, TypeError) as error:
            raise ValueError(f"Assignment list, {name}: {error}") from error
    return result


def parse_metal_dragons(html: str) -> dict[str, list[Place]]:
    result = {}
    for row, _ in table(html, ("Monster", "Locations")):
        name = text(row["Monster"])
        try:
            link = row["Monster"].select_one("a[title]")
            if not link:
                raise ValueError("missing monster link")
            page = link["title"]
            if page in result:
                raise ValueError("duplicate monster")
            places = locations(row["Locations"])
            if all(place.label.casefold() in GENERIC_LOCATIONS for place in places):
                raise ValueError("missing specific locations")
            result[page] = places
        except ValueError as error:
            raise ValueError(f"Metal dragons guide, {name}: {error}") from error
    return result
