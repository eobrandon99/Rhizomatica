import sys
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import Rhizomatica


class KeywordAcronymMergingTests(unittest.TestCase):
    def test_acronym_does_not_merge_with_unrelated_phrase_by_initials(self):
        rows = [
            {"id": "phrase_file", "facets": ["kw_commencement_address"]},
            {"id": "acronym_file", "facets": ["kw_ca"]},
        ]
        facets = {
            "kw_commencement_address": "Commencement Address",
            "kw_ca": "CA",
        }

        Rhizomatica.merge_acronym_facets(rows, facets)

        self.assertIn("kw_commencement_address", facets)
        self.assertIn("kw_ca", facets)
        self.assertEqual(rows[0]["facets"], ["kw_commencement_address"])
        self.assertEqual(rows[1]["facets"], ["kw_ca"])

    def test_acronym_merges_when_it_occurs_with_expansion(self):
        rows = [
            {
                "id": "shared_file",
                "facets": ["kw_national_science_foundation", "kw_nsf"],
            }
        ]
        facets = {
            "kw_national_science_foundation": "National Science Foundation",
            "kw_nsf": "NSF",
        }

        Rhizomatica.merge_acronym_facets(rows, facets)

        self.assertEqual(
            rows[0]["facets"], ["kw_national_science_foundation"]
        )
        self.assertNotIn("kw_nsf", facets)

    def test_taubman_commencement_address_excludes_unrelated_california_files(self):
        repository_root = Path(__file__).resolve().parents[1]
        root = Rhizomatica.strip_namespaces(
            ET.parse(
                repository_root / "input" / "alfredTaubman-ead.xml"
            ).getroot()
        )

        _, rows, facets = Rhizomatica.build_records(root, 0.7)

        facet = next(
            facet
            for facet in facets
            if facet["kind"] == "keyword"
            and facet["label"] == "Commencement Address"
        )
        by_id = {row["id"]: row for row in rows}
        self.assertEqual(facet["count"], 2)
        self.assertEqual(facet["matched_hierarchy_ids"], [])
        self.assertEqual(
            {
                by_id[row_id]["title"]
                for row_id in facet["direct_file_row_ids"]
            },
            {
                "Northern Michigan University Commencement Address",
                'University of Michigan Medical School commencement address, "Continuing the Michigan Tradition,"',
            },
        )


if __name__ == "__main__":
    unittest.main()
