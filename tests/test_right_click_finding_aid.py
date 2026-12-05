import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import Rhizomatica


class RightClickFindingAidTests(unittest.TestCase):
    def setUp(self):
        root = ET.fromstring(
            """
            <ead>
              <eadheader><eadid>sample-aid</eadid></eadheader>
              <archdesc>
                <did><unittitle>Sample Collection</unittitle></did>
                <dsc>
                  <c01 id="series-one">
                    <did><unittitle>Series One</unittitle></did>
                    <c02 id="file-one">
                      <did><unittitle>File One</unittitle></did>
                    </c02>
                  </c01>
                </dsc>
              </archdesc>
            </ead>
            """
        )
        self.root = Rhizomatica.strip_namespaces(root)
        self.title, self.rows, self.facets = Rhizomatica.build_records(self.root, 0.7)

    def test_hierarchy_and_file_ids_get_finding_aid_links(self):
        Rhizomatica.assign_finding_aid_links(
            self.rows, self.facets, "https://example.org", "sample-aid"
        )

        hierarchy_facet = next(
            facet for facet in self.facets if facet["kind"] == "hierarchy"
        )
        self.assertEqual(hierarchy_facet["object_ids"], ["series-one"])
        self.assertEqual(
            hierarchy_facet["finding_aid_links"],
            [{
                "object_id": "series-one",
                "url": "https://example.org/catalog/sample-aid_series-one",
            }],
        )
        self.assertEqual(
            self.rows[0]["finding_aid_url"],
            "https://example.org/catalog/sample-aid_file-one",
        )

    def test_generated_visualization_has_node_context_menu(self):
        Rhizomatica.assign_finding_aid_links(
            self.rows, self.facets, "https://example.org", "sample-aid"
        )
        html = Rhizomatica.build_html(self.title, self.rows, self.facets)

        self.assertIn('id="networkContextMenu"', html)
        self.assertIn("network.on('oncontext', showNetworkContextMenu)", html)
        self.assertIn("View in Finding Aid", html)
        self.assertIn("https://example.org/catalog/sample-aid_series-one", html)

    def test_keyword_facets_can_hide_and_reveal_related_files(self):
        keyword_id = "kw_sample_keyword"
        self.rows[0]["facets"].append(keyword_id)
        self.facets.append(
            {
                "id": keyword_id,
                "label": "Sample keyword",
                "count": 1,
                "kind": "keyword",
                "parent_id": None,
                "object_ids": [],
                "matched_hierarchy_ids": [],
                "direct_file_row_ids": [self.rows[0]["id"]],
            }
        )
        html = Rhizomatica.build_html(self.title, self.rows, self.facets)

        self.assertIn("Hide related files", html)
        self.assertIn("Reveal related files", html)
        self.assertIn("hiddenKeywordFacetIds", html)
        self.assertIn('id="hiddenFileCount"', html)
        self.assertIn('id="revealHiddenFiles"', html)
        self.assertIn("hidden-related-files", html)
        self.assertIn("${hiddenCount} hidden", html)
        self.assertIn("Reveal hidden files", html)


if __name__ == "__main__":
    unittest.main()
