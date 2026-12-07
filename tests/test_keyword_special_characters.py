import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import Rhizomatica


class KeywordSpecialCharacterTests(unittest.TestCase):
    def test_keyword_candidate_cannot_start_with_a_standalone_slash(self):
        rows = [
            {
                "id": f"row_{index}",
                "title": "/ Subject",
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
        self.assertIn("Subject", labels)
        self.assertNotIn("/ Subject", labels)

    def test_keyword_candidate_cannot_start_or_end_with_ampersand(self):
        rows = [
            {
                "id": f"row_{index}",
                "title": "& W; Ford &",
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for index in range(2)
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        self.assertFalse(
            any(
                label.startswith("&") or label.endswith("&")
                for label in keyword_facets.values()
            )
        )

    def test_keyword_candidate_cannot_start_or_end_with_a_standalone_hyphen(self):
        rows = [
            {
                "id": f"row_{index}",
                "title": "- Subject; Subject -; – Subject; Subject –",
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
        self.assertIn("Subject", labels)
        dash_characters = "-‐‑‒–—−"
        self.assertFalse(
            any(
                label.startswith(tuple(dash_characters))
                or label.endswith(tuple(dash_characters))
                for label in labels
            )
        )

    def test_ampersand_initialism_keeps_leading_a(self):
        rows = [
            {
                "id": f"row_{index}",
                "title": "A&W",
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for index in range(2)
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        a_and_w_id = next(
            facet_id for facet_id, label in keyword_facets.items()
            if label == "A & W"
        )
        self.assertTrue(all(a_and_w_id in row["facets"] for row in rows))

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
