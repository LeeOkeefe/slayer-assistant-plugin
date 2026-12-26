[![Plugin Hub installs](https://img.shields.io/endpoint?url=https://api.runelite.net/pluginhub/shields/installs/plugin/slayer-assistant)](https://runelite.net/plugin-hub)
[![Plugin Hub rank](https://img.shields.io/endpoint?url=https://api.runelite.net/pluginhub/shields/rank/plugin/slayer-assistant&color=blueviolet)](https://runelite.net/plugin-hub)

<a href="https://www.buymeacoffee.com/LeeOkeefe" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 50px !important;width: 190px !important;" ></a>

# Slayer Assistant

Look up a Slayer assignment or monster in the RuneLite sidebar. The plugin bundles its catalogue and portraits, so you can browse them offline.

Search for **Rune dragons** and open **Metal dragons**. Rune dragon is already selected. Use the selector above the portrait to switch to Bronze dragon, or choose **Close** to return to your search.

<img src="docs/sidebar.png" width="691" alt="Dragon search results, Rune dragon locations and Bronze dragon combat details in RuneLite">

| Tab | What it shows |
| --- | --- |
| Locations | Locations for the selected monster. **Assignment locations** covers the whole task, so some places may only have other monsters. |
| Items | Required equipment, including exceptions for the selected monster. |
| Combat | Attack styles and attributes across the monster’s eligible versions. |
| Masters | Slayer masters who assign the task and any listed unlocks. |
| Wiki | The selected monster’s page, plus any task guide and alternative monsters. |

## Contributing

Open an issue to discuss a new feature. For code changes, run `bash gradlew cleanProcessResources test jar` with JDK 11. To update the bundled data and portraits, follow the [catalogue refresh guide](tools/slayer/README.md).

## Credits

The [Old School RuneScape Wiki](https://oldschool.runescape.wiki/) and its contributors provide the Slayer data. Game artwork © Jagex Ltd. See [sources and licences](src/main/resources/data/SOURCES.md) for the adapted Wiki data, individual portraits and RuneLite entrance data.
