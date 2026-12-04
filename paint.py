#!/usr/bin/env python3
"""Render news03 entry 3: one-day world news digest, Thursday 3 December 2026.

Drawn with Pillow from the DejaVu faces on this machine. The picture is a
frozen broadsheet digest: masthead, numbers strip, three hero cards with dense
drawn scenes, ten mid cards, a pinned world map, numbered briefs, a date-check
strip and a legend. Every story named here happened or was first reported on
Thursday 3 December 2026; the strip at the bottom names the near-misses that
were left out because they belong to 1-2 December.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
FONTDIR = "/usr/share/fonts/truetype/dejavu"

W = 1024
H = 1024
NAVY = (13, 27, 62)
NAVY2 = (20, 42, 92)
PAPER = (247, 243, 234)
CARD = (255, 255, 255)
INK = (24, 24, 24)
GREY = (96, 96, 96)
FAINT = (140, 138, 130)
RED = (179, 32, 44)
REDD = (140, 20, 30)
GOLD = (217, 164, 65)
GOLDL = (240, 205, 130)
TEAL = (16, 104, 124)
GREEN = (27, 120, 60)
BLUE = (31, 80, 160)
AMBER = (176, 124, 12)
PURP = (96, 64, 140)
SKY = (178, 208, 232)
SKYD = (120, 165, 205)
SAND = (238, 226, 205)
SEA = (214, 226, 232)
LAND = (226, 214, 188)
LINEC = (205, 198, 184)

_cache = {}


def face(kind, size):
    key = (kind, size)
    got = _cache.get(key)
    if got is not None:
        return got
    names = {"serif": "DejaVuSerif.ttf", "serifb": "DejaVuSerif-Bold.ttf",
             "sans": "DejaVuSans.ttf", "sansb": "DejaVuSans-Bold.ttf"}
    picked = ImageFont.truetype(os.path.join(FONTDIR, names[kind]), size)
    _cache[key] = picked
    return picked


def tw(draw, text, font):
    return draw.textlength(text, font=font)


def wrap(draw, text, font, maxw):
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if cur == "" else cur + " " + word
        if tw(draw, trial, font) <= maxw:
            cur = trial
        if tw(draw, trial, font) > maxw and cur != "":
            lines.append(cur)
            cur = word
        if tw(draw, trial, font) > maxw and cur == "":
            cur = word
    if cur != "":
        lines.append(cur)
    return lines


def rect(d, box, fill, outline=None, width=1):
    d.rectangle(box, fill=fill, outline=outline, width=width)


def rr(d, box, rad, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)


def ell(d, box, fill, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def poly(d, pts, fill, outline=None):
    d.polygon(pts, fill=fill, outline=outline)


def line(d, pts, fill, width=1):
    d.line(pts, fill=fill, width=width)


def tri(d, x, y, w, h, fill):
    poly(d, [(x, y + h), (x + w // 2, y), (x + w, y + h)], fill)


def txt(d, x, y, s, font, fill):
    d.text((x, y), s, font=font, fill=fill)


def badge(d, x, y, s, size=11, bg=RED, fg=(255, 255, 255)):
    f = face("sansb", size)
    w = int(tw(d, s, f)) + 12
    rr(d, [x - w, y, x, y + 18], 3, bg)
    txt(d, x - w + 6, y + 3, s, f, fg)
    return w


def status_pill(d, x, y, s):
    fills = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": AMBER, "FORECAST": PURP}
    f = face("sansb", 9)
    w = int(tw(d, s, f)) + 10
    rr(d, [x - w, y, x, y + 14], 7, fills[s])
    txt(d, x - w + 5, y + 2, s, f, (255, 255, 255))
    return w


def kicker(d, x, y, s, size=10):
    txt(d, x, y, s, face("sansb", size), RED)


def sun(d, x, y, r, fill=GOLD):
    ell(d, [x - r, y - r, x + r, y + r], fill)


def smoke(d, x, y, s):
    ell(d, [x - 10 * s // 10, y - 8 * s // 10, x + 10 * s // 10, y + 8 * s // 10], (150, 150, 154))
    ell(d, [x - 4 * s // 10, y - 20 * s // 10, x + 14 * s // 10, y - 4 * s // 10], (168, 168, 172))
    ell(d, [x + 2 * s // 10, y - 32 * s // 10, x + 18 * s // 10, y - 16 * s // 10], (186, 186, 190))


def flame(d, x, y, s):
    poly(d, [(x - 14 * s // 10, y), (x, y - 26 * s // 10), (x + 4 * s // 10, y - 8 * s // 10),
             (x + 14 * s // 10, y - 18 * s // 10), (x + 16 * s // 10, y)], (232, 90, 20))
    poly(d, [(x - 7 * s // 10, y), (x, y - 14 * s // 10), (x + 8 * s // 10, y)], (248, 196, 40))


def person(d, x, y, s, shirt, skin=(214, 164, 120)):
    ell(d, [x - 3 * s // 10, y - 12 * s // 10, x + 3 * s // 10, y - 6 * s // 10], skin)
    rect(d, [x - 3 * s // 10, y - 6 * s // 10, x + 3 * s // 10, y + 2 * s // 10], shirt)
    line(d, [(x - 2 * s // 10, y + 2 * s // 10), (x - 4 * s // 10, y + 10 * s // 10)], (40, 40, 40), 2)
    line(d, [(x + 2 * s // 10, y + 2 * s // 10), (x + 5 * s // 10, y + 10 * s // 10)], (40, 40, 40), 2)


def tent(d, x, y, w, h, cloth, pole=(90, 70, 50)):
    tri(d, x, y, w, h, cloth)
    line(d, [(x + w // 2, y), (x + w // 2, y - 8)], pole, 2)
    rect(d, [x + w // 4, y + h - 8, x + 3 * w // 4, y + h], (60, 50, 40))


def pine(d, x, y, s, fill=(34, 110, 60)):
    tri(d, x - 9 * s // 10, y - 6 * s // 10, 18 * s // 10, 12 * s // 10, fill)
    tri(d, x - 7 * s // 10, y - 14 * s // 10, 14 * s // 10, 11 * s // 10, fill)
    rect(d, [x - 2 * s // 10, y + 6 * s // 10, x + 2 * s // 10, y + 11 * s // 10], (110, 80, 50))


def mountain(d, x, y, w, h, fill, snow=True):
    tri(d, x, y, w, h, fill)
    if snow:
        poly(d, [(x + w // 2 - 8, y + 12), (x + w // 2, y), (x + w // 2 + 8, y + 12),
                 (x + w // 2 + 3, y + 9), (x + w // 2, y + 13), (x + w // 2 - 3, y + 9)], (255, 255, 255))


def stars(d, x0, y0, x1, y1, n, seed):
    import random
    rng = random.Random(seed)
    for _ in range(n):
        sx = rng.randint(x0, x1)
        sy = rng.randint(y0, y1)
        r = rng.choice([1, 1, 2])
        ell(d, [sx - r, sy - r, sx + r, sy + r], (255, 255, 255))


# ---------------- scenes: hero 1-3 ----------------

def scene_kyiv(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (196, 220, 236))
    rect(d, [x, y + h - 26, x + w, y + h], (120, 122, 126))
    rect(d, [x, y + h - 34, x + w, y + h - 26], (150, 152, 156))
    for sx, sh in ((x + 2, 34), (x + 44, 48), (x + 200, 40), (x + 244, 56), (x + 286, 30)):
        rect(d, [sx, y + h - 34 - sh, sx + 26, y + h - 34], (168, 182, 198))
        for wy in range(y + h - 30 - sh, y + h - 40, 11):
            rect(d, [sx + 4, wy, sx + 22, wy + 6], (200, 210, 220))
    sun(d, x + w - 72, y + 30, 13)
    for bx in (x + 8, x + 208):
        rect(d, [bx, y + 52, bx + 34, y + h - 34], (150, 158, 168))
        for wy in range(y + 58, y + h - 40, 12):
            rect(d, [bx + 5, wy, bx + 29, wy + 7], (210, 216, 224))
    rect(d, [x + 52, y + 44, x + 196, y + h - 34], (238, 240, 242), outline=(150, 150, 150), width=1)
    rect(d, [x + 52, y + 44, x + 196, y + 58], (30, 60, 110))
    txt(d, x + 60, y + 47, "OASIS", face("sansb", 10), (255, 255, 255))
    for row in range(3):
        for col in range(7):
            wx = x + 60 + col * 19
            wy = y + 64 + row * 16
            rect(d, [wx, wy, wx + 14, wy + 11], (150, 190, 220))
    rect(d, [x + 52, y + h - 44, x + 196, y + h - 34], (200, 200, 200))
    smoke(d, x + 150, y + 46, 10)
    flame(d, x + 168, y + h - 40, 14)
    flame(d, x + 120, y + h - 38, 10)
    line(d, [(x + 60, y + 14), (x + 96, y + 22), (x + 132, y + 16)], (60, 60, 60), 1)
    poly(d, [(x + 128, y + 12), (x + 140, y + 12), (x + 136, y + 18), (x + 132, y + 18)], (50, 50, 50))
    rect(d, [x + 10, y + h - 24, x + 46, y + h - 12], RED)
    rect(d, [x + 40, y + h - 22, x + 52, y + h - 12], (200, 30, 40))
    ell(d, [x + 16, y + h - 12, x + 24, y + h - 4], (30, 30, 30))
    ell(d, [x + 36, y + h - 12, x + 44, y + h - 4], (30, 30, 30))
    rect(d, [x + 208, y + h - 23, x + 238, y + h - 12], (255, 255, 255), outline=(200, 200, 200), width=1)
    rect(d, [x + 220, y + h - 20, x + 226, y + h - 15], RED)
    ell(d, [x + 212, y + h - 12, x + 220, y + h - 4], (30, 30, 30))
    ell(d, [x + 228, y + h - 12, x + 236, y + h - 4], (30, 30, 30))
    for dx in range(x + 60, x + w - 10, 18):
        rect(d, [dx, y + h - 30, dx + 8, y + h - 28], (255, 255, 255))
    for bx, by in ((x + 108, y + h - 44), (x + 182, y + h - 42), (x + 196, y + h - 46)):
        rect(d, [bx, by, bx + 5, by + 3], (70, 70, 70))
    for tx in (x + 76, x + 104, x + 118):
        ell(d, [tx, y + 18, tx + 3, y + 21], (70, 70, 70))


def scene_nino(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (10, 22, 52))
    stars(d, x + 4, y + 4, x + w - 4, y + h // 2, 26, 7)
    ell(d, [x + 18, y + 14, x + 128, y + h - 8], (52, 110, 168))
    ell(d, [x + 30, y + 26, x + 116, y + h - 20], (40, 90, 150))
    ell(d, [x + 30, y + 46, x + 116, y + 82], (228, 110, 30))
    ell(d, [x + 42, y + 54, x + 104, y + 76], (214, 60, 30))
    ell(d, [x + 56, y + 58, x + 90, y + 72], (250, 200, 60))
    poly(d, [(x + 26, y + 30), (x + 40, y + 44), (x + 32, y + 62), (x + 24, y + 48)], (34, 130, 90))
    poly(d, [(x + 108, y + 34), (x + 122, y + 30), (x + 120, y + 52), (x + 106, y + 58)], (24, 110, 80))
    poly(d, [(x + 34, y + 92), (x + 52, y + 78), (x + 78, y + 96), (x + 104, y + 82), (x + 118, y + 96)],
         (34, 130, 90))
    poly(d, [(x + 44, y + 104), (x + 66, y + 92), (x + 92, y + 106), (x + 112, y + 96)],
         (24, 110, 80))
    rect(d, [x + w - 58, y + 12, x + w - 34, y + h - 34], (255, 255, 255), outline=(200, 200, 200), width=1)
    rect(d, [x + w - 52, y + 18, x + w - 40, y + h - 52], (214, 60, 30))
    ell(d, [x + w - 62, y + h - 52, x + w - 30, y + h - 20], (214, 60, 30))
    ell(d, [x + w - 56, y + h - 46, x + w - 36, y + h - 26], (240, 120, 80))
    for ty in range(y + 22, y + h - 56, 12):
        line(d, [(x + w - 34, ty), (x + w - 28, ty)], (120, 120, 120), 1)
    import math
    for wx in (x + 150, x + 168, x + 186):
        pts = []
        for k in range(13):
            pts.append((wx + int(3 * math.sin(k * 1.1)), y + 14 + k * 2))
        line(d, pts, GOLD, 2)
    txt(d, x + 8, y + h - 20, "SST +3.7°C · DEC PEAK", face("sansb", 10), GOLDL)


def scene_india(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (244, 230, 205))
    rect(d, [x, y + h - 14, x + w, y + h], (120, 150, 90))
    rect(d, [x + 14, y + 46, x + 150, y + h - 14], (236, 224, 198), outline=(180, 160, 130), width=1)
    ell(d, [x + 62, y + 22, x + 102, y + 52], (214, 178, 120))
    rect(d, [x + 76, y + 14, x + 88, y + 26], (190, 150, 90))
    for cx in range(x + 24, x + 146, 15):
        rect(d, [cx, y + 58, cx + 6, y + h - 26], (210, 182, 140))
    rect(d, [x + 14, y + h - 26, x + 150, y + h - 14], (200, 172, 128))
    line(d, [(x + 160, y + 10), (x + 160, y + 44)], (90, 70, 40), 2)
    rect(d, [x + 160, y + 10, x + 182, y + 22], (255, 153, 51))
    rect(d, [x + 160, y + 22, x + 182, y + 34], (255, 255, 255))
    rect(d, [x + 160, y + 34, x + 182, y + 44], (19, 136, 8))
    import math
    for ring, rr_ in enumerate((34, 26, 18)):
        for k in range(13 - ring * 2):
            ang = math.pi * (0.12 + 0.76 * k / max(1, 12 - ring * 2))
            px = x + 252 - int(rr_ * 1.7 * math.cos(ang))
            py = y + h - 30 - int(rr_ * math.sin(ang))
            col = [(255, 153, 51), (19, 136, 8), (31, 80, 160)][ring % 3]
            ell(d, [px - 4, py - 4, px + 4, py + 4], col)
    line(d, [(x + 196, y + h - 28), (x + 308, y + h - 28)], (150, 130, 100), 2)


# ---------------- scenes: mid 4-13 ----------------

def scene_jobless(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (226, 238, 230))
    bars = [34, 40, 38, 46, 52, 48, 58, 66, 62, 74]
    for i, bh in enumerate(bars):
        bx = x + 12 + i * 17
        rect(d, [bx, y + h - 14 - bh, bx + 12, y + h - 14], (30, 130, 110) if i < 8 else (200, 60, 40))
    line(d, [(x + 8, y + 14), (x + w - 8, y + 20)], RED, 1)
    for lx in range(x + 8, x + w - 8, 6):
        line(d, [(lx, y + 16), (lx + 3, y + 16)], RED, 1)


def scene_eu(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (24, 52, 130))
    import math
    for k in range(12):
        ang = 2 * math.pi * k / 12 - math.pi / 2
        sx = x + 52 + int(34 * math.cos(ang))
        sy = y + 42 + int(34 * math.sin(ang))
        poly(d, [(sx, sy - 5), (sx + 2, sy - 1), (sx + 5, sy), (sx + 2, sy + 2),
                 (sx + 1, sy + 5), (sx - 1, sy + 2), (sx - 5, sy + 1), (sx - 2, sy - 2)], GOLD)
    rect(d, [x + 104, y + 14, x + w - 12, y + h - 16], (120, 30, 40), outline=(220, 200, 180), width=1)
    rect(d, [x + 110, y + 20, x + w - 18, y + 34], (200, 170, 140))
    txt(d, x + 114, y + 23, "PASSPORT", face("sansb", 9), (60, 30, 30))
    line(d, [(x + 110, y + 44), (x + w - 18, y + 44)], (220, 200, 180), 1)
    txt(d, x + 112, y + 50, "VISA", face("sansb", 11), (255, 255, 255))
    ell(d, [x + w - 44, y + h - 34, x + w - 12, y + h - 6], None, RED, 4)
    line(d, [(x + w - 40, y + h - 10), (x + w - 16, y + h - 30)], RED, 4)


def scene_huang(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (18, 34, 66))
    rect(d, [x + 12, y + 52, x + 92, y + h - 8], (230, 230, 225))
    tri(d, x + 22, y + 34, 60, 20, (230, 230, 225))
    ell(d, [x + 44, y + 18, x + 60, y + 34], (230, 230, 225))
    for cx in range(x + 18, x + 88, 10):
        rect(d, [cx, y + 58, cx + 5, y + h - 14], (200, 200, 195))
    rect(d, [x + 118, y + 18, x + w - 16, y + h - 18], (20, 110, 60), outline=GOLD, width=2)
    for px in range(x + 112, x + w - 10, 12):
        rect(d, [px, y + 12, px + 5, y + 18], GOLD)
        rect(d, [px, y + h - 18, px + 5, y + h - 12], GOLD)
    txt(d, x + 132, y + 34, "AI", face("sansb", 22), (255, 255, 255))
    txt(d, x + 126, y + 56, "GPU", face("sansb", 10), GOLDL)


def scene_gaza(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (150, 165, 180))
    for rx in range(x + 6, x + w - 6, 18):
        line(d, [(rx, y + 6), (rx - 4, y + 20)], (110, 130, 150), 1)
    tent(d, x + 12, y + 40, 52, 26, (210, 190, 150))
    tent(d, x + 74, y + 34, 56, 30, (190, 170, 130))
    tent(d, x + 138, y + 42, 48, 24, (215, 200, 165))
    rect(d, [x, y + h - 18, x + w, y + h], (90, 130, 165))
    for wx in range(x + 4, x + w - 4, 26):
        line(d, [(wx, y + h - 10), (wx + 12, y + h - 10)], (220, 235, 245), 2)
    person(d, x + 40, y + h - 26, 8, (180, 60, 50))
    person(d, x + 150, y + h - 24, 8, (40, 90, 140))


def scene_nepal(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (170, 200, 228))
    mountain(d, x + 4, y + 18, 90, 56, (120, 140, 165))
    mountain(d, x + 70, y + 8, 100, 66, (90, 115, 145))
    mountain(d, x + 140, y + 24, 60, 46, (140, 158, 180))
    rect(d, [x, y + h - 16, x + w, y + h], (140, 170, 110))
    for hx in (x + 18, x + 62, x + 112):
        rect(d, [hx, y + h - 30, hx + 26, y + h - 16], (210, 180, 140))
        tri(d, hx - 3, y + h - 40, 32, 11, (170, 50, 40))
    line(d, [(x + 158, y + 18), (x + 158, y + 44)], (80, 60, 40), 2)
    poly(d, [(x + 158, y + 18), (x + 176, y + 24), (x + 158, y + 30)], RED)


def scene_kim(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (168, 200, 222))
    mountain(d, x + 4, y + 22, 80, 46, (110, 150, 110))
    mountain(d, x + 120, y + 14, 90, 54, (90, 135, 95))
    sun(d, x + w - 26, y + 18, 10)
    line(d, [(x + 168, y + 12), (x + 168, y + 40)], (80, 60, 40), 2)
    rect(d, [x + 168, y + 12, x + 186, y + 21], (220, 40, 40))
    ell(d, [x + 174, y + 14, x + 180, y + 19], (255, 255, 255))
    rect(d, [x + 6, y + 46, x + w - 6, y + 74], (24, 96, 52))
    rect(d, [x + 6, y + 46, x + w - 6, y + 52], (16, 70, 38))
    for wx in range(x + 16, x + w - 16, 24):
        rect(d, [wx, y + 56, wx + 14, y + 66], (250, 230, 140))
    ell(d, [x + 22, y + 74, x + 32, y + 82], (30, 30, 30))
    ell(d, [x + w - 34, y + 74, x + w - 24, y + 82], (30, 30, 30))
    rect(d, [x, y + h - 8, x + w, y + h], (90, 90, 90))


def scene_congo(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (244, 196, 130))
    sun(d, x + w - 30, y + 20, 14)
    rect(d, [x, y + h - 30, x + w, y + h], (196, 160, 90))
    rect(d, [x, y + h - 26, x + w, y + h - 20], (170, 130, 70))
    line(d, [(x + 30, y + 34), (x + 30, y + 58)], (110, 80, 40), 3)
    ell(d, [x + 8, y + 26, x + 52, y + 38], (60, 120, 50))
    ell(d, [x + 22, y + 20, x + 44, y + 30], (70, 135, 55))
    person(d, x + 84, y + h - 30, 9, (200, 60, 40))
    person(d, x + 106, y + h - 28, 9, (40, 90, 160))
    person(d, x + 128, y + h - 32, 9, (230, 200, 80))
    ell(d, [x + 150, y + h - 40, x + 162, y + h - 28], (120, 90, 50))
    rect(d, [x + 154, y + h - 30, x + 158, y + h - 20], (120, 90, 50))


def scene_brazil(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (190, 214, 236))
    rect(d, [x + 14, y + 30, x + 40, y + h - 12], (240, 240, 238), outline=(170, 170, 170), width=1)
    rect(d, [x + 48, y + 22, x + 74, y + h - 12], (240, 240, 238), outline=(170, 170, 170), width=1)
    ell(d, [x + 84, y + 44, x + 128, y + 62], (240, 240, 238), outline=(170, 170, 170), width=1)
    rect(d, [x + 84, y + 58, x + 128, y + h - 12], (240, 240, 238), outline=(170, 170, 170), width=1)
    rect(d, [x + 136, y + 44, x + w - 14, y + h - 12], (240, 240, 238), outline=(170, 170, 170), width=1)
    for wx in range(x + 142, x + w - 20, 12):
        rect(d, [wx, y + 50, wx + 7, y + 60], (170, 190, 215))
    poly(d, [(x + w - 52, y + 12), (x + w - 26, y + 12), (x + w - 26, y + 34),
             (x + w - 39, y + 48), (x + w - 52, y + 34)], (31, 80, 160))
    line(d, [(x + w - 48, y + 28), (x + w - 42, y + 34), (x + w - 32, y + 20)], (255, 255, 255), 3)
    rect(d, [x, y + h - 8, x + w, y + h], (120, 150, 90))


def scene_quake(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (178, 208, 232))
    mountain(d, x + 100, y + 26, 90, 44, (120, 140, 165))
    rect(d, [x + 12, y + h - 34, x + w, y + h], (110, 150, 190))
    for wx in range(x + 12, x + w - 12, 24):
        line(d, [(wx, y + h - 22), (wx + 12, y + h - 22)], (220, 235, 245), 2)
    rect(d, [x + 16, y + 34, x + 84, y + h - 20], (225, 200, 160))
    tri(d, x + 12, y + 26, 76, 14, (170, 50, 40))
    rect(d, [x + 30, y + 52, x + 70, y + h - 20], (240, 220, 190))
    rect(d, [x + 96, y + 14, x + w - 10, y + 44], (255, 255, 255), outline=(180, 180, 180), width=1)
    pts = [(x + 100, y + 30), (x + 108, y + 30), (x + 112, y + 18), (x + 118, y + 40),
           (x + 124, y + 22), (x + 130, y + 36), (x + 138, y + 30), (x + 146, y + 30),
           (x + 150, y + 16), (x + 156, y + 42), (x + 162, y + 30), (x + 176, y + 30)]
    line(d, pts, RED, 2)


def scene_clipper(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], (8, 14, 34))
    stars(d, x + 4, y + 4, x + w - 4, y + h - 4, 22, 11)
    ell(d, [x, y + 44, x + 64, y + 88], (40, 90, 160))
    ell(d, [x + 8, y + 56, x + 56, y + 88], (60, 130, 80))
    ell(d, [x + w - 52, y + 48, x + w - 30, y + 70], (210, 160, 110))
    rect(d, [x + w - 48, y + 52, x + w - 34, y + 66], (190, 130, 90))
    for t in range(0, 101, 10):
        px = x + 60 + (x + w - 90 - 60) * t // 100
        py = y + 18 + int(16 * (1 - (t - 50) * (t - 50) / 2500.0))
        ell(d, [px - 1, py - 1, px + 1, py + 1], GOLDL)
    rect(d, [x + 96, y + 26, x + 128, y + 40], (200, 200, 200))
    rect(d, [x + 66, y + 30, x + 96, y + 36], (90, 120, 180))
    rect(d, [x + 128, y + 30, x + 158, y + 36], (90, 120, 180))
    line(d, [(x + 112, y + 26), (x + 118, y + 18)], (200, 200, 200), 2)
    ell(d, [x + 114, y + 12, x + 124, y + 22], (220, 220, 220), outline=(150, 150, 150), width=1)


# ---------------- cards ----------------

def hero_card(d, x, y, w, h, num, kick, head, body, why, src, status, scene, btxt):
    rect(d, [x, y, x + w, y + h], CARD, outline=LINEC, width=1)
    scene(d, x + 1, y + 1, w - 2, 126)
    ell(d, [x + 8, y + 8, x + 30, y + 30], RED)
    txt(d, x + 14, y + 11, str(num), face("sansb", 13), (255, 255, 255))
    badge(d, x + w - 8, y + 10, btxt, size=11)
    ty = y + 132
    kicker(d, x + 10, ty, kick, size=10)
    hf = face("serifb", 23)
    lines = wrap(d, head, hf, w - 20)
    for i, ln in enumerate(lines[:2]):
        txt(d, x + 10, ty + 15 + i * 27, ln, hf, INK)
    bf = face("sans", 12)
    blines = wrap(d, body, bf, w - 20)
    for i, ln in enumerate(blines[:2]):
        txt(d, x + 10, ty + 72 + i * 15, ln, bf, (50, 50, 50))
    wf = face("sans", 11)
    wlines = wrap(d, "WHY IT MATTERS  " + why, wf, w - 20)
    for i, ln in enumerate(wlines[:1]):
        txt(d, x + 10, ty + 104 + i * 14, ln, wf, (70, 70, 70))
    txt(d, x + 10, ty + 120, src, face("sans", 10), GREY)
    status_pill(d, x + w - 10, ty + 119, status)


def mid_card(d, x, y, w, h, num, kick, head, body, src, status, scene, btxt):
    rect(d, [x, y, x + w, y + h], CARD, outline=LINEC, width=1)
    scene(d, x + 1, y + 1, w - 2, 86)
    ell(d, [x + 7, y + 7, x + 25, y + 25], RED)
    txt(d, x + 12, y + 9, str(num), face("sansb", 11), (255, 255, 255))
    badge(d, x + w - 7, y + 8, btxt, size=10)
    ty = y + 92
    kicker(d, x + 9, ty, kick, size=9)
    hf = face("serifb", 16)
    lines = wrap(d, head, hf, w - 18)
    for i, ln in enumerate(lines[:2]):
        txt(d, x + 9, ty + 13 + i * 19, ln, hf, INK)
    bf = face("sans", 11)
    blines = wrap(d, body, bf, w - 18)
    for i, ln in enumerate(blines[:2]):
        txt(d, x + 9, ty + 53 + i * 14, ln, bf, (50, 50, 50))
    sf = face("sans", 9)
    if tw(d, src, sf) + 72 > w - 18:
        sf = face("sans", 8)
    txt(d, x + 9, y + h - 15, src, sf, GREY)
    status_pill(d, x + w - 9, y + h - 16, status)


# ---------------- page ----------------

def draw_map(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], SEA)
    land = [[(18, 18), (70, 8), (96, 22), (88, 52), (60, 58), (34, 44), (16, 36)],
            [(30, 60), (58, 58), (66, 78), (44, 92), (28, 76)],
            [(128, 30), (150, 18), (172, 26), (168, 52), (150, 66), (132, 52)],
            [(178, 14), (232, 8), (268, 20), (262, 48), (228, 56), (196, 44), (182, 28)],
            [(252, 66), (272, 62), (278, 76), (260, 84), (248, 76)]]
    for polypts in land:
        pts = [(x + px * w // 290, y + py * h // 96) for px, py in polypts]
        poly(d, pts, LAND, outline=(190, 175, 145))
    pins = [(1, 168, 22), (2, 286, 8), (3, 216, 40), (4, 48, 30), (5, 156, 20),
            (6, 62, 22), (7, 176, 38), (8, 226, 38), (9, 244, 26), (10, 164, 60),
            (11, 92, 70), (12, 266, 72), (13, 116, 44)]
    for num, px, py in pins:
        cx = x + px * w // 290
        cy = y + py * h // 96
        ell(d, [cx - 7, cy - 7, cx + 7, cy + 7], RED, outline=(255, 255, 255), width=1)
        f = face("sansb", 8)
        twd = tw(d, str(num), f)
        txt(d, cx - twd / 2, cy - 5, str(num), f, (255, 255, 255))


def briefs_block(d, x, y, w, h):
    rect(d, [x, y, x + w, y + h], CARD, outline=LINEC, width=1)
    txt(d, x + 10, y + 6, "ALSO ON THURSDAY 3 DECEMBER", face("sansb", 11), RED)
    txt(d, x + w - 10 - tw(d, "18 MORE STORIES · ALL SOURCED", face("sansb", 9)),
        y + 8, "18 MORE STORIES · ALL SOURCED", face("sansb", 9), GREY)
    line(d, [(x + 10, y + 22), (x + w - 10, y + 22)], LINEC, 1)
    items = [
        (14, "GERMANY", "Germany summons Russia envoy over embassy hit", "AP"),
        (15, "SAUDI", "Houthi debris hits Riyadh tower; 4 hurt", "AL-MONITOR"),
        (16, "EU · META", "Commission faults Meta on AI scam ads", "EU COMM."),
        (17, "DENMARK", "Joins France nuclear deterrence pact in Paris", "REUTERS"),
        (18, "HAITI", "Joint force retakes Carrefour power plant", "WASH. POST"),
        (19, "US POLICY", "Trump signs bipartisan energy permitting law", "GUARDIAN"),
        (20, "ARGENTINA", "BHP & Lundin approve $8.7B copper-gold mine", "BHP"),
        (21, "OIL", "Brent crude falls 2.5% to $92.94 on US supply", "RIGZONE"),
        (22, "MARKETS", "Wall St mixed; Nasdaq +0.3%, Dow −0.2%", "NASDAQ"),
        (23, "JAPAN", "Yen past 161/dollar; US-Japan FX talks", "TREASURY"),
        (24, "ISRAEL", "Six MPs back Eisenkot bid to oust Netanyahu", "ANADOLU"),
        (25, "LEBANON", "Hezbollah supporters clash with army in Beirut", "GUARDIAN"),
        (26, "IRAN", "Guards claim Hormuz mine; US sees no proof", "CBS"),
        (27, "MALAYSIA", "High Court acquits ex-PM Muhyiddin of sedition", "THE STAR"),
        (28, "ETHIOPIA", "Parliament ratifies executive presidency plan", "WASH. POST"),
        (29, "CHESS", "World Championship Game 8 drawn; Sindarov 5–3", "FIDE"),
        (30, "S. KOREA", "Court upholds Kim Keon Hee term", "SBS"),
        (31, "VATICAN", "Pope condemns church attacks", "AP"),
    ]
    bf = face("sans", 9)
    tf = face("sansb", 9)
    sf = face("sans", 8)
    colw = (w - 20) // 2
    for i, (num, tag, head, src) in enumerate(items):
        cx = x + 10 + (i // 9) * colw
        cy = y + 27 + (i % 9) * 9
        txt(d, cx, cy, str(num), tf, RED)
        tagw = tw(d, tag + " ", tf)
        txt(d, cx + 18, cy, tag, tf, RED)
        hw = colw - 18 - tagw - tw(d, src, sf) - 20
        shown = head
        while tw(d, shown, bf) > hw and len(shown) > 8:
            shown = shown[:-1]
        if shown != head:
            shown = shown[:-3] + "…"
        txt(d, cx + 18 + tagw, cy, shown, bf, INK)
        txt(d, cx + colw - tw(d, src, sf) - 4, cy, src, sf, GREY)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    rect(d, [0, 0, W, 112], NAVY)
    txt(d, 12, 8, "THE WORLD IN ONE DAY", face("sansb", 13), GOLD)
    rside = "31 SOURCED STORIES · 13 DRAWN SCENES · ALL TIMES UTC"
    txt(d, W - 12 - tw(d, rside, face("sansb", 11)), 10, rside, face("sansb", 11), (200, 205, 220))
    txt(d, 12, 24, "Thursday 3 December 2026", face("serifb", 54), (255, 255, 255))
    ticker = "Kyiv mall hit by Russian drone  ·  El Niño strongest since 1950  ·  India backs 850-seat house  ·  Clipper flies past Earth"
    txt(d, 12, 90, ticker, face("sans", 14), (225, 228, 235))
    rect(d, [0, 110, W, 112], RED)
    stats = [
        ("4", "1", "killed in Kyiv mall drone strike"),
        ("+2.05°C", "2", "November heat above pre-industrial"),
        ("550→850", "3", "India seat cap backed by upper house"),
        ("181,000", "4", "new US jobless filings, lowest since 1969"),
        ("4,902", "7", "Gaza families hit by winter flooding"),
        ("3,915", "8", "Nepal flood missing now declared dead"),
    ]
    txt(d, 12, 122, "THURSDAY", face("sansb", 12), RED)
    txt(d, 12, 138, "IN NUMBERS", face("sansb", 12), RED)
    sx = 104
    sw = (W - 24 - 92) // 6
    for i, (num, sup, cap) in enumerate(stats):
        cx = sx + i * sw
        if i > 0:
            line(d, [(cx - 5, 120), (cx - 5, 166)], LINEC, 1)
        nf = face("sansb", 26)
        txt(d, cx, 118, num, nf, INK)
        txt(d, cx + tw(d, num, nf) + 2, 118, sup, face("sansb", 11), RED)
        cf = face("sans", 10)
        for j, ln in enumerate(wrap(d, cap, cf, sw - 12)[:2]):
            txt(d, cx, 146 + j * 12, ln, cf, GREY)
    rect(d, [0, 172, W, 174], RED)
    hw = (W - 20 - 16) // 3
    hy = 180
    hh = 264
    hero_card(d, 10, hy, hw, hh, 1, "UKRAINE · WAR", "Russian drone strikes Kyiv mall, killing four",
              "A daytime drone hit Obolon's Oasis mall; officials say 30+ were hurt in Kyiv.",
              "Third straight day of Kyiv strikes.",
              "The Guardian · Kyiv Independent", "CONFIRMED", scene_kyiv, "4 KILLED")
    hero_card(d, 10 + hw + 8, hy, hw, hh, 2, "GLOBAL · CLIMATE", "UN calls this El Niño the strongest on record",
              "WMO says the Pacific warming peaks in December, ~100% chance it lasts to March 2027.",
              "Strongest since 1950, by far.",
              "WMO · AP", "OFFICIAL", scene_nino, "SINCE 1950")
    hero_card(d, 10 + 2 * (hw + 8), hy, hw, hh, 3, "INDIA · PARLIAMENT", "India's upper house backs 850-seat house bill",
              "Lawmakers voted 177–65 to allow the lower house to grow to 850 seats before 2029.",
              "States must still ratify the bill.",
              "The Hindu · DD News", "CONFIRMED", scene_india, "550 → 850")
    mw = (W - 20 - 32) // 5
    my = 450
    mh = 192
    mids = [
        (4, "US · ECONOMY", "US jobless claims fall to lowest since 1969",
         "Weekly filings fell to 181,000, a tight labor market.",
         "US Labor · Bus. Times", "OFFICIAL", scene_jobless, "SINCE 1969"),
        (5, "EUROPE · DIPLOMACY", "EU ministers agree to curb Russian visas",
         "Eight-step plan cuts non-essential Russian travel.",
         "EU Council · Kyiv Ind.", "OFFICIAL", scene_eu, "8 STEPS"),
        (6, "US · TECH", "US Senate questions Nvidia chief on chips",
         "Huang vows to probe China chip diversion.",
         "US Senate · Wash. Post", "OFFICIAL", scene_huang, "CHINA CHIPS"),
        (7, "GAZA · HUMANITARIAN", "Winter storm floods Gaza tent camps",
         "Heavy rain swamped shelters; 4,902 families hit.",
         "Anadolu · Save the Children", "REPORTED", scene_gaza, "4,902 FAMILIES"),
        (8, "NEPAL · DISASTER", "Nepal lists 3,915 flood missing as dead",
         "3,292 Nepalis and 623 foreigners declared dead.",
         "CNN · AP", "CONFIRMED", scene_nepal, "3,915 DEAD"),
        (9, "CHINA · N. KOREA", "Kim wraps three-day China visit",
         "Tours Tianjin port and factory, then heads home.",
         "AP · Korea Herald", "CONFIRMED", scene_kim, "VISIT ENDS"),
        (10, "AFRICA · HUMANITARIAN", "Rebels force 1,700+ to flee eastern DR Congo",
         "At least 1,725 crossed into Burundi in 72 hours.",
         "IRC · ICRC", "REPORTED", scene_congo, "1,725 FLED"),
        (11, "BRAZIL · POLITICS", "Brazil enacts sweeping security amendment",
         "Congress enacts unified policing, tougher gang laws.",
         "Wash. Post · Prensa Latina", "CONFIRMED", scene_brazil, "ENACTED"),
        (12, "AUSTRALIA · DISASTER", "M5.3 quake shakes Queensland coast",
         "Shallow tremor off Mackay; no tsunami threat.",
         "Geoscience Aust. · ABC", "OFFICIAL", scene_quake, "M5.3"),
        (13, "SPACE · SCIENCE", "NASA Europa Clipper completes Earth flyby",
         "Passed ~3,200 km off Africa, toward Jupiter.",
         "NASA · Wash. Post", "OFFICIAL", scene_clipper, "20:14 UTC"),
    ]
    for i, m in enumerate(mids):
        row = i // 5
        col = i % 5
        mid_card(d, 10 + col * (mw + 8), my + row * (mh + 6), mw, mh, *m)
    mapx, mapy, mapw, maph = 10, 846, 296, 116
    rect(d, [mapx, mapy, mapx + mapw, mapy + maph], CARD, outline=LINEC, width=1)
    txt(d, mapx + 8, mapy + 4, "THE DAY ON THE MAP", face("sansb", 10), RED)
    txt(d, mapx + mapw - 8 - tw(d, "PINS 1–13", face("sansb", 9)), mapy + 5,
        "PINS 1–13", face("sansb", 9), GREY)
    draw_map(d, mapx + 4, mapy + 20, mapw - 8, maph - 38)
    txt(d, mapx + 8, mapy + maph - 14, "Pins match stories 1–13. Pin 2 is global; pin 13 marks the Atlantic flyby.",
        face("sans", 8), GREY)
    briefs_block(d, 314, 846, W - 314 - 10, 116)
    rect(d, [10, 966, W - 10, 992], (251, 233, 231), outline=RED, width=1)
    dc1 = "2 Dec: Kyiv embassy blast · Mauritania boat capsized · UAE quits Sudan Quad"
    dc2 = "1 Dec: Buffett dies (96) · Caine dies · Kim reaches Beijing · Estonia border shut"
    lab = "DATE CHECK — NOT 3 DEC   "
    txt(d, 18, 970, lab, face("sansb", 11), RED)
    txt(d, 18 + tw(d, lab, face("sansb", 11)), 970, dc1, face("sans", 11), INK)
    txt(d, 18, 981, dc2, face("sans", 11), INK)
    txt(d, 10, 998, "All 31 stories occurred or broke on Thursday 3 December 2026 (any time zone). Illustrations are drawn editorial artwork.",
        face("sans", 10), GREY)
    txt(d, W - 10 - tw(d, "CONFIRMED 2+ outlets · OFFICIAL agency/data · REPORTED 1 outlet · FORECAST scheduled", face("sans", 10)),
        1012, "CONFIRMED 2+ outlets · OFFICIAL agency/data · REPORTED 1 outlet · FORECAST scheduled",
        face("sans", 10), GREY)
    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    build()
