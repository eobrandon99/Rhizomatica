import re
import sys
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import Rhizomatica


def make_row(row_id, title):
    return {
        "id": row_id,
        "title": title,
        "general_note": "",
        "scope_content": "",
        "facets": [],
    }


class StateAbbreviationKeywordTests(unittest.TestCase):
    def test_state_code_matches_full_state_keyword_when_name_is_in_aid(self):
        rows = [
            make_row("full_name", "Michigan records"),
            make_row("code_1", "Property files, MI"),
            make_row("code_2", "Correspondence, MI"),
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        michigan_id = next(
            facet_id
            for facet_id, label in keyword_facets.items()
            if label == "Michigan"
        )
        self.assertTrue(
            all(michigan_id in row["facets"] for row in rows)
        )
        self.assertNotIn("MI", keyword_facets.values())

    def test_state_code_stays_separate_without_full_state_name(self):
        rows = [
            make_row("code_1", "Property files, MI"),
            make_row("code_2", "Correspondence, MI"),
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        self.assertIn("MI", keyword_facets.values())
        self.assertNotIn("Michigan", keyword_facets.values())

    def test_multiword_state_name_matches_its_code(self):
        rows = [
            make_row("full_name", "New York records"),
            make_row("code_1", "Binghamton, NY"),
            make_row("code_2", "Albany, NY"),
        ]

        keyword_facets, _, _ = Rhizomatica.extract_keyword_facets(
            rows, 1, 0.7
        )

        new_york_id = next(
            facet_id
            for facet_id, label in keyword_facets.items()
            if label == "New York"
        )
        self.assertTrue(
            all(new_york_id in row["facets"] for row in rows)
        )
        self.assertNotIn("NY", keyword_facets.values())

    def test_taubman_michigan_keyword_includes_mi_only_records(self):
        repository_root = Path(__file__).resolve().parents[1]
        root = Rhizomatica.strip_namespaces(
            ET.parse(
                repository_root / "input" / "alfredTaubman-ead.xml"
            ).getroot()
        )
        _, rows, facets = Rhizomatica.build_records(root, 0.7)
        michigan_id = next(
            facet["id"]
            for facet in facets
            if facet["kind"] == "keyword" and facet["label"] == "Michigan"
        )

        alias_rows = [
            row
            for row in rows
            if (
                re.search(r"\bMI\b", " ".join(
                    row.get(field) or ""
                    for field in ("title", "general_note", "scope_content")
                ))
                and not re.search(
                    r"\bMichigan\b",
                    " ".join(
                        row.get(field) or ""
                        for field in ("title", "general_note", "scope_content")
                    ),
                    re.IGNORECASE,
                )
            )
        ]

        self.assertTrue(alias_rows)
        self.assertTrue(
            all(michigan_id in row["facets"] for row in alias_rows)
        )

    def test_state_code_in_label_does_not_merge_as_general_acronym(self):
        rows = [
            {
                "id": "shared_file",
                "facets": ["kw_commencement_address", "kw_ca"],
            }
        ]
        facets = {
            "kw_commencement_address": "Commencement Address",
            "kw_ca": "CA",
        }

        Rhizomatica.merge_acronym_facets(rows, facets)

        self.assertEqual(
            rows[0]["facets"],
            ["kw_commencement_address", "kw_ca"],
        )


if __name__ == "__main__":
    unittest.main()
