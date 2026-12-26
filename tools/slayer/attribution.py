"""Generate the source and licence notice shipped with the catalogue."""

from urllib.parse import quote

from . import sources
from .catalogue import Catalogue
from .images import MAX_SIDE, Portrait


def runelite_licence(dungeon_source: str) -> str:
    """Preserve the pinned DungeonLocation.java licence verbatim."""
    header, end, _ = dungeon_source.partition("*/")
    if (
        not end
        or not header.startswith("/*")
        or "Copyright" not in header
        or "Redistribution" not in header
    ):
        raise ValueError("Check the RuneLite licence header in DungeonLocation.java")
    return header + end


def wiki_url(title: str) -> str:
    return "https://oldschool.runescape.wiki/w/" + quote(title.replace(" ", "_"), safe="/:")


def source_notice(catalogue: Catalogue, licence: str, portraits: dict[str, Portrait]) -> str:
    pages = {"Slayer task", "Slayer task/Metal dragons", *catalogue.monsters}
    pages.update(task["wikiPage"] for task in catalogue.assignments.values())
    links = "\n".join(f"- [{page}]({wiki_url(page)})" for page in sorted(pages))
    credits = "\n".join(
        f"- [`{name}`](images/{name}) — [Wiki file]({wiki_url(title)}), {portraits[name].timestamp}"
        for name, title in sorted(catalogue.image_sources.items())
    )
    return f"""# Slayer Assistant catalogue sources

## Wiki data

The catalogue adapts assignment tables and monster infoboxes from the
[Old School RuneScape Wiki](https://oldschool.runescape.wiki/) and its contributors.
The adapted Wiki data is shared under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
We combine monster versions from the `infobox_monster` Bucket with the assignment
guides, select regular targets, group locations and apply reviewed corrections.
See the [source articles](#wiki-articles) for contributor histories.

## Monster portraits

Old School RuneScape artwork © **Jagex Ltd**. The {len(portraits)} portraits are
Wiki thumbnails fitted within {MAX_SIDE} × {MAX_SIDE} pixels. Neither the Wiki text licence nor
the plugin’s BSD licence covers the artwork. See the [Wiki’s media policy](https://meta.weirdgloop.org/w/Licensing#Non-text_files)
and each linked file page for its notice. Timestamps identify the source file revisions in UTC.

{credits}

## RuneLite entrance data

Names, identifiers and coordinates from [DungeonLocation.java, RuneLite {sources.RUNELITE_VERSION}]({sources.DUNGEON_SOURCE}).

```
{licence}
```

## Wiki articles

{links}
"""
