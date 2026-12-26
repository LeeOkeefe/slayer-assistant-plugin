from io import BytesIO

from PIL import Image

TABLE = """<table class="wikitable">
<tr><th>Task</th><th>Slayer</th><th>Required Items</th><th>Location</th>
<th>Slayer master(s)</th><th>Superiors and alternatives</th></tr>
<tr><td><a title="Slayer task/Dust devils">Dust devils</a><sup>[1]</sup></td>
<td>65</td><td><ul><li>Crystal chime</li><li>Earmuffs (Terrorbirds)
<ul><li>Slayer helmet</li></ul></li></ul></td>
<td><ul><li>Smoke Dungeon</li><li>Catacombs of Kourend</li></ul></td>
<td><a title="Konar"><img></a><a title="Konar quo Maten">Konar</a></td>
<td><a title="Superior slayer monster"><img></a>
<a title="Choke devil">Choke devil</a></td></tr></table>"""

METALS = """<table class="wikitable"><tr><th>Monster</th><th>Locations</th></tr>
<tr><td><a title="Rune dragon">Rune dragon</a></td>
<td><ul><li>Lithkren Vault</li></ul></td></tr></table>"""


def version(page="Dust devil", style="Ranged melee", npc="423"):
    return {
        "page_name": page,
        "id": [npc],
        "default_version": True,
        "image": [f"File:{page}.png"],
        "slayer_category": ["Dust Devils", "Other"],
        "version_anchor": "Normal",
        "attack_style": [style],
        "combat_level": 93,
        "hitpoints": 105,
    }


def sample():
    return {"tasks": TABLE, "metals": METALS, "rows": [version()]}


DUNGEON_NOTICE = "/* Copyright (c) Example. Redistribution requires this notice. */"
DUNGEONS = (
    DUNGEON_NOTICE
    + """
    CAVE_N("Wilderness Slayer Cave", new WorldPoint(3292, 3746, 0)),
    CAVE_S("Wilderness Slayer Cave", new WorldPoint(3259, 3666, 0)),
    MINE("Abandoned Mine", new WorldPoint(3421, 3240, 0));
"""
)


def png(size=(32, 32), visible=True):
    image = Image.new("RGBA", size)
    if visible:
        image.putpixel((1, 1), (255, 255, 255, 255))
    stream = BytesIO()
    image.save(stream, "PNG")
    return stream.getvalue()


def image_page(title, url):
    return {
        "title": title,
        "imageinfo": [{"thumburl": url, "timestamp": "2026-12-01T12:34:56Z"}],
    }
