import json
from pathlib import Path
from unittest import TestCase

from tools.slayer.catalogue import build_catalogue, plural
from tools.slayer.tests.fixtures import DUNGEONS, sample, version


def build(snapshot, rules=None, image_versions=None):
    return build_catalogue(snapshot, DUNGEONS, rules or {}, {}, image_versions or {})


class CatalogueTests(TestCase):
    def test_target_aliases_handle_irregular_plurals_and_wiki_titles(self):
        for page, alias in {
            "Warped Jelly": "Warped Jellies",
            "Ice wolf": "Ice wolves",
            "Cow calf": "Cow calves",
            "Chaos dwarf": "Chaos dwarves",
            "Cyclops": "Cyclopes",
            "Cave goblin (monster)": "Cave goblins",
            "Sea Snake Young": "Sea Snake Young",
            "Vyrewatch": "Vyrewatch",
        }.items():
            with self.subTest(page=page):
                self.assertEqual(alias, plural(page))

    def test_versions_keep_their_stats_and_only_explicit_place_matches(self):
        snapshot = sample()
        normal = version()
        normal.update(version_anchor="Smoke Dungeon", combat_level=93, slayer_experience=105.5)
        second = version(npc="7249")
        second.update(version_anchor="Catacombs of Kourend", combat_level=110)
        third = version(npc="11238")
        third.update(version_anchor="Regular", combat_level=93, slayer_experience=0)
        snapshot["rows"] = [normal, second, third]
        catalogue = build(snapshot)
        task = catalogue.assignments["Dust devils"]
        self.assertEqual(["Dust devil"], task["aliases"])
        self.assertEqual([{"monster": "Dust devil"}], task["targets"])
        self.assertEqual(["Choke devil"], task["alternatives"])
        versions = catalogue.monsters["Dust devil"]["versions"]
        self.assertEqual([7249], versions["Catacombs of Kourend"]["npcIds"])
        self.assertEqual(110, versions["Catacombs of Kourend"]["combatLevel"])
        self.assertEqual("smoke-dungeon", versions["Smoke Dungeon"]["location"])
        self.assertEqual(105.5, versions["Smoke Dungeon"]["slayerXp"])
        self.assertNotIn("location", versions["Regular"])
        self.assertEqual(0, versions["Regular"]["slayerXp"])
        snapshot["rows"].reverse()
        self.assertEqual(catalogue, build(snapshot))

    def test_excludes_other_categories_and_special_modes(self):
        snapshot = sample()
        snapshot["rows"] += [
            dict(version(), version_anchor="Deadman"),
            dict(version(), slayer_category=["Other"], version_anchor="Wrong"),
        ]
        self.assertEqual(["Normal"], list(build(snapshot).monsters["Dust devil"]["versions"]))

    def test_metal_dragon_locations_preserve_their_target(self):
        snapshot = sample()
        snapshot["tasks"] = snapshot["tasks"].replace("Dust devils", "Metal dragons")
        snapshot["rows"] = [dict(version("Rune dragon"), slayer_category=["Metal Dragons"])]
        task = build(snapshot).assignments["Metal dragons"]
        self.assertEqual("Rune dragon", task["targets"][0]["monster"])
        self.assertEqual(["Rune dragons"], task["targets"][0]["aliases"])
        self.assertEqual(
            [{"location": "lithkren-vault", "monster": "Rune dragon"}], task["locations"]
        )

    def test_stale_rules_missing_members_and_conflicting_versions_fail(self):
        with self.assertRaisesRegex(ValueError, "Stale"):
            build(sample(), {"Gone": {}})
        for rows in [[], [version(npc="?")], [version(), version(style="Magic")]]:
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, "Dust devil"):
                build(dict(sample(), rows=rows))

    def test_same_anchor_at_different_levels_is_not_one_version(self):
        rows = [
            dict(
                version(npc="75"),
                page_name_sub="Dust devil#Level 21, 2",
                version_anchor="2 (Plain)",
            ),
            dict(
                version(npc="71"),
                page_name_sub="Dust devil#Level 22, 2",
                version_anchor="2 (Plain)",
            ),
        ]
        monster = build(dict(sample(), rows=rows)).monsters["Dust devil"]
        self.assertEqual({"Level 21, 2", "Level 22, 2"}, monster["versions"].keys())

    def test_shared_page_keeps_category_restrictions(self):
        snapshot = sample()
        first = snapshot["tasks"]
        second = first[first.index("<tr><td>") : first.index("</table>")].replace(
            "Dust devils", "Devils"
        )
        snapshot["tasks"] = first.replace("</table>", second + "</table>")
        snapshot["rows"].append(
            dict(version(npc="900"), slayer_category=["Devils"], version_anchor="Other")
        )
        rules = {"Devils": {"members": ["Dust devil"], "reason": "Shared", "source": "Devils"}}
        catalogue = build(snapshot, rules)
        self.assertEqual({"dust_devil.png": "File:Dust devil.png"}, catalogue.image_sources)
        self.assertEqual(["Normal"], catalogue.assignments["Dust devils"]["targets"][0]["versions"])
        self.assertEqual(["Other"], catalogue.assignments["Devils"]["targets"][0]["versions"])

    def test_unknown_corrections_and_case_only_duplicate_links(self):
        with self.assertRaisesRegex(ValueError, "membrs"):
            build(
                sample(),
                {"Dust devils": {"membrs": ["Dust devil"], "reason": "Test", "source": "Test"}},
            )
        snapshot = sample()
        snapshot["tasks"] = snapshot["tasks"].replace("Choke devil", "Dust Devil")
        self.assertFalse(build(snapshot).assignments["Dust devils"]["alternatives"])

    def test_stale_entrance_alias_is_reported(self):
        with self.assertRaisesRegex(ValueError, "Forgotten cave"):
            build_catalogue(sample(), DUNGEONS, {}, {"Forgotten cave": "Abandoned Mine"})

    def test_duplicate_members_and_malformed_fallback_are_rejected(self):
        for rule in [{"members": ["Dust devil", "Dust devil"]}, {"fallbackLocations": "Mine"}]:
            with (
                self.subTest(rule=rule),
                self.assertRaisesRegex(ValueError, "Dust devils.*invalid"),
            ):
                build(sample(), {"Dust devils": dict(rule, reason="Test", source="Guide")})

    def test_seasonal_default_uses_stable_monster_filename(self):
        rows = [
            dict(version(), image=["File:Dust devil (Christmas).png"]),
            dict(version(), version_anchor="Other", default_version=False),
        ]
        catalogue = build(dict(sample(), rows=rows))
        self.assertEqual("dust_devil.png", catalogue.monsters["Dust devil"].get("image"))
        self.assertEqual(
            {"dust_devil.png": "File:Dust devil (Christmas).png"}, catalogue.image_sources
        )

    def test_different_default_images_need_an_eligible_version(self):
        rows = [version(), dict(version(), version_anchor="Other", image=["File:Other.png"])]
        snapshot = dict(sample(), rows=rows)
        with self.assertRaisesRegex(ValueError, "Dust devil.*image version"):
            build(snapshot)
        catalogue = build(snapshot, image_versions={"Dust devil": "Other"})
        self.assertEqual("File:Other.png", catalogue.image_sources["dust_devil.png"])

    def test_group_has_a_default_and_a_portrait_for_every_regular_target(self):
        snapshot = dict(sample(), rows=[version(), version("Second devil")])
        rule = {
            "members": ["Dust devil", "Second devil"],
            "reason": "Group",
            "source": "Dust devil",
        }
        for choice in [None, "Choke devil"]:
            rule["defaultMonster"] = choice
            with self.assertRaisesRegex(ValueError, "Dust devils.*defaultMonster"):
                build(snapshot, {"Dust devils": rule})
        rule["defaultMonster"] = "Second devil"
        catalogue = build(snapshot, {"Dust devils": rule})
        self.assertEqual("Second devil", catalogue.assignments["Dust devils"]["defaultMonster"])
        self.assertEqual(
            {"dust_devil.png": "File:Dust devil.png", "second_devil.png": "File:Second devil.png"},
            catalogue.image_sources,
        )
        self.assertNotIn("image", catalogue.assignments["Dust devils"])

    def test_non_default_eligible_version_needs_an_explicit_choice(self):
        snapshot = dict(sample(), rows=[dict(version(), default_version=False)])
        with self.assertRaisesRegex(ValueError, "Dust devil.*image"):
            build(snapshot)
        catalogue = build(snapshot, image_versions={"Dust devil": "Normal"})
        self.assertEqual("File:Dust devil.png", catalogue.image_sources["dust_devil.png"])
        with self.assertRaisesRegex(ValueError, "Dust devil"):
            build(snapshot, image_versions={"Dust devil": "Missing"})

    def test_missing_or_ambiguous_default_fails(self):
        for row in [
            dict(version(), default_version=False),
            dict(version(), image=[]),
            dict(version(), image=["File:A.png", "File:B.png"]),
        ]:
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "Dust devil.*image"):
                build(dict(sample(), rows=[row]))

    def test_unsafe_and_colliding_monster_paths_are_rejected(self):
        for members in [["../Dust devil"], ["Guard (town)", "Guard town"]]:
            snapshot = dict(sample(), rows=[version(page) for page in members])
            rule = {
                "members": members,
                "defaultMonster": members[0],
                "source": "Dust devil",
                "reason": "Test",
            }
            with self.assertRaisesRegex(ValueError, "image filename"):
                build(snapshot, {"Dust devils": rule})

    def test_metal_dragons_use_reviewed_protection_and_target_search_aliases(self):
        snapshot = sample()
        snapshot["tasks"] = snapshot["tasks"].replace("Dust devils", "Metal dragons")
        snapshot["metals"] = snapshot["metals"].replace(
            "</table>",
            """
        <tr><td><a title="Steel dragon">Steel dragon</a></td>
        <td><ul><li>Brimhaven Dungeon</li></ul></td></tr></table>""",
        )
        snapshot["rows"] = [
            dict(version(page), slayer_category=["Metal Dragons"])
            for page in ("Steel dragon", "Rune dragon")
        ]
        rules = json.loads((Path(__file__).parents[1] / "overrides.json").read_text())
        task = build(snapshot, {"Metal dragons": rules["Metal dragons"]}).assignments[
            "Metal dragons"
        ]
        gear = " ".join(task["itemsRequired"]).lower()
        self.assertIn("anti-dragon shield", gear)
        self.assertIn("super antifire", gear)
        rune = next(t for t in task["targets"] if t["monster"] == "Rune dragon")
        self.assertIn("Rune dragons", rune["aliases"])

    def test_target_gear_can_replace_or_explicitly_clear_the_default(self):
        snapshot = dict(sample(), rows=[version(), version("Second devil"), version("Third devil")])
        rule = {
            "members": ["Dust devil", "Second devil", "Third devil"],
            "defaultMonster": "Dust devil",
            "itemsByMonster": {"Second devil": ["Spade"], "Third devil": []},
            "reason": "Group",
            "source": "Guide",
        }
        task = build(snapshot, {"Dust devils": rule}).assignments["Dust devils"]
        first, second, third = task["targets"]
        self.assertNotIn("itemsRequired", first)
        self.assertEqual(["Spade"], second["itemsRequired"])
        self.assertEqual([], third["itemsRequired"])
        for invalid in [
            {"Wrong devil": ["Spade"]},
            {"Dust devil": "Spade"},
            {"Dust devil": [""]},
            [],
        ]:
            rule["itemsByMonster"] = invalid
            with (
                self.subTest(invalid=invalid),
                self.assertRaisesRegex(ValueError, "itemsByMonster"),
            ):
                build(snapshot, {"Dust devils": rule})

    def test_report_suggests_only_matched_alternatives_without_promoting_them(self):
        snapshot = sample()
        snapshot["tasks"] = snapshot["tasks"].replace(
            '<a title="Superior slayer monster"><img></a>\n<a title="Choke devil">Choke devil</a>',
            """<ul>
        <li><a title="Superior slayer monster"><img></a><a title="Choke devil">Choke devil</a></li>
        <li><a title="Other devil">Other devil</a></li>
        <li><a title="Boss devil">Boss devil</a></li>
        <li><a title="Unrelated">Unrelated</a></li></ul>""",
        )
        snapshot["rows"] += [
            version("Other devil"),
            version("Choke devil"),
            dict(version("Boss devil"), slayer_category=["Dust Devils", "Bosses"]),
        ]
        catalogue = build(snapshot)
        self.assertEqual(["Dust devils — Other devil"], catalogue.candidates)
        self.assertEqual(["Dust devil"], list(catalogue.monsters))
        self.assertIn("Other devil", catalogue.assignments["Dust devils"]["alternatives"])
