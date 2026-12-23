"""Typography and layout in a 1080 x 1920 design space."""
import re
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from ..lesson import ROOT

INK = "#152746"
BLUE = "#2448BB"
WHITE = "#FFFFFF"
MINT = "#B6F1D1"
GOLD = "#FFDA70"
MUTED = "#556681"
ASSETS = ROOT / "assets"
DEV = re.compile(r"([\u0900-\u097F\u200c\u200d]+)")


@lru_cache(maxsize=128)
def font(size, hindi):
    file = "Hindi.ttf" if hindi else "Poppins.ttf"
    return ImageFont.truetype(str(ASSETS / "fonts" / file), size)


@lru_cache(maxsize=4096)
def runs(text, size):
    return [(part, font(size, i % 2), font(size, i % 2).getlength(part))
            for i, part in enumerate(DEV.split(text)) if part]


def width(text, size):
    return sum(w for _, _, w in runs(text, size))


def wrap(text, size, max_width):
    lines = []
    for segment in text.splitlines():
        line = ""
        for word in segment.split():
            test = (line + " " + word).strip()
            if line and width(test, size) > max_width:
                lines.append(line)
                line = word
            else:
                line = test
        if line:
            lines.append(line)
    return lines


class Canvas:
    def __init__(self, w):
        self.scale = w / 1080
        self.img = Image.new("RGB", (w, w * 16 // 9), "#F8F3E8")
        self.draw = ImageDraw.Draw(self.img)

    def px(self, n):
        return round(n * self.scale)

    def box(self, x, y, w, h, color, radius=0, outline=None, line=3):
        bounds = tuple(self.px(v) for v in (x, y, x+w, y+h))
        self.draw.rounded_rectangle(bounds, self.px(radius), color, outline, max(1, self.px(line)))

    def text(self, text, x, y, w, h, size, color=INK, align="center", minimum=28):
        """Reduce size until all words fit. Reject overflow instead of clipping."""
        text = text.replace("→", " to ").replace("⇒", " = ")
        pw, ph = self.px(w), self.px(h)
        for fs in range(self.px(size), max(1, self.px(minimum))-1, -1):
            lines = wrap(text, fs, pw)
            spacing = round(fs*1.38)
            if len(lines)*spacing <= ph and all(width(line, fs) <= pw for line in lines):
                break
        else:
            raise ValueError(f"Shorten this text or split the scene: {text[:44]}…")
        top = self.px(y)+(ph-spacing*len(lines))/2
        for i, line in enumerate(lines):
            start = self.px(x)
            if align == "center":
                start += (pw-width(line, fs))/2
            elif align == "right":
                start += pw-width(line, fs)
            for part, face, length in runs(line, fs):
                self.draw.text((round(start), round(top+i*spacing+spacing*.5)), part,
                               fill=color, font=face, anchor="lm")
                start += length
