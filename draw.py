#!/usr/bin/env python3
"""Loaf Achieved — a flour-dusted kitchen robot hoisting its first sourdough.

The whole picture is drawn in code with PIL at 2x supersampling, then
downscaled to the 1024x1024 entry. Run: python3 draw.py [out.png]
"""
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = 1024 * S
random.seed(14)


def C(hexstr):
    h = hexstr.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# warm storybook palette
INK = C("4a2c20")          # outline brown
WALL_TOP = C("f7dcb4")
WALL_BOT = C("eebd8d")
TEAL = C("3f9d96")         # robot enamel
TEAL_D = C("2c7a74")
TEAL_L = C("7fc9c0")
CREAM = C("fff3dd")
FACE = C("274b4a")         # face screen
GLOW = C("ffd66e")         # eye glow
APRON = C("f6e7c8")
APRON_STRIPE = C("e08a5a")
WOOD = C("b07a45")
WOOD_D = C("8a5a30")
CRUST = C("d9903f")
CRUST_D = C("b06a26")
CRUST_L = C("f2b96b")
FLOUR = (255, 252, 245)
BLUSH = C("f49a8a")


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bot):
    w, h = size
    img = Image.new("RGB", (1, h))
    for y in range(h):
        img.putpixel((0, y), lerp(top, bot, y / max(h - 1, 1)))
    return img.resize((w, h))


def paste_masked(base, overlay, mask):
    base.paste(overlay, (0, 0), mask)


def thick_line(d, pts, fill, width):
    """Polyline with round joints/caps."""
    pts = [(sc(x), sc(y)) for x, y in pts]
    d.line(pts, fill=fill, width=sc(width), joint="curve")
    r = sc(width) / 2
    for x, y in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def blob(d, cx, cy, r, fill, wobble=0.16, n=12, seed=1):
    """Soft flour splotch: wobbled ring smoothed with Catmull-Rom."""
    rnd = random.Random(seed)
    ring = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + rnd.uniform(-wobble, wobble))
        ring.append((cx + rr * math.cos(a), cy + rr * 0.82 * math.sin(a)))
    pts = []
    for i in range(n):
        p0, p1 = ring[i - 1], ring[i]
        p2, p3 = ring[(i + 1) % n], ring[(i + 2) % n]
        for j in range(8):
            t = j / 8
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            pts.append((sc(x), sc(y)))
    d.polygon(pts, fill=fill)


def soft_ellipse(base, cx, cy, rx, ry, color, alpha, blur=18):
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(sc(blur)))
    base.alpha_composite(layer)


def flour_puffs(base, puffs, alpha=200):
    """puffs: list of (cx, cy, r). Soft white cloud clusters."""
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(7)
    for cx, cy, r in puffs:
        for _ in range(7):
            ox, oy = rnd.uniform(-r, r) * 0.7, rnd.uniform(-r, r) * 0.45
            rr = r * rnd.uniform(0.45, 0.8)
            d.ellipse(box(cx + ox - rr, cy + oy - rr * 0.8,
                          cx + ox + rr, cy + oy + rr * 0.8),
                      fill=FLOUR + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(sc(6)))
    base.alpha_composite(layer)


def draw_background(img):
    d = ImageDraw.Draw(img, "RGBA")
    img.paste(vgrad((W, W), WALL_TOP, WALL_BOT), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # big soft sun glow behind the hero
    soft_ellipse(img, 512, 470, 430, 430, C("fff0cd"), 150, blur=60)
    d = ImageDraw.Draw(img, "RGBA")

    # arched window, upper left, morning light
    d.rounded_rectangle(box(56, 84, 300, 470), radius=sc(120),
                        fill=C("ffe9bd"), outline=WOOD_D, width=sc(10))
    d.rounded_rectangle(box(78, 106, 278, 448), radius=sc(100),
                        fill=C("fff6da"))
    # hills + sun in the window, clipped to the pane
    pane = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pane, "RGBA")
    pd.ellipse(box(196, 140, 262, 206), fill=C("ffcf6e"))
    pd.pieslice(box(-40, 330, 240, 560), 180, 360, fill=C("b7d69a"))
    pd.pieslice(box(120, 360, 400, 580), 180, 360, fill=C("93c47d"))
    pane_mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(pane_mask).rounded_rectangle(
        box(78, 106, 278, 448), radius=sc(100), fill=255)
    pane.putalpha(ImageChops_min(pane.split()[3], pane_mask))
    img.alpha_composite(pane)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(box(56, 84, 300, 470), radius=sc(120),
                        outline=WOOD_D, width=sc(10))
    thick_line(d, [(178, 92), (178, 462)], WOOD_D, 9)
    thick_line(d, [(62, 292), (294, 292)], WOOD_D, 9)
    # light shaft
    shaft = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shaft)
    sd.polygon([(sc(90), sc(470)), (sc(300), sc(470)),
                (sc(640), sc(880)), (sc(300), sc(880))],
               fill=(255, 240, 200, 52))
    img.alpha_composite(shaft.filter(ImageFilter.GaussianBlur(sc(24))))
    d = ImageDraw.Draw(img, "RGBA")

    # shelf, upper right: jars + plant, kept quiet
    d.rounded_rectangle(box(716, 238, 972, 262), radius=sc(10), fill=WOOD)
    d.rounded_rectangle(box(716, 238, 972, 250), radius=sc(6), fill=C("c68d55"))
    for x, hgt, col in [(748, 74, C("e8b04b")), (812, 96, C("d97b54")),
                        (880, 66, C("9dbb7a"))]:
        d.rounded_rectangle(box(x, 238 - hgt, x + 48, 240), radius=sc(12),
                            fill=col, outline=INK, width=sc(4))
        d.rounded_rectangle(box(x + 4, 238 - hgt - 14, x + 44, 238 - hgt + 4),
                            radius=sc(7), fill=WOOD_D)
    # little potted herb
    d.polygon([(sc(936), sc(238)), (sc(946), sc(196)),
               (sc(982), sc(196)), (sc(990), sc(238))], fill=C("c96f4a"),
              outline=INK, width=sc(4))
    for dx, dy in [(-16, -34), (0, -48), (16, -34), (-8, -22), (10, -24)]:
        d.ellipse(box(963 + dx - 13, 196 + dy - 13, 963 + dx + 13, 196 + dy + 13),
                  fill=C("7fae5f"))

    # hanging pans, right wall (silhouette-quiet)
    for cx, cy, r in [(884, 420, 52), (796, 486, 40)]:
        thick_line(d, [(cx, cy - r - 46), (cx, cy - r + 6)], INK, 7)
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=C("a8643c"),
                  outline=INK, width=sc(5))
        d.ellipse(box(cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14),
                  fill=C("c07f4e"))

    # bunting across the top — party for the first loaf
    cols = [C("e08a5a"), C("7fc9c0"), C("f2c14e"), C("e88ca0")]
    pts = []
    for i in range(41):
        x = 330 + i * (640 / 40)
        y = 34 + 30 * math.sin(math.pi * i / 40)
        pts.append((x, y))
    thick_line(d, pts, INK, 4)
    for i in range(9):
        x = 356 + i * 72
        y = 34 + 30 * math.sin(math.pi * (x - 330) / 640)
        d.polygon([(sc(x), sc(y)), (sc(x + 44), sc(y + 4)),
                   (sc(x + 22), sc(y + 40))], fill=cols[i % 4],
                  outline=INK, width=sc(3))

    # counter: warm wood band the tiny robot stands on
    d.rectangle(box(0, 884, 1024, 1024), fill=WOOD)
    d.rectangle(box(0, 884, 1024, 902), fill=C("c68d55"))
    for y in (936, 982):
        thick_line(d, [(0, y), (1024, y)], WOOD_D, 4)
    for x in range(60, 1024, 170):
        thick_line(d, [(x, 902), (x - 26, 1024)], C("9c6a38"), 3)
    thick_line(d, [(0, 884), (1024, 884)], INK, 6)


def draw_counter_props(img):
    d = ImageDraw.Draw(img, "RGBA")
    # spilled flour + paw-ish prints on the counter
    soft_ellipse(img, 512, 902, 330, 34, FLOUR, 170, blur=10)
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(3)
    for _ in range(26):
        x, y = rnd.uniform(190, 840), rnd.uniform(888, 918)
        r = rnd.uniform(4, 13)
        d.ellipse(box(x - r, y - r * 0.4, x + r, y + r * 0.4),
                  fill=FLOUR + (190,))
    # flour sack, lower left, tipped over — the lost fight
    soft_ellipse(img, 168, 896, 120, 20, C("7a4a26"), 90, blur=8)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(box(84, 742, 252, 900), radius=sc(42),
                        fill=C("e9d3a8"), outline=INK, width=sc(6))
    d.rounded_rectangle(box(84, 742, 252, 800), radius=sc(42),
                        fill=C("dcc08d"))
    d.rectangle(box(84, 786, 252, 800), fill=C("dcc08d"))
    blob(d, 168, 756, 62, FLOUR, wobble=0.3, seed=5)
    blob(d, 128, 742, 34, FLOUR, wobble=0.35, seed=6)
    blob(d, 212, 748, 30, FLOUR, wobble=0.35, seed=8)
    # wheat stamp on the sack
    thick_line(d, [(168, 884), (168, 822)], C("b98a4a"), 6)
    for i in range(4):
        y = 874 - i * 14
        thick_line(d, [(168, y), (146, y - 16)], C("b98a4a"), 6)
        thick_line(d, [(168, y), (190, y - 16)], C("b98a4a"), 6)
    # rolling pin, lower right
    soft_ellipse(img, 846, 900, 130, 18, C("7a4a26"), 90, blur=8)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(box(736, 834, 956, 888), radius=sc(22),
                        fill=C("d9a05f"), outline=INK, width=sc(6))
    d.rounded_rectangle(box(694, 846, 742, 876), radius=sc(12),
                        fill=WOOD_D, outline=INK, width=sc(5))
    d.rounded_rectangle(box(950, 846, 998, 876), radius=sc(12),
                        fill=WOOD_D, outline=INK, width=sc(5))
    blob(d, 830, 846, 26, FLOUR + (200,), wobble=0.4, seed=9)
    blob(d, 896, 852, 18, FLOUR + (200,), wobble=0.4, seed=10)


def draw_robot(img):
    d = ImageDraw.Draw(img, "RGBA")
    cx = 512
    # ground shadow
    soft_ellipse(img, cx, 902, 240, 30, C("7a4a26"), 110, blur=10)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- legs + big proud boots (one foot forward) ----
    for x0, x1, y in [(408, 478, 838), (548, 618, 838)]:
        d.rounded_rectangle(box(x0, 780, x1, y + 30), radius=sc(24),
                            fill=TEAL_D, outline=INK, width=sc(6))
    # left boot planted, right boot stepped forward (bigger, lower)
    d.rounded_rectangle(box(382, 856, 500, 906), radius=sc(24),
                        fill=C("c96f4a"), outline=INK, width=sc(6))
    d.rounded_rectangle(box(382, 856, 500, 878), radius=sc(20),
                        fill=C("dd8a5f"))
    d.rounded_rectangle(box(536, 862, 668, 916), radius=sc(26),
                        fill=C("c96f4a"), outline=INK, width=sc(6))
    d.rounded_rectangle(box(536, 862, 668, 886), radius=sc(22),
                        fill=C("dd8a5f"))
    blob(d, 430, 868, 26, FLOUR + (210,), wobble=0.4, seed=11)
    blob(d, 612, 876, 30, FLOUR + (210,), wobble=0.4, seed=12)

    # ---- body: round teal belly, chest out ----
    body = Image.new("L", (W, W), 0)
    bd = ImageDraw.Draw(body)
    bd.ellipse(box(cx - 196, 586, cx + 196, 884), fill=255)
    grad = vgrad((W, W), TEAL_L, TEAL_D)
    paste_masked(img, grad, body)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(cx - 196, 586, cx + 196, 884), outline=INK, width=sc(7))
    # belly highlight
    soft_ellipse(img, cx - 86, 676, 78, 110, (255, 255, 255), 70, blur=26)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- apron: cream, striped hem, pocket, flour-dusted ----
    apron = Image.new("L", (W, W), 0)
    ad = ImageDraw.Draw(apron)
    ad.polygon([(sc(cx - 128), sc(648)), (sc(cx + 128), sc(648)),
                (sc(cx + 162), sc(866)), (sc(cx - 162), sc(866))], fill=255)
    body_clip = Image.new("L", (W, W), 0)
    ImageDraw.Draw(body_clip).ellipse(box(cx - 196, 586, cx + 196, 884), fill=255)
    from PIL import ImageChops
    apron = ImageChops.multiply(apron, body_clip)
    paste_masked(img, Image.new("RGB", (W, W), APRON), apron)
    d = ImageDraw.Draw(img, "RGBA")
    # apron outline (sides + hem) + neck strap
    thick_line(d, [(cx - 128, 648), (cx - 162, 856)], INK, 6)
    thick_line(d, [(cx + 128, 648), (cx + 162, 856)], INK, 6)
    thick_line(d, [(cx - 162, 856), (cx + 162, 856)], INK, 6)
    thick_line(d, [(cx - 96, 652), (cx - 60, 606)], APRON_STRIPE, 16)
    thick_line(d, [(cx + 96, 652), (cx + 60, 606)], APRON_STRIPE, 16)
    # striped hem
    for i in range(9):
        x = cx - 144 + i * 36
        d.rectangle(box(x, 816, x + 18, 854), fill=APRON_STRIPE + (200,))
    thick_line(d, [(cx - 156, 816), (cx + 156, 816)], APRON_STRIPE, 5)
    # pocket with a tiny wheat sprig + heart
    d.rounded_rectangle(box(cx - 62, 736, cx + 62, 812), radius=sc(16),
                        fill=C("fbf0d4"), outline=INK, width=sc(5))
    thick_line(d, [(cx, 800), (cx, 752)], C("b98a4a"), 5)
    for i in range(3):
        y = 792 - i * 13
        thick_line(d, [(cx, y), (cx - 18, y - 13)], C("b98a4a"), 5)
        thick_line(d, [(cx, y), (cx + 18, y - 13)], C("b98a4a"), 5)
    # flour handprints + dust on the apron
    for hx, hy, seed in [(cx - 96, 706, 21), (cx + 104, 764, 22)]:
        blob(d, hx, hy, 26, FLOUR + (215,), wobble=0.45, seed=seed)
        for a in (-0.9, -0.45, 0, 0.45, 0.9):
            fx, fy = hx + 34 * math.sin(a), hy - 30 * math.cos(a)
            d.ellipse(box(fx - 8, fy - 11, fx + 8, fy + 11),
                      fill=FLOUR + (215,))
    blob(d, cx + 40, 688, 30, FLOUR + (160,), wobble=0.22, seed=23)
    blob(d, cx - 30, 838, 34, FLOUR + (150,), wobble=0.22, seed=24)

    # ---- arms raised high, holding the board (drawn before board) ----
    for side in (-1, 1):
        sx, sy = cx + side * 168, 668          # shoulder
        ex, ey = cx + side * 268, 520          # elbow out
        hx, hy = cx + side * 238, 372          # hand under board
        # upper + forearm as fat enamel tubes with outline
        thick_line(d, [(sx, sy), (ex, ey), (hx, hy)], INK, 62)
        thick_line(d, [(sx, sy), (ex, ey), (hx, hy)], TEAL, 48)
        thick_line(d, [(sx - side * 8, sy - 10), (ex - side * 10, ey - 8),
                       (hx - side * 8, hy - 6)], TEAL_L, 16)
        # elbow + shoulder joints
        for jx, jy, r in [(sx, sy, 40), (ex, ey, 30)]:
            d.ellipse(box(jx - r, jy - r, jx + r, jy + r), fill=C("e8b04b"),
                      outline=INK, width=sc(6))
            d.ellipse(box(jx - 9, jy - 9, jx + 9, jy + 9), fill=WOOD_D)
        # flour dust on the arm
        blob(d, ex, ey - 6, 24, FLOUR + (200,), wobble=0.45, seed=30 + side)
        # hand: round mitt gripping the board edge
        d.ellipse(box(hx - 40, hy - 34, hx + 40, hy + 40), fill=TEAL_L,
                  outline=INK, width=sc(6))
        for fx in (-24, 0, 24):
            d.ellipse(box(hx + fx - 13, hy - 52, hx + fx + 13, hy - 16),
                      fill=TEAL_L, outline=INK, width=sc(5))
        blob(d, hx, hy + 8, 22, FLOUR + (210,), wobble=0.45, seed=40 + side)

    # ---- neck + head (chin up, tilted a touch with pride) ----
    d.rounded_rectangle(box(cx - 44, 580, cx + 44, 640), radius=sc(18),
                        fill=TEAL_D, outline=INK, width=sc(6))
    head = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    hd = ImageDraw.Draw(head, "RGBA")
    # ear knobs
    for side in (-1, 1):
        ex = cx + side * 196
        hd.rounded_rectangle(box(ex - 30, 452, ex + 30, 540), radius=sc(24),
                             fill=C("e8b04b"), outline=INK, width=sc(6))
        hd.ellipse(box(ex - 13, 482, ex + 13, 508), fill=WOOD_D)
    # skull: big rounded enamel dome
    skull = Image.new("L", (W, W), 0)
    ImageDraw.Draw(skull).rounded_rectangle(
        box(cx - 204, 330, cx + 204, 618), radius=sc(150), fill=255)
    head.paste(vgrad((W, W), C("9fd8cf"), TEAL), (0, 0), skull)
    hd = ImageDraw.Draw(head, "RGBA")
    hd.rounded_rectangle(box(cx - 204, 330, cx + 204, 618), radius=sc(150),
                         outline=INK, width=sc(7))
    # dome highlight
    soft_ellipse(head, cx - 104, 402, 92, 52, (255, 255, 255), 90, blur=22)
    hd = ImageDraw.Draw(head, "RGBA")
    # antenna with a glowing heart-star
    thick_line(hd, [(cx - 120, 352), (cx - 148, 308)], INK, 13)
    thick_line(hd, [(cx - 120, 352), (cx - 148, 308)], C("e8b04b"), 7)
    hx, hy = cx - 152, 296
    hd.ellipse(box(hx - 24, hy - 24, hx + 24, hy + 24), fill=GLOW,
               outline=INK, width=sc(6))
    hd.ellipse(box(hx - 10, hy - 15, hx + 5, hy - 2), fill=C("fff0cd"))
    # face screen
    hd.rounded_rectangle(box(cx - 158, 398, cx + 158, 584), radius=sc(96),
                         fill=FACE, outline=INK, width=sc(6))
    soft_ellipse(head, cx - 70, 440, 110, 40, (255, 255, 255), 36, blur=20)
    hd = ImageDraw.Draw(head, "RGBA")
    # left eye: squinting with pride (happy arc, glowing)
    arc = []
    for i in range(21):
        t = i / 20
        x = cx - 118 + t * 76
        y = 492 - 34 * math.sin(math.pi * t)
        arc.append((x, y))
    thick_line(hd, arc, GLOW, 17)
    # right eye: huge, sparkling, hopeful — looking up at the loaf
    ex, ey = cx + 78, 478
    hd.ellipse(box(ex - 37, ey - 46, ex + 37, ey + 46), fill=GLOW)
    hd.ellipse(box(ex - 37, ey - 46, ex + 37, ey + 46), outline=INK, width=sc(5))
    hd.ellipse(box(ex - 20, ey - 34, ex + 20, ey + 22), fill=C("5a3a1a"))
    hd.ellipse(box(ex - 13, ey - 30, ex + 9, ey - 8), fill=(255, 255, 255))
    hd.ellipse(box(ex + 6, ey + 4, ex + 18, ey + 16), fill=(255, 255, 255))
    # raised proud brow over the squint, hopeful brow over the sparkle
    thick_line(hd, [(cx - 122, 440), (cx - 80, 424), (cx - 40, 438)], GLOW, 11)
    thick_line(hd, [(cx + 44, 418), (cx + 82, 404), (cx + 120, 420)], GLOW, 11)
    # tiny open smile, chin up
    hd.pieslice(box(cx - 34, 502, cx + 34, 566), 8, 172, fill=C("ffb3a0"),
                outline=INK, width=sc(5))
    hd.pieslice(box(cx - 20, 528, cx + 20, 562), 8, 172, fill=C("e87a6a"))
    # blush
    soft_ellipse(head, cx - 122, 528, 34, 20, BLUSH, 190, blur=8)
    soft_ellipse(head, cx + 128, 528, 34, 20, BLUSH, 190, blur=8)
    hd = ImageDraw.Draw(head, "RGBA")
    # flour dusting: cap on the dome, smear on the cheek + screen corner
    blob(hd, cx - 60, 352, 74, FLOUR + (235,), wobble=0.35, seed=51)
    blob(hd, cx + 66, 344, 52, FLOUR + (225,), wobble=0.4, seed=52)
    blob(hd, cx - 150, 420, 34, FLOUR + (200,), wobble=0.45, seed=53)
    blob(hd, cx + 138, 556, 30, FLOUR + (190,), wobble=0.45, seed=54)
    blob(hd, cx - 118, 566, 24, FLOUR + (180,), wobble=0.45, seed=55)
    # tilt the whole head 3 degrees — chin up, basking
    head = head.rotate(3, resample=Image.BICUBIC, center=(sc(cx), sc(500)))
    img.alpha_composite(head)


def draw_board_and_loaf(img):
    """Board + lopsided loaf on their own layer, tilted as one punchline."""
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    cx = 512
    board_y = 330
    # soft shadow of board on the robot
    soft_ellipse(img, cx, 420, 300, 60, C("7a4a26"), 70, blur=26)
    d = ImageDraw.Draw(layer, "RGBA")
    # board: long wooden plank with handle hole, grain lines
    d.rounded_rectangle(box(cx - 348, board_y, cx + 348, board_y + 44),
                        radius=sc(22), fill=WOOD, outline=INK, width=sc(7))
    d.rounded_rectangle(box(cx - 348, board_y, cx + 348, board_y + 18),
                        radius=sc(16), fill=C("c68d55"))
    for gy in (board_y + 24, board_y + 34):
        thick_line(d, [(cx - 320, gy), (cx + 320, gy)], WOOD_D, 3)
    d.ellipse(box(cx - 330, board_y + 12, cx - 306, board_y + 32),
              fill=C("8a5a30"), outline=INK, width=sc(4))
    # flour scattered on the board
    rnd = random.Random(4)
    for _ in range(16):
        x = rnd.uniform(cx - 330, cx + 330)
        r = rnd.uniform(6, 18)
        d.ellipse(box(x - r, board_y + 2, x + r, board_y + 12),
                  fill=FLOUR + (200,))

    # ---- the loaf: tall proud left, sagging droop sliding right ----
    loaf = Image.new("L", (W, W), 0)
    ld = ImageDraw.Draw(loaf)
    # main dome, deliberately lopsided (peak left of centre)
    ld.pieslice(box(cx - 268, board_y - 238, cx + 190, board_y + 60),
                180, 360, fill=255)
    ld.rectangle(box(cx - 268, board_y - 130, cx + 190, board_y + 6), fill=255)
    # sagging right shoulder that slumps past the board's heart
    ld.ellipse(box(cx + 60, board_y - 150, cx + 300, board_y + 10), fill=255)
    # the droop: a blob hanging over the edge, about to slide off
    ld.ellipse(box(cx + 216, board_y - 84, cx + 322, board_y + 78), fill=255)
    ld.ellipse(box(cx + 244, board_y + 30, cx + 306, board_y + 118), fill=255)
    grad = Image.new("RGB", (1, W))
    for yy in range(W):
        t = min(max((yy / S - (board_y - 250)) / 380, 0), 1)
        grad.putpixel((0, yy), lerp(CRUST_L, CRUST_D, t))
    layer.paste(grad.resize((W, W)), (0, 0), loaf)
    d = ImageDraw.Draw(layer, "RGBA")
    # crust shading: darker base band + warm top light
    shade = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.rectangle(box(cx - 300, board_y - 16, cx + 330, board_y + 130),
                 fill=CRUST_D + (120,))
    shade.putalpha(ImageChops_min(shade.split()[3], loaf))
    layer.alpha_composite(shade.filter(ImageFilter.GaussianBlur(sc(10))))
    d = ImageDraw.Draw(layer, "RGBA")
    soft_ellipse(layer, cx - 120, board_y - 168, 150, 56, (255, 226, 170),
                 110, blur=24)
    d = ImageDraw.Draw(layer, "RGBA")
    # outline traced from the mask edge (offset copies read as a rim)
    edge = loaf.filter(ImageFilter.MaxFilter(17))
    from PIL import ImageChops
    rim = ImageChops.subtract(edge, loaf)
    layer.paste(Image.new("RGB", (W, W), INK), (0, 0), rim)
    d = ImageDraw.Draw(layer, "RGBA")
    # scoring slashes: pale opened cuts along the peak
    for i, (sx, sy, ln) in enumerate([(-190, -196, 92), (-96, -222, 104),
                                      (4, -206, 96), (96, -168, 78)]):
        pts = []
        for t_i in range(13):
            t = t_i / 12
            x = cx + sx + t * ln
            y = board_y + sy + 26 * t + 10 * math.sin(math.pi * t)
            pts.append((x, y))
        thick_line(d, pts, C("fbe8c4"), 19)
        thick_line(d, [(x, y + 9) for x, y in pts], CRUST_D, 7)
    # flour dusting over the crust
    blob(d, cx - 150, board_y - 176, 56, FLOUR + (140,), wobble=0.2, seed=61)
    blob(d, cx + 30, board_y - 150, 42, FLOUR + (120,), wobble=0.2, seed=62)
    blob(d, cx + 196, board_y - 84, 40, FLOUR + (140,), wobble=0.5, seed=63)
    # a drip of dough escaping the droop
    d.ellipse(box(cx + 262, board_y + 104, cx + 292, board_y + 148),
              fill=CRUST, outline=INK, width=sc(5))
    # steam curls — fresh out of the oven
    for sx, ph in [(-170, 0.0), (-40, 1.6), (110, 3.1)]:
        pts = []
        for i in range(25):
            t = i / 24
            x = cx + sx + 22 * math.sin(ph + t * 5.2)
            y = board_y - 252 - t * 92
            pts.append((x, y))
        thick_line(d, pts, (255, 255, 255, 165), 13)

    # tilt board+loaf: left side hoisted high, right side sinking
    layer = layer.rotate(-6, resample=Image.BICUBIC,
                         center=(sc(cx), sc(board_y + 20)))
    img.alpha_composite(layer)


def ImageChops_min(a, b):
    from PIL import ImageChops
    return ImageChops.darker(a, b)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGBA", (W, W), (255, 255, 255, 255))
    draw_background(img)
    draw_counter_props(img)
    draw_robot(img)
    draw_board_and_loaf(img)
    # flour clouds: one burst off the loaf, wisps at the feet
    flour_puffs(img, [(806, 300, 56), (856, 372, 42), (196, 330, 44),
                      (150, 410, 34)], alpha=170)
    flour_puffs(img, [(330, 896, 44), (700, 898, 48)], alpha=120)
    # sparkles of triumph
    d = ImageDraw.Draw(img, "RGBA")
    for sx, sy, r in [(238, 196, 22), (812, 150, 26), (886, 560, 18),
                      (128, 620, 16), (700, 96, 16)]:
        pts = []
        for i in range(8):
            a = math.pi * i / 4
            rr = r if i % 2 == 0 else r * 0.38
            pts.append((sc(sx + rr * math.cos(a)), sc(sy + rr * math.sin(a))))
        d.polygon(pts, fill=GLOW, outline=INK, width=sc(3))
    # gentle vignette to keep the eye on the hero
    vig = Image.new("L", (W, W), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-160, -160, 1184, 1184), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(sc(120)))
    dark = Image.new("RGBA", (W, W), (74, 44, 32, 56))
    dark.putalpha(ImageChops_min(dark.split()[3],
                                 Image.eval(vig, lambda v: 255 - v)))
    img.alpha_composite(dark)

    final = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    final.save(out, "PNG", optimize=True)
    print(out, final.size)


if __name__ == "__main__":
    main()
