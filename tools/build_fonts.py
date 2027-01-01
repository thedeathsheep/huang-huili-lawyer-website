"""按页面标题实际用字裁剪字体。修改标题、姓名、电话等宋体文字后重新运行。

用法：
    pip install fonttools brotli
    python tools/build_fonts.py <SourceHanSerifSC-Light.otf> <SourceHanSerifSC-Regular.otf> <PinyonScript-Regular.ttf>

字体来源（均为 SIL OFL 1.1，裁剪后已改名）：
    https://github.com/adobe-fonts/source-han-serif
    https://github.com/google/fonts/tree/main/ofl/pinyonscript
"""
import sys
from html.parser import HTMLParser
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "fonts"
VOID = {"meta", "link", "img", "br"}


class Collector(HTMLParser):
    """收集使用宋体和花体的文字。"""

    def __init__(self):
        super().__init__()
        self.stack = []
        self.serif = set("0123456789 ")
        self.script = set(" ")

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        names = (dict(attrs).get("class") or "").split()
        kind = self.stack[-1][1] if self.stack else None
        if tag in {"h1", "h2", "h3", "nav"} or "serif" in names or "hero-role" in names or "menu-toggle" in names:
            kind = "serif"
        if "script" in names or "hero-script" in names:
            kind = "script"
        self.stack.append((tag, kind))

    def handle_endtag(self, tag):
        while self.stack and self.stack.pop()[0] != tag:
            pass

    def handle_data(self, data):
        kind = self.stack[-1][1] if self.stack else None
        if kind:
            getattr(self, kind).update(c for c in data if c.isprintable())


def build(source, chars, family, target):
    font = TTFont(source)
    missing = sorted(c for c in chars if ord(c) not in font.getBestCmap())
    if missing:
        sys.exit(f"{family} 缺字：{''.join(missing)}")
    options = subset.Options()
    options.flavor = "woff2"
    options.hinting = False
    options.name_IDs = [0, 1, 2, 4, 6, 13, 14]
    tool = subset.Subsetter(options)
    tool.populate(text="".join(chars))
    tool.subset(font)
    compact = family.replace(" ", "")
    for record in list(font["name"].names):
        if record.nameID in (1, 4):
            font["name"].setName(family, record.nameID, record.platformID, record.platEncID, record.langID)
        elif record.nameID == 6:
            font["name"].setName(compact, 6, record.platformID, record.platEncID, record.langID)
    if "CFF " in font:
        cff = font["CFF "].cff
        cff.fontNames = [compact]
        cff.topDictIndex[0].FullName = family
        cff.topDictIndex[0].FamilyName = family
    subset.save_font(font, str(OUT / target), options)
    print(f"{target}: {len(chars)} 字, {(OUT / target).stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    page = Collector()
    page.feed((ROOT / "index.html").read_text(encoding="utf-8"))
    page.serif.update("关闭")
    OUT.mkdir(parents=True, exist_ok=True)
    build(sys.argv[1], page.serif, "Huili Song Light", "huili-song-light.woff2")
    build(sys.argv[2], page.serif, "Huili Song", "huili-song.woff2")
    build(sys.argv[3], page.script, "Huili Script", "huili-script.woff2")
