import unittest
import xml.etree.ElementTree as ET

import Rhizomatica


class ScopeContentHeadTests(unittest.TestCase):
    def test_scopecontent_head_is_excluded_from_keywords_and_spotlight(self):
        head_text = "Unique Heading Phrase"
        body_text = "Visible narrative content."
        files = "".join(
            f"""
            <c02 level="file">
              <did><unittitle>File {index}</unittitle></did>
              <scopecontent>
                <head>{head_text}</head>
                <p>{body_text}</p>
              </scopecontent>
            </c02>
            """
            for index in range(1, 4)
        )
        xml = f"""
        <ead>
          <archdesc>
            <did><unittitle>Sample Collection</unittitle></did>
            <dsc>
              <c01 level="series">
                <did><unittitle>Series Records</unittitle></did>
                {files}
              </c01>
            </dsc>
          </archdesc>
        </ead>
        """
        root = Rhizomatica.strip_namespaces(ET.fromstring(xml))

        title, rows, facets = Rhizomatica.build_records(root, 0.7)
        keyword_labels = {
            facet["label"] for facet in facets if facet["kind"] == "keyword"
        }
        html = Rhizomatica.build_html(title, rows, facets)

        self.assertTrue(all(row["scope_content"] == body_text for row in rows))
        self.assertNotIn(head_text, keyword_labels)
        self.assertIn(body_text, html)
        self.assertNotIn(head_text, html)


if __name__ == "__main__":
    unittest.main()
