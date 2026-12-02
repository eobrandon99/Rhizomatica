import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import Rhizomatica


class KeywordPhraseLengthTests(unittest.TestCase):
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
