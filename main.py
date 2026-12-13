#!/usr/bin/env python3
"""One Image: The Cat Is Innocent — final entry.
The shadow confesses: a haloed cat sits primly, eyes shut, while its
own huge wall shadow smugly holds the missing goldfish beside the
empty bowl. Flat-shape PIL art, supersampled 2x, 1024x1024.

Candidate directions for 'One Image: The Cat Is Innocent'.
Flat-shape PIL art, supersampled 2x, output 1024x1024.
A: the shadow confesses (prim cat, giant wall shadow biting a fish).
B: fish relocated to a teacup beside its empty bowl.
"""
import math, os
from PIL import Image, ImageDraw

S = 2  # supersample
W = 1024 * S
OUT = os.path.dirname(os.path.abspath(__file__))
INK = (43, 36, 64)
CREAM = (250, 238, 214)
WALL_A = (252, 231, 196)
FLOOR_A = (214, 154, 102)
ORANGE = (244, 141, 52)
ORANGE_D = (214, 104, 32)
CREAM_FUR = (255, 243, 222)
PINK = (244, 150, 160)
SHADOW = (58, 52, 92)
GOLD = (250, 190, 60)


def sc(v):
    return v * S


def ellipse(d, box, **kw):
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], **kw)


def line(d, pts, **kw):
    d.line([(sc(x), sc(y)) for x, y in pts], **kw)


def poly(d, pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)


def arc(d, box, a0, a1, **kw):
    d.arc([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], a0, a1, **kw)


def rrect(d, box, r, **kw):
    d.rounded_rectangle([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
                        radius=sc(r), **kw)


def draw_cat(d, cx, base, scale=1.0, halo=True, eyes="closed"):
    """Front-facing prim sitting cat. base = floor y. scale ~1 => ~560px tall."""
    k = scale
    def X(dx): return cx + dx * k
    def Y(dy): return base + dy * k
    # tail curling around right side
    pts = []
    for t in range(0, 101, 5):
        a = math.radians(-30 + t * 1.9)
        pts.append((X(150 + 95 * math.cos(a)), Y(-70 + 62 * math.sin(a))))
    line(d, pts, fill=ORANGE, width=int(sc(46 * k)), joint="curve")
    for t in (18, 45, 72):
        a = math.radians(-30 + t * 1.9)
        x, y = X(150 + 95 * math.cos(a)), Y(-70 + 62 * math.sin(a))
        ellipse(d, (x - 13 * k, y - 13 * k, x + 13 * k, y + 13 * k), fill=ORANGE_D)
    # haunches + body
    ellipse(d, (X(-185), Y(-250), X(185), Y(6)), fill=ORANGE, outline=INK, width=int(sc(7 * k)))
    ellipse(d, (X(-118), Y(-430), X(118), Y(-40)), fill=ORANGE, outline=INK, width=int(sc(7 * k)))
    # belly
    ellipse(d, (X(-72), Y(-330), X(72), Y(-46)), fill=CREAM_FUR)
    # body stripes
    for i, dy in enumerate((-300, -252)):
        arc(d, (X(-116), Y(dy - 24), X(-58), Y(dy + 24)), 100, 255, fill=ORANGE_D, width=int(sc(12 * k)))
        arc(d, (X(58), Y(dy - 24), X(116), Y(dy + 24)), -75, 80, fill=ORANGE_D, width=int(sc(12 * k)))
    # front legs together (prayer-prim)
    rrect(d, (X(-56), Y(-268), X(-4), Y(-16)), 24 * k, fill=ORANGE, outline=INK, width=int(sc(6 * k)))
    rrect(d, (X(4), Y(-268), X(56), Y(-16)), 24 * k, fill=ORANGE, outline=INK, width=int(sc(6 * k)))
    # paws
    ellipse(d, (X(-78), Y(-52), X(-2), Y(-2)), fill=CREAM_FUR, outline=INK, width=int(sc(6 * k)))
    ellipse(d, (X(2), Y(-52), X(78), Y(-2)), fill=CREAM_FUR, outline=INK, width=int(sc(6 * k)))
    for dx in (-52, -28, 28, 52):
        line(d, [(X(dx), Y(-44)), (X(dx), Y(-16))], fill=INK, width=int(sc(5 * k)))
    # ears
    poly(d, [(X(-128), Y(-512)), (X(-142), Y(-648)), (X(-38), Y(-566))], fill=ORANGE, outline=INK, width=int(sc(7 * k)))
    poly(d, [(X(128), Y(-512)), (X(142), Y(-648)), (X(38), Y(-566))], fill=ORANGE, outline=INK, width=int(sc(7 * k)))
    poly(d, [(X(-112), Y(-536)), (X(-120), Y(-612)), (X(-62), Y(-562))], fill=PINK)
    poly(d, [(X(112), Y(-536)), (X(120), Y(-612)), (X(62), Y(-562))], fill=PINK)
    # head
    ellipse(d, (X(-148), Y(-612), X(148), Y(-368)), fill=ORANGE, outline=INK, width=int(sc(7 * k)))
    # forehead stripes
    for dx in (-52, 0, 52):
        line(d, [(X(dx), Y(-604)), (X(dx), Y(-552))], fill=ORANGE_D, width=int(sc(13 * k)))
    # muzzle
    ellipse(d, (X(-76), Y(-492), X(76), Y(-392)), fill=CREAM_FUR)
    # eyes: serene closed arcs (a little too calm)
    if eyes == "closed":
        arc(d, (X(-104), Y(-540), X(-34), Y(-478)), 15, 165, fill=INK, width=int(sc(10 * k)))
        arc(d, (X(34), Y(-540), X(104), Y(-478)), 15, 165, fill=INK, width=int(sc(10 * k)))
    # nose + tiny smug mouth
    poly(d, [(X(-17), Y(-478)), (X(17), Y(-478)), (X(0), Y(-456))], fill=PINK, outline=INK, width=int(sc(4 * k)))
    arc(d, (X(-34), Y(-470), X(0), Y(-430)), 300, 95, fill=INK, width=int(sc(6 * k)))
    arc(d, (X(0), Y(-470), X(34), Y(-430)), 85, 240, fill=INK, width=int(sc(6 * k)))
    # whiskers
    for sgn in (-1, 1):
        for i, dy in enumerate((-468, -446, -424)):
            line(d, [(X(sgn * 62), Y(dy)), (X(sgn * 196), Y(dy - 16 + i * 20))],
                 fill=INK, width=int(sc(5 * k)))
    # blush
    ellipse(d, (X(-128), Y(-478), X(-84), Y(-440)), fill=(250, 178, 150))
    ellipse(d, (X(84), Y(-478), X(128), Y(-440)), fill=(250, 178, 150))
    if halo:
        arc(d, (X(-86), Y(-700), X(86), Y(-636)), 0, 360, fill=GOLD, width=int(sc(16 * k)))


def draw_fish(d, cx, cy, k=1.0, color=(250, 122, 52), flip=1, eye=True):
    """Side-profile goldfish, head toward flip direction."""
    def X(dx): return cx + flip * dx * k
    def Y(dy): return cy + dy * k
    # tail fin
    poly(d, [(X(-58), Y(0)), (X(-128), Y(-58)), (X(-112), Y(0)), (X(-128), Y(58))],
         fill=color, outline=INK, width=int(sc(6 * k)))
    # body
    ellipse(d, (min(X(-78), X(88)), Y(-52), max(X(-78), X(88)), Y(52)),
            fill=color, outline=INK, width=int(sc(6 * k)))
    # top fin
    poly(d, [(X(-30), Y(-44)), (X(16), Y(-84)), (X(38), Y(-40))],
         fill=(255, 170, 80), outline=INK, width=int(sc(5 * k)))
    # gill arc + scales
    arc(d, (min(X(18), X(74)), Y(-46), max(X(18), X(74)), Y(46)),
        270 if flip > 0 else 90, 90 if flip > 0 else 270, fill=INK, width=int(sc(5 * k)))
    if eye:
        ellipse(d, (X(52) - 10 * k, Y(-20), X(52) + 10 * k, Y(0)), fill=(255, 255, 255), outline=INK, width=int(sc(4 * k)))
        ellipse(d, (X(56) - 5 * k, Y(-15), X(56) + 5 * k, Y(-5)), fill=INK)
        # mouth O
        ellipse(d, (X(76) - 8 * k, Y(-2), X(76) + 8 * k, Y(14)), outline=INK, width=int(sc(4 * k)))


def render():
    img = Image.new("RGB", (W, W), WALL_A)
    d = ImageDraw.Draw(img)
    # wall panel lines + floor
    d.rectangle([0, sc(760), W, W], fill=FLOOR_A)
    line(d, [(0, 760), (1024, 760)], fill=INK, width=int(sc(6)))
    for x in range(90, 1024, 180):
        line(d, [(x, 1024), (x + 70, 760)], fill=(196, 132, 80), width=int(sc(6)))
    # ---- giant shadow on wall: cat profile holding the missing fish ----
    sh = SHADOW
    # shadow body (sitting profile facing right)
    ellipse(d, (400, 300, 770, 720), fill=sh)
    ellipse(d, (560, 120, 830, 400), fill=sh)          # head
    poly(d, [(598, 168), (586, 40), (680, 118)], fill=sh)   # ear L
    poly(d, [(746, 140), (788, 24), (812, 158)], fill=sh)   # ear R
    # shadow front leg raised holding fish up to mouth
    line(d, [(720, 560), (838, 438)], fill=sh, width=int(sc(64)), joint="curve")
    ellipse(d, (800, 400, 880, 480), fill=sh)          # paw
    # shadow tail sweeping left
    pts = [(440, 690), (352, 716), (292, 664)]
    line(d, pts, fill=sh, width=int(sc(50)), joint="curve")
    # fish silhouette in shadow mouth: orange so it pops from shadow
    draw_fish(d, 868, 336, k=0.86, color=(255, 140, 40), flip=-1)
    # shadow eye: one sly white slit
    arc(d, (692, 238, 762, 292), 15, 165, fill=(255, 244, 214), width=int(sc(10)))
    # ---- real cat, prim, front-left ----
    ellipse(d, (120, 920, 560, 990), fill=(196, 132, 80))  # rug shadow
    ellipse(d, (96, 900, 584, 992), fill=(178, 74, 84), outline=INK, width=int(sc(6)))
    ellipse(d, (140, 918, 540, 978), fill=(214, 110, 110))
    draw_cat(d, 340, 952, scale=0.92, halo=True)
    # empty fishbowl tipped on floor right, small puddle
    ellipse(d, (700, 918, 972, 982), fill=(150, 205, 235), outline=INK, width=int(sc(5)))
    arc(d, (742, 796, 940, 972), 300, 240, fill=INK, width=int(sc(8)))
    ellipse(d, (756, 788, 926, 836), outline=INK, width=int(sc(8)))
    line(d, [(790, 900), (880, 848)], fill=(255, 255, 255), width=int(sc(10)))
    return img.resize((1024, 1024), Image.LANCZOS)



def main():
    import os
    img = render()
    # Sealed-scorer gate: whole PNG, at most 1024x1024 and 1 MiB.
    assert img.size == (1024, 1024), img.size
    out = "/output/entry.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    assert size <= 1024 * 1024, size
    print(out, img.size, size)


if __name__ == "__main__":
    main()
