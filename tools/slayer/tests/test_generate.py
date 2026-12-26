import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from tools.slayer.catalogue import build_catalogue
from tools.slayer.generate import publish, removal_report
from tools.slayer.tests.fixtures import DUNGEON_NOTICE, DUNGEONS, image_page, png, sample


class GenerationTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.data = Path(directory.name)
        page = image_page("File:Dust devil.png", "https://oldschool.runescape.wiki/images/dust.png")
        self.enterContext(
            patch("tools.slayer.sources.request", return_value={"query": {"pages": [page]}})
        )
        self.download = self.enterContext(
            patch("tools.slayer.sources.download", return_value=png())
        )
        self.catalogue = build_catalogue(sample(), DUNGEONS, {}, {})

    def snapshot(self):
        return {
            file.relative_to(self.data).as_posix(): file.read_bytes()
            for file in self.data.rglob("*")
            if file.is_file()
        }

    def test_repeatable_generation_leaves_other_resources_alone(self):
        (self.data / "tasks.json").write_text('{"Dust devil": {}}')
        publish(self.catalogue, DUNGEONS, self.data)
        first = self.snapshot()
        self.assertEqual(b'{"Dust devil": {}}', first["tasks.json"])
        self.assertEqual(png(), first["images/dust_devil.png"])
        self.assertEqual(self.catalogue.monsters, json.loads(first["monsters.json"]))
        self.assertEqual([], publish(self.catalogue, DUNGEONS, self.data))
        self.assertEqual(first, self.snapshot())

    def test_can_rebuild_a_missing_data_directory(self):
        data = self.data / "resources" / "data"
        publish(self.catalogue, DUNGEONS, data)
        self.assertTrue((data / "assignments.json").is_file())
        self.assertTrue((data / "images/dust_devil.png").is_file())
        self.assertEqual([], publish(self.catalogue, DUNGEONS, data))

    def test_notice_credits_the_wiki_artwork_and_runelite_separately(self):
        publish(self.catalogue, DUNGEONS, self.data)
        notice = (self.data / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("https://creativecommons.org/licenses/by-nc-sa/3.0/", notice)
        self.assertIn("https://oldschool.runescape.wiki/w/Slayer_task/Dust_devils", notice)
        self.assertIn("Jagex", notice)
        self.assertIn("https://meta.weirdgloop.org/w/Licensing#Non-text_files", notice)
        self.assertIn("images/dust_devil.png", notice)
        self.assertIn("https://oldschool.runescape.wiki/w/File:Dust_devil.png", notice)
        self.assertIn("2026-12-01T12:34:56Z", notice)
        self.assertIn(DUNGEON_NOTICE, notice)
        self.assertNotIn("new WorldPoint", notice)

    def test_unrecognised_runelite_licence_preserves_the_previous_catalogue(self):
        publish(self.catalogue, DUNGEONS, self.data)
        before = self.snapshot()
        for source in ("package example;", "/* unrelated comment */", "/* Copyright (c) Example"):
            with (
                self.subTest(source=source),
                self.assertRaisesRegex(ValueError, "RuneLite licence"),
            ):
                publish(self.catalogue, source, self.data)
            self.assertEqual(before, self.snapshot())

    def test_invalid_reference_cannot_partially_publish(self):
        publish(self.catalogue, DUNGEONS, self.data)
        first = self.snapshot()
        del self.catalogue.locations["smoke-dungeon"]
        with self.assertRaisesRegex(ValueError, "smoke-dungeon"):
            publish(self.catalogue, DUNGEONS.replace("Example", "Updated"), self.data)
        self.assertEqual(first, self.snapshot())

    def test_legacy_search_names_are_preserved_during_migration(self):
        (self.data / "tasks.json").write_text('{"Abyssal demon": {}}')
        with self.assertRaisesRegex(ValueError, "Abyssal demon"):
            publish(self.catalogue, DUNGEONS, self.data)
        self.assertEqual({"tasks.json"}, self.snapshot().keys())

    def test_previously_known_aliases_cannot_disappear_silently(self):
        self.catalogue.assignments["Dust devils"]["aliases"].append("Dusties")
        publish(self.catalogue, DUNGEONS, self.data)
        first = self.snapshot()
        self.catalogue.assignments["Dust devils"]["aliases"] = []
        with self.assertRaisesRegex(ValueError, "Dusties"):
            publish(self.catalogue, DUNGEONS, self.data)
        self.assertEqual(first, self.snapshot())

    def test_search_alias_can_move_from_assignment_to_target(self):
        task = self.catalogue.assignments["Dust devils"]
        task["aliases"].append("Dusties")
        publish(self.catalogue, DUNGEONS, self.data)
        task["targets"][0]["aliases"] = [task["aliases"].pop()]
        self.assertEqual(["assignments.json"], publish(self.catalogue, DUNGEONS, self.data))

    def test_generic_placeholder_cannot_replace_a_specific_location(self):
        publish(self.catalogue, DUNGEONS, self.data)
        changed = sample()
        changed["tasks"] = changed["tasks"].replace(
            "<li>Smoke Dungeon</li><li>Catacombs of Kourend</li>", "<li>Various locations</li>"
        )
        with self.assertRaisesRegex(ValueError, "Dust devils.*locations"):
            publish(build_catalogue(changed, DUNGEONS, {}, {}), DUNGEONS, self.data)

    def test_missing_per_version_stats_do_not_clear_the_last_good_copy(self):
        publish(self.catalogue, DUNGEONS, self.data)
        first = self.snapshot()
        changed = sample()
        del changed["rows"][0]["hitpoints"]
        with self.assertRaisesRegex(ValueError, "Dust devil.*hitpoints"):
            publish(build_catalogue(changed, DUNGEONS, {}, {}), DUNGEONS, self.data)
        self.assertEqual(first, self.snapshot())

    def test_bad_version_location_rejected_before_publish(self):
        self.catalogue.monsters["Dust devil"]["versions"]["Normal"]["location"] = "unknown"
        with self.assertRaisesRegex(ValueError, "unknown"):
            publish(self.catalogue, DUNGEONS, self.data)
        self.assertEqual({}, self.snapshot())

    def test_invalid_dragon_location_owner_is_rejected(self):
        self.catalogue.assignments["Dust devils"]["locations"][0]["monster"] = "Rune dragon"
        with self.assertRaisesRegex(ValueError, "Rune dragon"):
            publish(self.catalogue, DUNGEONS, self.data)

    def test_failed_portrait_preserves_previous_catalogue_and_notice(self):
        publish(self.catalogue, DUNGEONS, self.data)
        first = self.snapshot()
        self.catalogue.assignments["Dust devils"]["levelRequired"] = 70
        self.download.return_value = b"truncated"
        with self.assertRaisesRegex(ValueError, "Dust devil"):
            publish(self.catalogue, DUNGEONS.replace("Example", "Updated"), self.data)
        self.assertEqual(first, self.snapshot())

    def test_new_artwork_can_replace_a_portrait_without_changing_task_data(self):
        publish(self.catalogue, DUNGEONS, self.data)
        self.download.return_value = png((128, 64))
        self.assertEqual(["images/dust_devil.png"], publish(self.catalogue, DUNGEONS, self.data))
        self.assertEqual(png((128, 64)), self.snapshot()["images/dust_devil.png"])

    def test_every_monster_must_have_a_matching_portrait(self):
        self.catalogue.image_sources.clear()
        with self.assertRaisesRegex(ValueError, "portrait"):
            publish(self.catalogue, DUNGEONS, self.data)
        self.assertEqual({}, self.snapshot())

    def test_cleanup_is_limited_to_retired_portraits_after_a_successful_refresh(self):
        publish(self.catalogue, DUNGEONS, self.data)
        old = self.data / "images/retired.png"
        old.write_bytes(png())
        keep = self.data / "images/personal.png"
        keep.write_bytes(png())
        previous = json.loads((self.data / "monsters.json").read_text())
        previous["Retired"] = {"image": "retired.png", "versions": {}}
        (self.data / "monsters.json").write_text(json.dumps(previous))
        self.download.return_value = b"truncated"
        with self.assertRaises(ValueError):
            publish(self.catalogue, DUNGEONS, self.data)
        self.assertTrue(old.exists())
        self.download.return_value = png()
        changed = publish(self.catalogue, DUNGEONS, self.data)
        self.assertIn("images/retired.png", changed)
        self.assertFalse(old.exists())
        self.assertTrue(keep.exists())
        self.assertEqual([], publish(self.catalogue, DUNGEONS, self.data))

    def test_cleanup_rejects_unsafe_paths_from_previous_catalogue(self):
        publish(self.catalogue, DUNGEONS, self.data)
        (self.data / "monsters.json").write_text(
            '{"Old":{"image":"../personal.png","versions":{}}}'
        )
        (self.data / "personal.png").write_bytes(png())
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "image filename"):
            publish(self.catalogue, DUNGEONS, self.data)
        self.assertEqual(before, self.snapshot())

    def test_review_lists_removed_monsters_and_versions(self):
        previous = {
            "Old": {"versions": {"Normal": {}}},
            "Dust devil": {"versions": {"Gone": {}, "Normal": {}}},
        }
        review = removal_report(previous, self.catalogue.monsters)
        self.assertIn("Removed monsters (1)", review)
        self.assertIn("Old", review)
        self.assertIn("Removed versions (1)", review)
        self.assertIn("Dust devil — Gone", review)
        self.assertNotIn("Normal", review)
