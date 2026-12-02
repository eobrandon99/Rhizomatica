import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import Rhizomatica


class KeywordSpecialCharacterTests(unittest.TestCase):
    def test_symbols_remain_in_keyword_identity_and_label(self):
        title = (
            "Smith & Wesson; Smith + Wesson; Smith / Wesson; Smith Wesson"
        )
        rows = [
            {
                "id": f"row_{index}",
                "title": title,
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for index in range(2)
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )
        Rhizomatica.merge_duplicate_facets(rows, keyword_facets)

        labels_to_ids = {
            label: facet_id for facet_id, label in keyword_facets.items()
        }
        expected_labels = {
            "Smith & Wesson",
            "Smith + Wesson",
            "Smith / Wesson",
            "Smith Wesson",
        }
        self.assertTrue(expected_labels.issubset(labels_to_ids))
        self.assertEqual(
            len({labels_to_ids[label] for label in expected_labels}), 4
        )

    def test_dash_forms_remain_distinct(self):
        phrase_forms = (
            "Non-traditional Student",
            "Non–traditional Student",
            "Nontraditional Student",
        )
        rows = [
            {
                "id": f"row_{index}",
                "title": "; ".join(phrase_forms),
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for index in range(2)
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )
        Rhizomatica.merge_duplicate_facets(rows, keyword_facets)

        labels = set(keyword_facets.values())
        self.assertTrue(set(phrase_forms).issubset(labels))


if __name__ == "__main__":
    unittest.main()
