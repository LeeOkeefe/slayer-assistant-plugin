from unittest import TestCase

from tools.slayer.assignments import Alternative, parse_assignments, parse_metal_dragons
from tools.slayer.tests.fixtures import METALS, TABLE


class AssignmentTests(TestCase):
    def test_reordered_headers_and_gear_groups(self):
        (task,) = parse_assignments(TABLE)
        self.assertEqual("Dust devils", task.name)
        self.assertEqual(65, task.level)
        self.assertEqual(["Crystal chime", "Earmuffs (Terrorbirds) or Slayer helmet"], task.gear)
        self.assertEqual(["Konar quo Maten"], task.masters)
        self.assertEqual([Alternative("Choke devil", superior=True)], task.alternatives)

    def test_missing_column_stops_import(self):
        with self.assertRaisesRegex(ValueError, "Location"):
            parse_assignments(TABLE.replace("Location", "Places"))

    def test_metal_guide_cannot_replace_real_places_with_a_placeholder(self):
        guide = METALS.replace("Lithkren Vault", "Varies")
        with self.assertRaisesRegex(ValueError, "Rune dragon.*locations"):
            parse_metal_dragons(guide)

    def test_exclusions_become_notes_and_conditions_stay_off_the_url(self):
        links = """<ul><li><a title="Mourner">Mourner</a> (Lvl 108 variant only)</li>
        <li>Any other <a title="Zombie">zombie</a>-class except
        <a title="Zogre">Zogres</a> and <a title="Zombie monkey">Zombie monkeys</a></li></ul>"""
        html = TABLE.replace('<a title="Choke devil">Choke devil</a>', links)
        (task,) = parse_assignments(html)
        self.assertEqual(
            [Alternative("Mourner", "Mourner (Lvl 108 variant only)"), Alternative("Zombie")],
            task.alternatives,
        )
        self.assertEqual(
            ["Any other zombie-class except Zogres and Zombie monkeys"], task.notes["general"]
        )

    def test_icon_only_gear_keeps_the_condition(self):
        html = TABLE.replace(
            "Crystal chime",
            '<span class="plinkp-template"><a title="Fishing explosive"><img></a></span> (on land)',
        )
        (task,) = parse_assignments(html)
        self.assertEqual("Fishing explosive (on land)", task.gear[0])

    def test_partial_variant_markup_must_not_clear_links(self):
        with self.assertRaisesRegex(ValueError, "alternatives"):
            parse_assignments(
                TABLE.replace('<a title="Choke devil">Choke devil</a>', "Choke devil")
            )

    def test_floor_only_includes_one_region(self):
        html = TABLE.replace(
            "Smoke Dungeon",
            'Tower <span class="floornumber-gb">1<sup>st</sup> floor</span>'
            '<span class="floornumber-us">2nd floor</span>',
        )
        self.assertEqual("Tower 1st floor", parse_assignments(html)[0].locations[0].label)

    def test_referenced_conditions_are_retained_without_polluting_fields(self):
        ref = '<sup class="reference"><a href="#cite_note-1">[a]</a></sup>'
        html = TABLE.replace("<sup>[1]</sup>", ref).replace("Crystal chime", "Crystal chime" + ref)
        html += '<li id="cite_note-1"><span class="reference-text">Requires <b>an unlock</b>.</span></li>'
        (task,) = parse_assignments(html)
        self.assertEqual(
            {"general": ["Requires an unlock."], "items": ["Requires an unlock."]}, task.notes
        )
        self.assertEqual("Dust devils", task.name)
        self.assertEqual("Crystal chime", task.gear[0])

    def test_broken_guide_row_identifies_the_dragon(self):
        for broken in (
            METALS.replace('title="Rune dragon"', ""),
            METALS.replace("<li>Lithkren Vault</li>", ""),
        ):
            with (
                self.subTest(html=broken),
                self.assertRaisesRegex(ValueError, "Metal dragons.*Rune dragon"),
            ):
                parse_metal_dragons(broken)

    def test_missing_or_empty_footnotes_stop_the_import_and_identify_the_task(self):
        ref = '<sup><a href="#cite_note-2">[b]</a></sup>'
        html = TABLE.replace("Crystal chime", "Crystal chime" + ref)
        empty = '<li id="cite_note-2"><span class="reference-text"> </span></li>'
        for footnote in ("", empty):
            with (
                self.subTest(footnote=footnote),
                self.assertRaisesRegex(ValueError, "Dust devils.*#cite_note-2"),
            ):
                parse_assignments(html + footnote)

    def test_location_retains_qualifier_and_only_unambiguous_article(self):
        links = (
            '<a title="Tower">Tower</a> (<span class="floornumber-gb">1<sup>st</sup> floor'
            '<sup class="floornumber-help">[UK]</sup></span>)'
        )
        html = TABLE.replace("Smoke Dungeon", links).replace(
            "Catacombs of Kourend", '<a title="A">A</a> near <a title="B">B</a>'
        )
        first, second = parse_assignments(html)[0].locations
        self.assertEqual("Tower (1st floor)", first.label)
        self.assertEqual("Tower", first.page)
        self.assertIsNone(second.page)

    def test_master_restrictions_stay_with_their_tab(self):
        ref = '<sup><a href="#cite_note-1">[a]</a></sup>'
        html = TABLE.replace(">Konar</a>", ">Konar</a>" + ref)
        html += '<li id="cite_note-1"><span class="reference-text">Requires an unlock.</span></li>'
        (task,) = parse_assignments(html)
        self.assertEqual({"masters": ["Requires an unlock."]}, task.notes)
