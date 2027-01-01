"""按页面实际用字裁剪标题字体。修改 index.html 的文字后重新运行。

用法：
    pip install fonttools brotli
    python tools/subset_font.py <ZhuqueFangsong-Regular.ttf 的路径>

字体来源：https://github.com/TrionesType/zhuque （SIL OFL 1.1）
"""
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "assets" / "fonts" / "huili-fangsong.woff2"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    text = (ROOT / "index.html").read_text(encoding="utf-8")
    text += (ROOT / "script.js").read_text(encoding="utf-8")
    chars = {c for c in text if c.isprintable()}

    font = TTFont(sys.argv[1])
    missing = sorted(c for c in chars if ord(c) > 0x2E80 and ord(c) not in font.getBestCmap())
    if missing:
        print("字体缺字，将使用后备字体：", "".join(missing))

    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["*"]
    subsetter = subset.Subsetter(options)
    subsetter.populate(text="".join(chars))
    subsetter.subset(font)

    TARGET.parent.mkdir(parents=True, exist_ok=True)
    subset.save_font(font, str(TARGET), options)
    print(f"{TARGET.relative_to(ROOT)}: {len(chars)} 字, {TARGET.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
