from unittest import TestCase

from tools.slayer.assignments import Place
from tools.slayer.locations import Locations, entrance_report, parse_entrances
from tools.slayer.tests.fixtures import DUNGEONS


class LocationTests(TestCase):
    def setUp(self):
        self.entrances = parse_entrances(DUNGEONS)
        self.places = Locations(self.entrances, {})

    def test_shared_place_keeps_both_entrances_and_a_local_qualifier(self):
        name = "Wilderness Slayer Cave"
        first = self.places.reference(Place(name, name))
        other = self.places.reference(Place(name + " (level 2)", name))
        self.assertEqual({"location": "wilderness-slayer-cave"}, first)
        self.assertEqual(first["location"], other["location"])
        self.assertEqual(name + " (level 2)", other["label"])
        self.assertEqual(1, len(self.places.records))
        cave = self.places.records["wilderness-slayer-cave"]
        self.assertEqual(name, cave["wikiPage"])
        self.assertEqual(
            [
                {"id": "CAVE_N", "x": 3292, "y": 3746, "plane": 0},
                {"id": "CAVE_S", "x": 3259, "y": 3666, "plane": 0},
            ],
            cave["entrances"],
        )

    def test_link_to_nearby_landmark_does_not_grant_an_entrance(self):
        for label in ["Near Abandoned Mine", "Abandoned Mine outskirts", "Various locations"]:
            ref = self.places.reference(Place(label, "Abandoned Mine"))
            self.assertEqual([], self.places.records[ref["location"]]["entrances"])

    def test_alias_selects_the_entire_group_and_never_a_nearby_name(self):
        places = Locations(self.entrances, {"Wildy cave": "Wilderness Slayer Cave"})
        places.reference(Place("Wildy cave"))
        self.assertEqual(2, len(places.records["wildy-cave"]["entrances"]))
        with self.assertRaisesRegex(ValueError, "Missing dungeon"):
            Locations(self.entrances, {"Cave": "Missing dungeon"})

    def test_changed_source_schema_duplicate_ids_and_invalid_planes_are_rejected(self):
        for source in [
            "",
            DUNGEONS.replace("3746", "null"),
            DUNGEONS.replace("CAVE_N", "CAVE_S"),
            DUNGEONS.replace("3666, 0", "3666, 9"),
        ]:
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_entrances(source)

    def test_review_includes_gains_changes_losses_and_unresolved(self):
        self.places.reference(Place("Abandoned Mine"))
        self.places.reference(Place("Wilderness Slayer Cave"))
        self.places.reference(Place("Near Abandoned Mine"))
        previous = {
            "abandoned-mine": {"entrances": [{"id": "MINE", "x": 1, "y": 2, "plane": 0}]},
            "former": {"entrances": [{"id": "OLD", "x": 3, "y": 4, "plane": 0}]},
        }
        review = entrance_report(previous, self.places.records)
        for value in ["CAVE_N", "CAVE_S", "MINE", "OLD", "Near Abandoned Mine", "Multiple"]:
            self.assertIn(value, review)

    def test_report_flags_possible_non_surface_pins_without_discarding_them(self):
        source = 'DEEP("Dungeon", new WorldPoint(1439, 9602, 0));'
        places = Locations(parse_entrances(source), {})
        places.reference(Place("Dungeon"))
        review = entrance_report(places.records, places.records)
        self.assertIn("Check map layer", review)
        self.assertIn("DEEP", review)
        self.assertEqual(9602, places.records["dungeon"]["entrances"][0]["y"])
