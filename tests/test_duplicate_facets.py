import sys
import unittest
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import Rhizomatica_v7


class DuplicateFacetTests(unittest.TestCase):
    def test_merges_contained_keyword_with_identical_memberships(self):
        rows = [
            {
                "id": "row_1",
                "facets": ["kw_art", "kw_artist", "kw_artistic", "kw_partial"],
            },
            {
                "id": "row_2",
                "facets": ["kw_art", "kw_artist", "kw_artistic", "kw_partial"],
            },
            {"id": "row_3", "facets": ["kw_partial"]},
        ]
        facets_by_id = {
            "kw_art": "Art",
            "kw_artist": "Artist",
            "kw_artistic": "Artistic",
            "kw_partial": "Partial",
        }
        hierarchy_links = defaultdict(
            set,
            {
                "kw_art": {"series_art"},
                "kw_artist": {"series_artist"},
                "kw_artistic": {"series_artistic"},
            },
        )
        direct_file_matches = defaultdict(
            set,
            {
                "kw_art": {"row_1"},
                "kw_artist": {"row_2"},
                "kw_artistic": {"row_3"},
            },
        )

        id_remap = Rhizomatica_v7.merge_duplicate_facets(rows, facets_by_id)
        Rhizomatica_v7.remap_keyword_metadata(hierarchy_links, id_remap)
        Rhizomatica_v7.remap_keyword_metadata(direct_file_matches, id_remap)

        self.assertEqual(
            id_remap,
            {"kw_art": "kw_artistic", "kw_artist": "kw_artistic"},
        )
        self.assertEqual(
            facets_by_id,
            {"kw_artistic": "Artistic", "kw_partial": "Partial"},
        )
        self.assertEqual(
            hierarchy_links["kw_artistic"],
            {"series_art", "series_artist", "series_artistic"},
        )
        self.assertEqual(
            direct_file_matches["kw_artistic"], {"row_1", "row_2", "row_3"}
        )
        self.assertEqual(rows[0]["facets"], ["kw_artistic", "kw_partial"])
        self.assertEqual(rows[1]["facets"], ["kw_artistic", "kw_partial"])
        self.assertEqual(rows[2]["facets"], ["kw_partial"])

    def test_keeps_unrelated_keywords_with_identical_memberships(self):
        rows = [
            {"id": "row_1", "facets": ["kw_hill", "kw_auditorium"]},
            {"id": "row_2", "facets": ["kw_hill", "kw_auditorium"]},
        ]
        facets_by_id = {
            "kw_hill": "Hill",
            "kw_auditorium": "Auditorium",
        }

        id_remap = Rhizomatica_v7.merge_duplicate_facets(rows, facets_by_id)

        self.assertEqual(id_remap, {})
        self.assertEqual(
            facets_by_id,
            {"kw_hill": "Hill", "kw_auditorium": "Auditorium"},
        )

    def test_keeps_contained_keywords_with_different_memberships(self):
        rows = [
            {"id": "row_1", "facets": ["kw_art", "kw_artist"]},
            {"id": "row_2", "facets": ["kw_art"]},
        ]
        facets_by_id = {
            "kw_art": "Art",
            "kw_artist": "Artist",
        }

        id_remap = Rhizomatica_v7.merge_duplicate_facets(rows, facets_by_id)

        self.assertEqual(id_remap, {})
        self.assertEqual(facets_by_id, {"kw_art": "Art", "kw_artist": "Artist"})

    def test_merges_numeric_range_into_matching_folder_keyword(self):
        rows = [
            {
                "id": "row_1",
                "facets": ["kw_range_1_2", "kw_folders_1_2", "kw_folders_1_3"],
            },
            {
                "id": "row_2",
                "facets": ["kw_range_1_2", "kw_folders_1_2", "kw_folders_1_3"],
            },
        ]
        facets_by_id = {
            "kw_range_1_2": "1-2",
            "kw_folders_1_2": "folders 1-2",
            "kw_folders_1_3": "folders 1-3",
        }

        id_remap = Rhizomatica_v7.merge_duplicate_facets(rows, facets_by_id)

        self.assertEqual(id_remap, {"kw_range_1_2": "kw_folders_1_2"})
        self.assertEqual(
            facets_by_id,
            {
                "kw_folders_1_2": "folders 1-2",
                "kw_folders_1_3": "folders 1-3",
            },
        )
        self.assertEqual(
            rows[0]["facets"], ["kw_folders_1_2", "kw_folders_1_3"]
        )


if __name__ == "__main__":
    unittest.main()
