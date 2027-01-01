import re
import struct
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def having_class(self, name):
        return [(t, a) for t, a in self.tags if name in (a.get("class") or "").split()]


class SiteStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.css = (ROOT / "styles.css").read_text(encoding="utf-8")
        cls.parser = SiteParser()
        cls.parser.feed(cls.html)
        cls.ids = [a["id"] for _, a in cls.parser.tags if "id" in a]

    def test_sections_are_in_reading_order(self):
        sections = [a["id"] for t, a in self.parser.tags if t == "section"]
        self.assertEqual(
            sections,
            ["home", "cases", "services", "about", "insights", "faq", "contact"],
        )

    def test_ids_are_unique_and_anchors_resolve(self):
        self.assertEqual(len(self.ids), len(set(self.ids)))
        for _, attrs in self.parser.tags:
            href = attrs.get("href") or ""
            if href.startswith("#"):
                self.assertIn(href[1:], self.ids)

    def test_content_counts(self):
        self.assertEqual(len(self.parser.having_class("evidence")), 1)
        self.assertEqual(len(self.parser.having_class("case")), 4)
        self.assertEqual(len(self.parser.having_class("service-group")), 3)
        self.assertEqual(len(self.parser.having_class("faq-item")), 3)

    def test_every_fact_has_supporting_material(self):
        facts = {a["data-fact"] for _, a in self.parser.tags if "data-fact" in a}
        proven = set()
        for _, attrs in self.parser.tags:
            proven.update((attrs.get("data-proves") or "").split())
        self.assertEqual(facts, proven)

    def test_local_files_exist(self):
        refs = {a.get("src") or a.get("href") for t, a in self.parser.tags if t in ("img", "link", "script")}
        refs |= set(re.findall(r'url\("([^"]+)"\)', self.css))
        for ref in filter(None, refs):
            if not ref.startswith("http"):
                self.assertTrue((ROOT / ref).is_file(), ref)

    def test_share_cover_matches_declared_size(self):
        data = (ROOT / "assets/og-cover.png").read_bytes()
        self.assertEqual(struct.unpack(">II", data[16:24]), (1200, 630))

    def test_license_number_is_not_published(self):
        self.assertNotIn("15101202611271621", self.html)
        self.assertNotIn("执业证号", self.html)

    def test_phone_numbers_are_consistent(self):
        tels = {a["href"] for _, a in self.parser.tags if (a.get("href") or "").startswith("tel:")}
        self.assertEqual(tels, {"tel:13540104877"})

    def test_icp_link_and_disclaimers_are_present(self):
        self.assertIn('href="https://beian.miit.gov.cn/"', self.html)
        self.assertIn("湘ICP备2025123022号-2", self.html)
        self.assertEqual(len(self.parser.having_class("footer-disclaimer")), 1)
        self.assertEqual(len(self.parser.having_class("case-note")), 1)

    def test_portraits_are_used(self):
        self.assertIn("assets/huang-huili-portrait.webp", self.html)
        self.assertIn("assets/huang-huili-profile.webp", self.html)


if __name__ == "__main__":
    unittest.main()
