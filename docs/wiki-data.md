# OSRS Wiki data for Slayer Assistant

The [Slayer assignment list](https://oldschool.runescape.wiki/w/Slayer_task#List_of_assignments) describes a task. The [monster Bucket](https://oldschool.runescape.wiki/w/Bucket:Infobox_monster) describes individual versions of the monsters that can count towards it. Use both. A number displayed for a whole task can be misleading even when it is accurate for one monster.

## A real example

The plugin's original [Dust devil entry](https://github.com/LeeOkeefe/slayer-assistant-plugin/blob/f04cb9a5dc9c60c94d5ad1710eeb2d7f9048ee6f/src/main/resources/data/tasks.json) lists two locations and a single attack style. Compare the [live monster query](https://oldschool.runescape.wiki/api.php?action=bucket&format=json&query=bucket%28%27infobox_monster%27%29.select%28%27page_name_sub%27%2C%27id%27%2C%27image%27%2C%27combat_level%27%2C%27hitpoints%27%2C%27slayer_experience%27%2C%27attack_style%27%2C%27max_hit%27%2C%27elemental_weakness%27%2C%27elemental_weakness_percent%27%29.where%28%27page_name%27%2C%27Dust%20devil%27%29.run%28%29) with the [spawn query](https://oldschool.runescape.wiki/api.php?action=bucket&format=json&query=bucket%28%27locline%27%29.select%28%27page_name%27%2C%27page_name_sub%27%2C%27mapid%27%2C%27plane%27%2C%27coordinates%27%2C%27leagueregion%27%29.where%28%27page_name%27%2C%27Dust%20devil%27%29.run%28%29) and [Wiki location table](https://oldschool.runescape.wiki/w/Dust_devil#Locations).

| Dust devil version | NPC ID | Combat | HP | Slayer XP | Max hit with protection | Spawns |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Smoke Dungeon | 423 | 93 | 105 | 105 | 8 | 44 |
| Catacombs of Kourend | 7249 | 110 | 130 | 130 | 10 | 13 |
| Wilderness Slayer Cave | 11238 | 93 | 105 | 105 | 8 | 9 |

All three have a 35% air weakness and list a hit of 16 without face protection. Preserve the condition on that hit. The [monster guide](https://oldschool.runescape.wiki/w/Dust_devil) also describes different cannon rules within the Smoke Dungeon. A monster's cannon immunity alone cannot tell a player whether a cannon is allowed at a spot.

## Field inventory

On 24 December 2026 the [monster schema](https://oldschool.runescape.wiki/w/Bucket:Infobox_monster?action=raw) defined 57 fields. Two more page fields were available to queries. The following groups cover all 59.

| Use | Bucket fields |
| --- | --- |
| Source and version | `page_name`, `page_name_sub`, `name`, `version_anchor`, `default_version`, `id`, `image` |
| Slayer | `slayer_category`, `slayer_level`, `slayer_experience`, `assigned_by`, `uses_skill` |
| Combat overview | `combat_level`, `hitpoints`, `attack_style`, `attack_speed`, `max_hit`, `attribute`, `size`, `is_aggressive`, `poisonous`, `respawn_time`, `experience_bonus` |
| Combat levels | `attack_level`, `strength_level`, `defence_level`, `ranged_level`, `magic_level` |
| Attack and damage bonuses | `stab_attack_bonus`, `slash_attack_bonus`, `crush_attack_bonus`, `magic_attack_bonus`, `range_attack_bonus`, `attack_bonus`, `strength_bonus`, `range_strength_bonus`, `magic_damage_bonus` |
| Defence | `stab_defence_bonus`, `slash_defence_bonus`, `crush_defence_bonus`, `magic_defence_bonus`, `range_defence_bonus`, `light_range_defence_bonus`, `standard_range_defence_bonus`, `heavy_range_defence_bonus`, `flat_armour` |
| Weaknesses, immunities and resistances | `elemental_weakness`, `elemental_weakness_percent`, `poison_resistance`, `venom_resistance`, `thrall_immune`, `cannon_immune`, `burn_immune`, `magic_resistance`, `freeze_resistance` |
| Background | `examine`, `is_members_only`, `release_date`, `league_region` |

### How complete is it?

The [bulk sample](https://oldschool.runescape.wiki/api.php?action=bucket&format=json&query=bucket%28%27infobox_monster%27%29.select%28%27page_name%27%2C%27page_name_sub%27%2C%27image%27%2C%27id%27%2C%27slayer_category%27%2C%27slayer_level%27%2C%27slayer_experience%27%2C%27assigned_by%27%2C%27combat_level%27%2C%27name%27%2C%27version_anchor%27%2C%27hitpoints%27%2C%27attack_style%27%2C%27attribute%27%2C%27elemental_weakness%27%2C%27elemental_weakness_percent%27%2C%27max_hit%27%2C%27attack_speed%27%2C%27respawn_time%27%2C%27cannon_immune%27%2C%27is_aggressive%27%29.limit%285000%29.run%28%29) returned 3,377 records. Of these, 1,487 rows across 698 pages had at least one Slayer category other than blank, “No” or “None”. These include special modes, alternate forms and bosses. The counts describe Wiki coverage, not a count of ordinary Slayer targets.

| Data present | Rows out of 1,487 |
| --- | ---: |
| Image reference | 1,487 |
| NPC ID | 1,486 |
| Max hit | 1,468 |
| Slayer XP | 1,359 |
| Elemental weakness value | 929 |
| Respawn time | 917 |
| Slayer level | 293 |

Missing data can mean unknown, inapplicable or a value recorded elsewhere. Some weakness values explicitly say “None”. Keep unknowns distinct from zero and immunity. Use the assignment table for the required Slayer level. Keep fractional XP and labelled max hits. Strip presentation markup without discarding conditions.

## Recommended data relationships

- **Assignment** carries the task name, aliases, level, masters, gear requirements, guide title and references to eligible monsters. For example, Brine rat belongs to both Brine rats and Rats.
- **Monster** groups versions under one source page. Keep one record for the page and reference it wherever needed.
- **Version** carries its label, list of NPC IDs, stats, image title and optional Wiki section. In the sample, 254 rows had multiple IDs and 146 rows had multiple Slayer categories. Some IDs were shared or prefixed with `hist` or `override`. Even `page_name_sub` repeated for some bosses. Preserve the original identifiers and investigate ambiguous matches before using them for in-game detection.
- **Location** can later carry a name, floor, map ID, coordinates and links to the versions found there. The [Locline schema](https://oldschool.runescape.wiki/w/Bucket:Locline?action=raw) has coordinates, map ID, plane, membership and league region. Read the human-readable place name from the location table. Both Smoke Dungeon and Catacombs spawn rows say `Dust devil#Regular`, so joining records on the text after the hash would fail.

For phase 1, make these distinctions in the generator and export a compact JSON view for the current plugin. A later version picker could use a second export of monster records from the same generator. This avoids maintaining two catalogues by hand.

## Images and links

Use the page title for the article and the version anchor where the Wiki supports it. A file reference like `File:Dust devil.png` can be resolved with [MediaWiki imageinfo](https://www.mediawiki.org/wiki/API:Imageinfo). This [live example](https://oldschool.runescape.wiki/api.php?action=query&format=json&formatversion=2&prop=imageinfo&iiprop=url%7Csize%7Cmime&iiurlwidth=64&titles=File%3ADust%20devil.png) returns the description page, original URL, thumbnail URL, dimensions and MIME type.

Choose artwork deliberately. [Sand Crab](https://oldschool.runescape.wiki/w/Sand_Crab?action=bucket) has a hidden version with a rocks image. [Mutated Bloodveld](https://oldschool.runescape.wiki/w/Mutated_Bloodveld?action=bucket) returned Christmas artwork in this sample. Keep existing bundled icons and use the Slayer icon for gaps. Future imports should select a preferred version, review the [file notice](https://oldschool.runescape.wiki/w/File:Dust_devil.png) and [media terms](https://meta.weirdgloop.org/w/Licensing), and store approved assets locally.

## Further opportunities

The [combat achievement query](https://oldschool.runescape.wiki/api.php?action=bucket&format=json&query=bucket%28%27combat_achievement%27%29.select%28%27name%27%2C%27monster%27%2C%27tier%27%2C%27type%27%29.where%28%27monster%27%2C%27Abyssal%20Sire%27%29.limit%283%29.run%28%29) returns tasks, tiers and types for Abyssal Sire. It could help a player choose a boss variant. A [drops query](https://oldschool.runescape.wiki/api.php?action=bucket&format=json&query=bucket%28%27dropsline%27%29.select%28%27page_name%27%2C%27item_name%27%2C%27drop_json%27%29.where%28%27page_name%27%2C%27Abyssal%20demon%27%29.limit%281%29.run%28%29) returns an item and nested drop data including quantity, rarity and the source version. Recommended equipment is available on some guide pages as embedded JSON with Wiki markup. A recommended loadout needs separate treatment from mandatory gear.

All figures are a snapshot. The linked API queries return current results. Data summarised and adapted from the linked Old School RuneScape Wiki pages by their contributors, under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
