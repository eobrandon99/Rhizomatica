import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import Rhizomatica


class KeywordPhraseLengthTests(unittest.TestCase):
    def test_single_word_facet_matches_inside_a_longer_phrase(self):
        rows = [
            {
                "id": f"board_{index}",
                "title": "Board",
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for index in range(2)
        ] + [
            {
                "id": f"meeting_{index}",
                "title": "Board of Directors Meetings",
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for index in range(2)
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        board_id = next(
            facet_id for facet_id, label in keyword_facets.items()
            if label == "Board"
        )
        self.assertIn("kw_board_of_director_meeting", keyword_facets)
        self.assertTrue(
            all(board_id in row["facets"] for row in rows)
        )

    def test_phrase_matches_inside_longer_phrases_when_independently_recurrent(self):
        titles = (
            "Department of Aerospace Engineering photographs",
            "U-M Department of Aerospace Engineering records",
            "U-M Department of Aerospace Engineering correspondence",
            "Aerospace Engineering 542 course notes",
            "U-M Aerospace Engineering flag",
        )
        rows = [
            {
                "id": f"row_{index}",
                "title": title,
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for index, title in enumerate(titles)
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        aerospace_engineering_id = next(
            facet_id for facet_id, label in keyword_facets.items()
            if label == "Aerospace Engineering"
        )
        self.assertIn(aerospace_engineering_id, rows[0]["facets"])

    def test_repeated_six_word_phrase_is_kept_as_one_keyword(self):
        phrase = "Symposium on Academic and Intellectual Freedom"
        rows = [
            {
                "id": f"row_{index}",
                "title": phrase,
                "general_note": "",
                "scope_content": "",
                "facets": [],
            }
            for index in range(4)
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        labels = set(keyword_facets.values())
        self.assertIn(phrase, labels)
        self.assertNotIn("Symposium on Academic", labels)


if __name__ == "__main__":
    unittest.main()
