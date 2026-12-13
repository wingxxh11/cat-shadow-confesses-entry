"""The Cat Is Innocent.

A prim, haloed orange cat sits with serenely closed eyes -- while its own
huge shadow on the wall confesses, holding the missing goldfish beside an
empty fishbowl.  Pure standard library: a tiny span rasterizer draws flat
shapes into an RGB buffer and a hand-rolled PNG encoder writes the result.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# Palette: warm room, orange cat, indigo shadow, one bright fish.
CREAM_WALL = (247, 232, 201)
WALL_SHADE = (238, 218, 178)
FLOOR = (176, 122, 69)
FLOOR_DARK = (148, 98, 52)
BASEBOARD = (255, 248, 230)
RUG = (196, 48, 49)
RUG_RING = (232, 120, 92)
CAT = (245, 141, 44)
CAT_DARK = (205, 102, 26)
CAT_CREAM = (255, 240, 214)
PINK = (244, 143, 160)
INK = (58, 40, 32)
HALO = (250, 197, 49)
SHADOW = (43, 42, 94)
FISH = (255, 122, 26)
FISH_DARK = (224, 84, 12)
GLASS = (140, 196, 224)
GLASS_PALE = (206, 235, 248)
WATER = (110, 180, 220)
WHITE = (255, 255, 255)


class Canvas:
    """An RGB framebuffer with span-based flat-shape primitives."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.buf = bytearray(background * (width * height))

    def span(self, x0, x1, y, color):
        if y < 0 or y >= self.height:
            return
        x0 = max(0, int(round(x0)))
        x1 = min(self.width - 1, int(round(x1)))
        if x1 < x0:
            return
        start = (y * self.width + x0) * 3
        self.buf[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0), int(y1) + 1):
            self.span(x0, x1, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1.0:
                continue
            dx = rx * math.sqrt(1.0 - t * t)
            self.span(cx - dx, cx + dx, y, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(points)):
                x_a, y_a = points[i]
                x_b, y_b = points[(i + 1) % len(points)]
                if (y_a <= y < y_b) or (y_b <= y < y_a):
                    nodes.append(x_a + (y - y_a) * (x_b - x_a) / (y_b - y_a))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(nodes[i], nodes[i + 1], y, color)

    def line(self, x0, y0, x1, y1, width, color):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist / max(2.0, width * 0.35)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2.0, color)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, width, color):
        sweep = abs(end_deg - start_deg)
        steps = max(2, int(sweep * max(rx, ry) / 180.0))
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a),
                        width / 2.0, color)

    def ellipse_outline(self, cx, cy, rx, ry, width, color):
        self.arc(cx, cy, rx, ry, 0, 360, width, color)


def draw_shadow(cv):
    """The huge indigo confession on the wall, right of the real cat."""
    # Tail sweeping up behind the body.
    cv.arc(888, 600, 82, 210, -95, 55, 46, SHADOW)
    # Body and chest.
    cv.ellipse(790, 580, 175, 215, SHADOW)
    cv.ellipse(700, 500, 130, 180, SHADOW)
    # Sitting haunch and front leg planted on the floor line.
    cv.ellipse(855, 730, 130, 75, SHADOW)
    cv.line(690, 620, 675, 790, 52, SHADOW)
    cv.ellipse(665, 795, 58, 24, SHADOW)
    # Head in profile, facing left toward the fish.
    cv.circle(715, 295, 138, SHADOW)
    cv.polygon([(600, 300), (545, 345), (605, 385), (660, 360)], SHADOW)  # snout
    cv.polygon([(625, 200), (600, 95), (700, 155)], SHADOW)   # near ear
    cv.polygon([(740, 165), (765, 65), (825, 160)], SHADOW)   # far ear
    # One sly white eye slit.
    cv.line(648, 272, 700, 262, 13, WHITE)
    cv.circle(674, 267, 8, WHITE)
    # The bright goldfish, held up beside the shadow's mouth.
    cv.polygon([(600, 400), (668, 348), (662, 448)], FISH_DARK)  # tail fin
    cv.ellipse(545, 398, 78, 44, FISH)
    cv.polygon([(495, 365), (545, 330), (570, 372)], FISH_DARK)  # dorsal fin
    cv.circle(497, 388, 10, WHITE)
    cv.circle(497, 388, 5, INK)
    cv.arc(530, 398, 26, 34, -70, 70, 7, FISH_DARK)              # gill curve
    cv.line(480, 420, 503, 428, 6, FISH_DARK)                     # fish mouth
    # Raised foreleg reaching out of the silhouette, paw gripping the
    # fish by its tail -- drawn last so the grip reads against the fin.
    cv.line(668, 552, 632, 452, 50, SHADOW)
    cv.circle(630, 446, 33, SHADOW)
    cv.circle(598, 472, 30, SHADOW)  # paw bulge clear of the chest edge
    cv.line(612, 432, 618, 458, 6, WALL_SHADE)                    # toe slits
    cv.line(636, 428, 640, 454, 6, WALL_SHADE)


def draw_bowl(cv):
    """The empty glass fishbowl and its puddle, floor right."""
    cv.ellipse(815, 945, 185, 34, WATER)          # puddle
    cv.ellipse(660, 962, 42, 12, WATER)           # stray splashes
    cv.circle(985, 930, 14, WATER)
    cv.circle(640, 925, 10, WATER)
    # Glass body: pale fill low, bold outline, open rim on top.
    cv.ellipse(815, 835, 148, 118, GLASS_PALE)
    cv.ellipse(815, 888, 128, 58, (226, 244, 252))
    cv.ellipse_outline(815, 835, 148, 118, 13, GLASS)
    cv.ellipse(815, 722, 104, 30, GLASS_PALE)
    cv.ellipse_outline(815, 722, 104, 30, 12, GLASS)
    cv.ellipse(815, 722, 78, 19, (168, 213, 236))  # hollow, empty opening
    # A sad little waterline low in the bowl and a glass highlight.
    cv.arc(815, 850, 118, 82, 25, 155, 9, WATER)
    cv.arc(770, 815, 105, 88, 150, 235, 11, WHITE)


def draw_cat(cv):
    """The prim orange saint, front-left, paws together on the rug."""
    # Tail curling around the right side, tip striped.
    cv.arc(330, 800, 205, 105, -35, 95, 52, CAT)
    cv.arc(330, 800, 205, 105, 55, 95, 54, CAT_DARK)
    cv.arc(330, 800, 205, 105, 78, 95, 54, CAT)
    # Body, cream belly.
    cv.ellipse(310, 695, 168, 205, CAT)
    cv.ellipse(310, 745, 96, 138, CAT_CREAM)
    # Side stripes on the body.
    for i, y in enumerate((620, 675, 730)):
        cv.line(168, y, 228, y + 22, 17, CAT_DARK)
        cv.line(452, y, 392, y + 22, 17, CAT_DARK)
    # Front legs straight down, paws together like a choirboy.
    cv.line(272, 760, 272, 885, 46, CAT)
    cv.line(348, 760, 348, 885, 46, CAT)
    cv.ellipse(272, 898, 42, 26, CAT_CREAM)
    cv.ellipse(348, 898, 42, 26, CAT_CREAM)
    cv.line(272, 882, 272, 906, 6, CAT_DARK)
    cv.line(348, 882, 348, 906, 6, CAT_DARK)
    # Ears with pink inners.
    cv.polygon([(195, 420), (180, 290), (300, 360)], CAT)
    cv.polygon([(425, 420), (440, 290), (320, 360)], CAT)
    cv.polygon([(212, 398), (205, 325), (272, 368)], PINK)
    cv.polygon([(408, 398), (415, 325), (348, 368)], PINK)
    # Head and cream muzzle.
    cv.circle(310, 465, 148, CAT)
    cv.ellipse(310, 528, 88, 62, CAT_CREAM)
    # Forehead stripes.
    for x in (262, 310, 358):
        cv.line(x, 338, x, 392, 15, CAT_DARK)
    # Serenely closed eyes: two calm downward arcs.
    cv.arc(245, 458, 34, 26, 15, 165, 11, INK)
    cv.arc(375, 458, 34, 26, 15, 165, 11, INK)
    # Pink nose and a tiny, blameless mouth.
    cv.polygon([(288, 505), (332, 505), (310, 530)], PINK)
    cv.arc(292, 532, 19, 15, 0, 150, 7, INK)
    cv.arc(328, 532, 19, 15, 30, 180, 7, INK)
    # Whiskers, perfectly tidy.
    for dy, tilt in ((-18, -14), (2, 0), (22, 14)):
        cv.line(225, 515 + dy, 118, 515 + dy + tilt, 6, INK)
        cv.line(395, 515 + dy, 502, 515 + dy + tilt, 6, INK)
    # The halo: gold ring floating above, slightly tilted by the ellipse.
    cv.ellipse_outline(310, 262, 112, 30, 17, HALO)


def draw_scene(cv):
    cv.rect(0, 0, W - 1, 767, CREAM_WALL)
    cv.rect(0, 735, W - 1, 767, BASEBOARD)
    cv.rect(0, 768, W - 1, H - 1, FLOOR)
    for y in (828, 888, 948):
        cv.rect(0, y, W - 1, y + 5, FLOOR_DARK)
    for x, y in ((180, 768), (520, 828), (860, 768), (330, 888),
                 (700, 948), (90, 948)):
        cv.rect(x, y, x + 5, y + 55, FLOOR_DARK)
    # A soft patch of wall shading behind the shadow.
    cv.ellipse(760, 400, 300, 360, WALL_SHADE)
    draw_shadow(cv)
    # Red rug under the saint.
    cv.ellipse(320, 905, 305, 92, RUG)
    cv.ellipse_outline(320, 905, 262, 70, 10, RUG_RING)
    draw_bowl(cv)
    draw_cat(cv)


def encode_png(cv):
    raw = bytearray()
    row_bytes = cv.width * 3
    for y in range(cv.height):
        raw.append(0)  # filter: none
        raw += cv.buf[y * row_bytes:(y + 1) * row_bytes]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", cv.width, cv.height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, CREAM_WALL)
    draw_scene(cv)
    png = encode_png(cv)
    assert len(png) <= 1024 * 1024, "PNG exceeds 1 MiB"
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
    print("%s %dx%d %d bytes" % (path, W, H, len(png)))


if __name__ == "__main__":
    main()
