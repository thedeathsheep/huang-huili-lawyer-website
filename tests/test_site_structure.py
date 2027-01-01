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
        self.assertEqual(sections, ["home", "maxim", "services", "cases", "about", "insights", "contact"])

    def test_classic_legal_maxim_is_present(self):
        self.assertEqual(len(self.parser.having_class("maxim")), 1)
        self.assertIn('lang="la"', self.html)
        self.assertIn("Ubi jus, ibi remedium.", self.html)
        self.assertIn("有权利，即有救济。", self.html)
        self.assertNotIn("徒法不足以自行", self.html)
        self.assertNotIn("法者，天下之公器也", self.html)

    def test_ids_are_unique_and_anchors_resolve(self):
        self.assertEqual(len(self.ids), len(set(self.ids)))
        for _, attrs in self.parser.tags:
            href = attrs.get("href") or ""
            if href.startswith("#"):
                self.assertIn(href[1:], self.ids)

    def test_content_counts(self):
        self.assertEqual(len(self.parser.having_class("case")), 5)
        self.assertEqual(len(self.parser.having_class("faq-item")), 6)
        self.assertEqual(self.html.count("<article>"), 9)

    def test_local_files_exist(self):
        refs = {a.get("src") or a.get("href") for t, a in self.parser.tags if t in ("img", "link", "script")}
        for _, attrs in self.parser.tags:
            for part in (attrs.get("srcset") or "").split(","):
                if part.strip():
                    refs.add(part.strip().split()[0])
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
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertNotIn("15101202611271621", llms)
        self.assertNotIn("执业证号", llms)

    def test_seo_and_geo_facts_are_present(self):
        self.assertIn("<title>黄绘莉律师｜成都｜四川观今律师事务所</title>", self.html)
        self.assertIn('href="https://xn--etto7a200ej6d294b.com/llms.txt"', self.html)
        self.assertIn('"@type": ["Person", "Attorney"]', self.html)
        self.assertIn('"@type": "FAQPage"', self.html)
        self.assertIn("能否保证胜诉或收回款项？", self.html)
        self.assertIn("黄绘莉律师在哪里执业？", self.html)
        self.assertIn("如何联系黄绘莉律师？", self.html)
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("黄绘莉律师", llms)
        self.assertIn("四川观今律师事务所", llms)
        self.assertIn("135 4010 4877", llms)
        self.assertIn("成都市高新区天府二街166号1栋1804、1805号", llms)
        self.assertIn("黄绘莉律师在哪里执业？", llms)
        self.assertIn("如何联系黄绘莉律师？", llms)
        self.assertTrue((ROOT / "llms.txt").is_file())

    def test_canonical_host_redirect_and_indexnow_key(self):
        config = (ROOT / "edgeone.json").read_text(encoding="utf-8")
        self.assertIn('"$wwwhost"', config)
        self.assertIn('"$host"', config)
        self.assertIn("301", config)
        key = "3594217c0c0d37c13b8f2695b5511d86"
        key_file = ROOT / f"{key}.txt"
        self.assertTrue(key_file.is_file())
        self.assertEqual(key_file.read_text(encoding="utf-8").strip(), key)

    def test_phone_numbers_are_consistent(self):
        tels = {a["href"] for _, a in self.parser.tags if (a.get("href") or "").startswith("tel:")}
        self.assertEqual(tels, {"tel:13540104877"})

    def test_icp_link_and_disclaimers_are_present(self):
        self.assertIn('href="https://beian.miit.gov.cn/"', self.html)
        self.assertIn("湘ICP备2025123022号-2", self.html)
        self.assertEqual(len(self.parser.having_class("footer-disclaimer")), 1)
        self.assertEqual(len(self.parser.having_class("case-note")), 1)

    def test_real_portraits_are_used(self):
        self.assertIn("assets/portrait-oval.webp", self.html)
        self.assertIn("assets/huang-huili-profile.webp", self.html)
        self.assertNotIn("engraved", self.html)

    def test_mobile_viewport_and_call_bar(self):
        self.assertIn("viewport-fit=cover", self.html)
        self.assertEqual(len(self.parser.having_class("mobile-call")), 1)


if __name__ == "__main__":
    unittest.main()
