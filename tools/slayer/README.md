# Refresh the Slayer catalogue

The plugin still reads `data/tasks.json` and its original artwork. This manual importer refreshes the new catalogue alongside them and checks that all existing task names remain searchable.

## Run from the repository root

Set up Python 3.12 or newer once. Gradle’s `clean` task removes this environment and the local reports.

```sh
python3 -m venv build/slayer-env
build/slayer-env/bin/python -m pip install -r tools/slayer/requirements.txt
```

Run the offline tests, then refresh from the Wiki and RuneLite. Start with a clean [data directory](../../src/main/resources/data) so the diff shows only this refresh.

```sh
build/slayer-env/bin/python -m unittest discover -s tools/slayer/tests
build/slayer-env/bin/python tools/slayer/generate.py
git status --short --untracked-files=all -- src/main/resources/data
git diff -- src/main/resources/data
```

A download, parsing or validation error leaves the previous catalogue in place. A successful refresh replaces changed files and removes only portraits retired from the previous catalogue. Identical inputs produce no Git changes.

## Review changes

- Check new and changed portraits against [SOURCES.md](../../src/main/resources/data/SOURCES.md). Each credit links to the Wiki file page and records the revision time. The [Wiki’s media policy](https://meta.weirdgloop.org/w/Licensing#Non-text_files) points to individual file notices. Check artwork redistribution rights before publishing.
- Read both reports before refreshing again. `build/slayer/catalogue.txt` lists removed monsters, removed versions and potential new targets. `build/slayer/entrances.txt` lists entrance changes, multiple matches, possible map layer issues and unmatched places.
- Commit the reviewed JSON, portraits and credits together. Make corrections in the importer or its configuration, then regenerate. The reports stay local.

## How the files fit together

| File | Key | Contents |
| --- | --- | --- |
| `assignments.json` | Task name | Masters, level, equipment, notes, guide, targets, alternatives and location references |
| `monsters.json` | Wiki page title | Portrait and versions with NPC IDs, categories, combat stats and optional Slayer XP |
| `locations.json` | Location ID | Shared name, optional Wiki page and candidate dungeon entrances |
| `images/*.png` | Monster’s `image` field | One proportional Wiki thumbnail per monster, up to 128 × 128 pixels |
| `SOURCES.md` | | Wiki attribution, portrait credits and RuneLite licence |

A **target** links an assignment to a monster. Its aliases select that monster in search. An optional `versions` list restricts which versions count for the task. Version keys use the Wiki subpage suffix, the version anchor or `default`, in that order.

A location reference can include a floor label or identify a particular monster, as in the [metal dragon guide](https://oldschool.runescape.wiki/w/Slayer_task/Metal_dragons). A version links to a location only when its name matches a place listed for that target. Two Dust devil versions are level 93, so combat level alone would be ambiguous.

## Maintain the importer

- **Assignments.** [assignments.py](assignments.py) parses the [Wiki task table](https://oldschool.runescape.wiki/w/Slayer_task). [catalogue.py](catalogue.py) matches its entries to the `infobox_monster` Bucket by Slayer category. A category can also contain bosses and special encounters. Check the guide before adding a page to `members` in [overrides.json](overrides.json). Choose a `defaultMonster` for each group and record a reason and source. The `members` list selects pages. [monsters.py](monsters.py) filters individual versions.
- **Equipment.** Targets inherit the task’s equipment. Use `itemsByMonster` to replace it for one target, such as a spade for Brine rat under Rats. An empty list clears it, as for Baby black dragon. Use `itemsRequired` for a task-wide correction.
- **Portraits.** Portraits follow the default Wiki image, including seasonal artwork. If eligible versions disagree or have no default, select a version key in [image_versions.json](image_versions.json).
- **Entrances.** [locations.py](locations.py) matches dungeon names, ignoring case. A floor can share a parent dungeon, but “Near Abandoned Mine” stays separate. Verify any [entrance alias](entrance_aliases.json) in game. Check destination, access, map layer and Wilderness risk before using a candidate as a marker.
- **RuneLite updates.** Review the new `DungeonLocation.java` and licence. Update the version and SHA-256 of the unmodified source in [sources.py](sources.py), regenerate and review the entrance report.

For Python changes, run `ruff check tools/slayer` and `ruff format --check tools/slayer` if Ruff is installed.
