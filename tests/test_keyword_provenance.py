import sys
import unittest
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import Rhizomatica


class KeywordProvenanceTests(unittest.TestCase):
    def test_middle_initial_period_stays_with_name(self):
        self.assertEqual(
            list(Rhizomatica.tokenize_title_segments("Christopher J. Tennyson")),
            [["Christopher", "J", "Tennyson"]],
        )
        self.assertEqual(
            list(Rhizomatica.tokenize_title_segments("I. went home")),
            [["I"], ["went", "home"]],
        )

    def test_keyword_captures_name_with_middle_initial(self):
        rows = [
            {
                "id": f"row_{index}",
                "title": "Christopher J. Tennyson",
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for index in range(2)
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        labels = set(keyword_facets.values())
        self.assertIn("Christopher J Tennyson", labels)
        self.assertNotIn("Christopher J", labels)

    def test_chris_nickname_matches_unique_christopher_name(self):
        rows = [
            {
                "id": f"full_name_{index}",
                "title": "Christopher J. Tennyson",
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for index in range(2)
        ] + [
            {
                "id": "nickname",
                "title": "Taubman Unplugged [with Chris Tennyson]",
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        name_facet_id = next(
            facet_id
            for facet_id, label in keyword_facets.items()
            if label == "Christopher J Tennyson"
        )
        self.assertIn(name_facet_id, rows[2]["facets"])
        self.assertNotIn("Chris Tennyson", keyword_facets.values())

    def test_chris_nickname_is_not_linked_when_full_name_is_ambiguous(self):
        rows = [
            {
                "id": f"{initial}_{index}",
                "title": f"Christopher {initial}. Tennyson",
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for initial in ("J", "R")
            for index in range(2)
        ] + [
            {
                "id": "nickname",
                "title": "Chris Tennyson",
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        name_facet_ids = {
            facet_id
            for facet_id, label in keyword_facets.items()
            if label in {"Christopher J Tennyson", "Christopher R Tennyson"}
        }
        self.assertEqual(len(name_facet_ids), 2)
        self.assertFalse(name_facet_ids.intersection(rows[-1]["facets"]))

    def test_embedded_keyword_inherits_hierarchy_and_direct_match_metadata(self):
        rows = [
            {"id": "row_hierarchy", "facets": ["series_commercial", "kw_commercial_development"]},
            {"id": "row_direct", "facets": ["kw_commercial_development"]},
        ]
        facets_by_id = {
            "kw_development": "Development",
            "kw_commercial_development": "Commercial Development",
        }
        hierarchy_links = defaultdict(
            set,
            {"kw_commercial_development": {"series_commercial"}},
        )
        file_matches = defaultdict(
            set,
            {"kw_commercial_development": {"row_direct"}},
        )

        Rhizomatica.propagate_embedded_facet_memberships(
            rows,
            facets_by_id,
            hierarchy_links,
            file_matches,
        )

        self.assertIn("kw_development", rows[0]["facets"])
        self.assertIn("kw_development", rows[1]["facets"])
        self.assertEqual(hierarchy_links["kw_development"], {"series_commercial"})
        self.assertEqual(file_matches["kw_development"], {"row_direct"})


if __name__ == "__main__":
    unittest.main()
