import sys
import unittest
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import Rhizomatica


class KeywordProvenanceTests(unittest.TestCase):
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
