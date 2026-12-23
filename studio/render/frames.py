"""Compose static scene cards once, then animate the markers and speakers."""
from functools import lru_cache

from .layout import ASSETS, BLUE, GOLD, INK, MINT, MUTED, WHITE, Canvas
from ..lesson import ROLES, parse_table
from PIL import Image, ImageDraw

LABELS = {"question": "QUESTION", "idea": "KEY IDEA", "math": "WORKING",
          "table": "BREAKDOWN", "answer": "ANSWER", "quiz": "YOUR TURN"}


@lru_cache(maxsize=48)
def sprite(name, blink, mouth, size):
    with Image.open(ASSETS / "avatars" / f"{name}-{int(blink)}-{mouth}.png") as src:
        return src.convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)


def rows(c, scene):
    """Return a sequence of reveal rectangles in design coordinates."""
    if scene.kind == "table":
        table = parse_table(scene.board)
        widths = [466, 354] if len(table[0]) == 2 else [376, 222, 222]
        step = min(127, 548 // len(table))
        start = 687 - step * len(table) / 2
        reveals = []
        for i, row in enumerate(table):
            y = start+i*step
            c.box(112, y, 856, step-5, INK if not i else ("#EFF3FF" if i%2 else "#E5F7EE"), 12)
            x = 130
            for j, value in enumerate(row):
                c.text(value, x+7, y, widths[j]-14, step-5, 46 if i else 36,
                       INK if i else WHITE, "left" if not j else "right", 25)
                x += widths[j]
            reveals.append((108, y-1, 864, step))
        return reveals
    pieces = scene.board.split(" / ")
    if len(pieces) > 5:
        raise ValueError("Use up to five steps per board.")
    if len(pieces) == 1:
        accent = {"answer": "#007250", "math": BLUE}.get(scene.kind, INK)
        c.text(pieces[0], 125, 418, 830, 516, 80, accent, minimum=31)
        return []
    h = min(156, 560 // len(pieces))
    start = 684 - h*len(pieces)/2
    for i, line in enumerate(pieces):
        y = start+i*h
        c.box(115, y, 850, h-12, MINT if i == len(pieces)-1 else "#F0F4FF", 22)
        c.text(line, 144, y, 792, h-12, 56, INK, minimum=28)
    return [(108, start+j*h-1, 864, h) for j in range(len(pieces))]


class SceneArt:
    def __init__(self, scene, cfg, idx, count, w):
        self.canvas = c = Canvas(w)
        self.idx, self.count = idx, count
        self.active, self.cast = scene.role, cfg["cast"]
        for y in range(40, 1920, 46):
            c.box(0, y, 1080, 1, "#EEE9DF")
        c.box(0, 0, 1080, 136, INK)
        c.box(65, 47, 42, 42, GOLD, 12)
        c.box(79, 61, 14, 14, INK, 4)
        c.text(cfg["brand"].upper(), 134, 20, 710, 96, 37, WHITE, "left", 23)
        c.text(f"{idx+1:02d} / {count:02d}", 850, 29, 169, 78, 32, MINT)
        c.text(cfg["title"], 65, 144, 952, 149, 81, INK, "left", 36)
        c.box(72, 314, 948, 685, INK, 49)
        c.box(62, 300, 948, 685, WHITE, 49, INK, 5)
        c.box(111, 342, 278, 62, GOLD if scene.kind in ("question","quiz") else MINT, 30)
        c.text(LABELS[scene.kind], 115, 343, 270, 60, 30, INK)
        for i, h in enumerate((21, 36, 53)):
            c.box(881+24*i, 396-h, 14, h, BLUE, 7)
        self.reveals = rows(c, scene)
        student = scene.role == "student"
        col = "#FFE7A2" if student else "#DDE7FF"
        c.box(62, 1045, 948, 297, col, 42, INK, 4)
        c.text(scene.caption, 112, 1064, 845, 254, 54, INK, minimum=30)
        x = 303 if student else 747
        c.draw.polygon([(c.px(a),c.px(b)) for a,b in ((x-36,1342),(x,1382),(x+36,1342))], INK)
        c.draw.polygon([(c.px(a),c.px(b)) for a,b in ((x-34,1336),(x,1376),(x+34,1336))], col)
        for role, x in zip(ROLES, (303,747)):
            active = role == scene.role
            c.box(x-169, 1398, 338, 338, (GOLD if student else "#B8CCFF") if active else "#E9E2D3",
                  169, INK if active else "#DCD3C2", 5)
            c.box(x-122, 1701, 244, 64, INK if active else WHITE, 30)
            c.text(role.upper(), x-122, 1701, 244, 64, 28, WHITE if active else MUTED)
        c.box(64, 1822, 952, 13, "#D8D4CC", 6)

    def frame(self, fraction, seconds, level):
        c = self.canvas
        img = c.img.copy()
        draw = ImageDraw.Draw(img)
        for j, (x, y, w, h) in enumerate(self.reveals):
            if fraction < .65*j/max(1,len(self.reveals)-1):
                draw.rectangle(tuple(c.px(n) for n in (x,y,x+w,y+h)), WHITE)
        for j, (role, x) in enumerate(zip(ROLES,(303,747))):
            active = role == self.active
            blink = (seconds+.73+j*1.3) % 3.7 < .12
            size = 320 if active else 302
            face = sprite(self.cast[role]["avatar"], blink, level if active else 0, c.px(size))
            img.paste(face, (c.px(x-size/2), c.px(1551-size/2-(level*2 if active else 0))), face)
        right = 64+952*(self.idx+fraction)/self.count
        draw.rounded_rectangle(tuple(c.px(v) for v in (64,1822,max(65,right),1835)), c.px(6), BLUE)
        return img
