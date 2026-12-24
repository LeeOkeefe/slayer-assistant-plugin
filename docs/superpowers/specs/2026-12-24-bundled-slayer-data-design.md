# Phase 1 — Keeping Slayer Assistant data current

## Decision

Generate a reviewed catalogue centrally, bundle it in the plugin and batch corrections into occasional Plugin Hub releases. This release model keeps maintenance low. The refresh schedule, generator and migration details below are proposed implementation choices.

A successful refresh should answer two questions for the maintainer. What changed for players? Does anything need attention? Routine weeks with unchanged data should produce no commits or pull requests.

## Approaches

| Approach | Benefit | Maintenance cost |
| --- | --- | --- |
| **Bundled catalogue, selected** | One import serves everyone. Search and task details work offline. | Players get corrections with the next release. |
| Query Bucket in RuneLite | Players can see upstream edits immediately. | Every client must handle outages, caching, duplicate versions and changing Wiki formats. Parser fixes need a plugin release. |
| Download generated JSON with a bundled fallback | Independent data delivery, with central validation. | Adds hosting, version compatibility, client networking, caching and recovery. Revisit if waiting for releases becomes a recurring problem. |

The [Plugin Hub manifest](https://github.com/runelite/plugin-hub/blob/master/plugins/slayer-assistant) pins one commit. A merge here updates the next release candidate. Only a [manifest update](https://github.com/runelite/plugin-hub#updating-a-plugin) ships that candidate to players.

## What changes for players

Keep the existing search and five tabs. Search by an assignment or a previous task name. For example, typing “Rune dragon” finds **Metal dragons**. Its Wiki tab links to the group and individual dragons. Preserve the specific locations for each metal in the Locations tab, with the monster name on each line where needed. Use the existing Slayer skill icon when no monster image matches.

The first refresh should address [missing Crabs](https://github.com/LeeOkeefe/slayer-assistant-plugin/issues/49) and [Bloodveld locations](https://github.com/LeeOkeefe/slayer-assistant-plugin/issues/38). Map coordinates, new tabs, live task detection, remote downloads and automatic Plugin Hub submissions are outside phase 1.

## Where each field comes from

Use a standalone Python 3 tool under `tools/`. Local runs and GitHub Actions use the same entry point. Keep all network work out of Gradle, ordinary tests and the plugin. Support fetching a fresh snapshot, checking a candidate without writing it and replaying saved inputs offline.

| Source | Responsibility |
| --- | --- |
| [Wiki assignment list](https://oldschool.runescape.wiki/w/Slayer_task#List_of_assignments) via MediaWiki `action=parse` | One row per assignment. Read the task label and link target, Slayer level, assigning masters, locations, required equipment and explicitly listed alternatives and superiors. Identify columns by heading. |
| [Wiki Bucket API](https://oldschool.runescape.wiki/api.php?action=help&modules=bucket), `infobox_monster` | Read monster page names, versions, Slayer categories, attack styles and attributes in bulk. Match by category and page, accounting for multiple categories per monster. |
| Small reviewed overrides file | Resolve exceptional category names, ambiguous primary monsters, equipment alternatives and incomplete locations. Key by assignment, limit each correction to named fields and record a reason and source. |

Keep assignments, monster pages and their versions separate in the generator. A monster can count for several assignments and have several NPC IDs. Group versions under their source page and retain the version label and ID list. Neither a single NPC ID nor a page fragment uniquely identifies every row. Deduplicate identical facts and report conflicting rows. See the [Wiki data guide](../../wiki-data.md) for examples and field coverage.

Take assignment membership and masters from the assignment list. Bucket includes reanimations, boss components and seasonal variants. Use the assignment's explicit variant links for the Wiki tab. Exclude decorative icons, citations and unrelated links. Keep conditions such as “Terrorbirds only” and distinguish alternative gear from separate requirements.

Use the primary monster's normal versions for combat data. For group assignments use the qualifying regular members. Where confirmed versions or members differ, show “Varies” for that field, keep the relevant Wiki links and report the differences. If the importer cannot identify the right monster or tell normal versions from exceptional ones, stop and request a targeted override. Never select the first Bucket row arbitrarily.

Use a descriptive User-Agent with the project URL, bounded timeouts and limited retries with backoff. Respect rate limits, handle pagination and fail on API errors, truncation or missing required columns. Report source revisions when available, input counts and applied overrides in the run summary. Provide a bundled source notice and README credit with links to the contributing Wiki pages, modifications and [Wiki licensing terms](https://meta.weirdgloop.org/w/Licensing). Keep the code licence separate. Use existing artwork only.

## Catalogue and migration

Generate only the fields needed by the existing five tabs and search into `src/main/resources/data/tasks.json`. Continue using Gson and keep the existing task fields and types. Use the Wiki assignment label for both the name and the key. Add optional aliases for old search terms, a Wiki page title for the main link and a resource name for the existing image where necessary. Preserve direct monster links when a task guide becomes the main link. Use only Wiki page titles to construct links on the existing fixed Wiki host. Keep image lookups within the bundled monster directory.

The importer must reproduce its output from source inputs and reviewed rules alone. Use the checked-in catalogue only as a comparison baseline. Generate indented UTF-8 JSON in stable order. Remove duplicates, preserve meaningful grouping and exclude timestamps and revision churn. Validate before replacing any file.

The initial comparison against [Wiki revision 15436749](https://oldschool.runescape.wiki/w/Slayer_task?oldid=15436749) found 108 matching names after normalising plurals and case, seven additions and one consolidation. Treat these as migration checks, never permanent row counts.

- Cover Araxytes, Crabs, Custodian stalkers, Lesser Nagua, TzHaar, Venators and Warped creatures.
- Fold Bronze, Iron, Steel, Mithril, Adamant and Rune dragons into [Metal dragons](https://oldschool.runescape.wiki/w/Slayer_task/Metal_dragons#Monster_variants). Read the six names and their locations from that guide's monster variants table because the assignment table says “Varies”.
- Preserve lookup and partial search for all 114 previous names. Keep the old names as a regression fixture. Use case and inflection matching with explicit exceptions for renames and consolidation. Reserve exact aliases for unambiguous previous names. Shared variants such as Skotizo can link from multiple tasks. Verify images in a case-sensitive classpath. Unknown images must not prevent startup.

For the initial import and subsequent refreshes, report individual removals from a still-populated field in the PR when the complete source clearly supports the change. The maintainer can review them there. Block the update if an entire populated field disappears, a task is removed without a recognised migration, or parsing is incomplete. Intentional exceptions need a documented rule. A missing value must never silently turn into “None”.

## Refresh and release workflow

1. Check weekly and on manual dispatch from the default branch. Document one local refresh command and a dry run. GitHub can [disable schedules after 60 days of inactivity](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) in a public repository. Include re-enabling instructions.
2. Run offline tests and validate the full candidate. Fail on malformed fields, name or alias collisions, broken references, stale override targets or the data losses described above. Report the affected assignment, field and source. On failure leave the shipped data and any proposed update untouched.
3. Compare semantic records with the default branch. Summarise additions, removals and field changes, including missing artwork. A no-op creates no PR. If changes exist, create or update **one** bot-owned data PR in this repository. Avoid repeat commits when the pending candidate is identical. Flag a superseded pending update when the source reverts.
4. Limit automated changes to generated data and attribution. Grant write permissions only to the publishing job. Treat Wiki values as data throughout. Use the built-in token and document [GitHub's PR creation setting](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository). If publishing is unavailable, retain the validated candidate and report as workflow artifacts with a clear failure message.
5. The maintainer reviews and merges data changes. Batch minor corrections with the next planned release. A missing assignment can justify releasing sooner. No automatic merge, version bump or upstream PR.

## Acceptance checks

- Offline fixtures exercise plural names, duplicate monster versions, a multi-category monster, variant links, conditional gear, a missing icon and the metal dragon migration. Bloodveld includes the Catacombs of Kourend. Crabs is present without requiring a map table.
- Replay identical inputs twice for byte-identical output. Simulate an incomplete response, schema change and accidental deletion. Each must fail without overwriting good data.
- Load the complete resource in a Java test, check the previous names and representative Wiki links, and verify search and all tab fields remain usable without network access.
- Show a live migration report against the existing catalogue. Exercise the no-change, changed and invalid workflow paths without publishing a real PR during development.

The builder can choose the parser library, test layout, exact command names and workflow implementation. Keep generator dependencies outside the plugin and document how to fix a flagged exception.
