#!/usr/bin/env python3
"""A golden retriever pretending it never touched the sofa cushion.

Stdlib-only flat illustration, drawn with scanline shapes into a
1024x1024 PNG written to /output/entry.png (fallback ./entry.png).
"""
import math, os, struct, zlib

S = 1024
buf = bytearray(S * S * 3)

def span(x, y, n, col):
    a, b = max(0, x), min(S, x + n)
    if 0 <= y < S and b > a:
        i = (y * S + a) * 3
        buf[i:i + (b - a) * 3] = bytes(col) * (b - a)

def box(x, y, w, h, col):
    for yy in range(max(0, y), min(S, y + h)):
        span(x, yy, w, col)

def oval(cx, cy, rx, ry, col):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        q = (yy - cy) / ry
        if abs(q) <= 1:
            d = int(rx * math.sqrt(1 - q * q))
            span(int(cx - d), yy, 2 * d + 1, col)

def shape(pts, col):
    top = int(min(p[1] for p in pts)); bot = int(max(p[1] for p in pts))
    for yy in range(top, bot + 1):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            span(int(a), yy, int(b - a) + 1, col)

def limb(x1, y1, x2, y2, w, col):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        oval(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps, w / 2, w / 2, col)

def curve(cx, cy, r, a0, a1, w, col):
    last = None
    for i in range(41):
        a = a0 + (a1 - a0) * i / 40
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if last:
            limb(last[0], last[1], p[0], p[1], w, col)
        last = p

def fluff(cx, cy, r, col=(255, 250, 238)):
    for dx, dy, k in [(0, 0, 1), (-.55, .18, .72), (.55, .15, .75),
                      (-.3, -.35, .66), (.32, -.32, .7), (0, .38, .8)]:
        oval(cx + dx * r, cy + dy * r, r * k, r * k * .82, col)

INK = (52, 38, 30); WALL = (238, 220, 190); WALL2 = (224, 198, 164)
FLOOR = (150, 104, 66); FLOOR2 = (128, 86, 52)
SOFA = (44, 122, 134); SOFA2 = (32, 96, 108); SOFA3 = (64, 146, 156)
GOLD = (232, 172, 84); GOLD2 = (206, 142, 60); CREAM = (252, 236, 200)
WHITE = (255, 252, 244); PINK = (238, 130, 140)

# warm living-room wall and floor
for y in range(740):
    t = y / 740
    box(0, y, S, 1, tuple(int(WALL[i] + (WALL2[i] - WALL[i]) * t) for i in range(3)))
box(0, 740, S, 284, FLOOR)
for i in range(6):
    box(0, 748 + i * 48, S, 5, FLOOR2)
oval(512, 918, 480, 100, (178, 84, 76))
oval(512, 918, 428, 82, (196, 104, 92))

# crooked picture frame, knocked by the explosion
shape([(96, 96), (300, 70), (318, 238), (114, 264)], (120, 78, 44))
shape([(118, 116), (284, 94), (298, 222), (132, 244)], (170, 208, 224))
oval(212, 150, 34, 34, (250, 204, 92))
shape([(132, 240), (210, 168), (262, 196), (296, 220)], (96, 158, 96))
# floor lamp, shade askew
limb(912, 300, 912, 740, 14, (90, 70, 54))
oval(912, 752, 62, 16, (90, 70, 54))
shape([(852, 272), (972, 252), (992, 384), (872, 404)], (244, 190, 96))
oval(930, 386, 24, 24, (255, 232, 160))

# ---- the sofa, with one cushion comprehensively exploded ----
box(120, 330, 784, 300, SOFA2)                    # back
for i, x in enumerate((140, 382, 624)):
    box(x, 348, 224, 252, SOFA if i != 1 else SOFA2)
    box(x + 14, 362, 196, 224, SOFA3 if i != 1 else SOFA)
# the ruined right cushion (kept clear of the dog): torn hole, stuffing out
oval(736, 462, 104, 104, (22, 52, 60))
shape([(672, 398), (742, 448), (694, 516), (646, 466)], (16, 40, 48))
shape([(802, 406), (762, 474), (818, 536), (846, 458)], (16, 40, 48))
fluff(736, 448, 72); fluff(662, 516, 50); fluff(820, 512, 54)
fluff(736, 366, 44)
# a second, smaller tear on the left cushion for good measure
oval(252, 486, 58, 62, (22, 52, 60))
fluff(252, 472, 46); fluff(196, 534, 36)
# seat cushions, one slid halfway off
box(140, 600, 340, 96, SOFA3); box(496, 618, 340, 96, SOFA)
shape([(496, 618), (836, 618), (866, 706), (526, 706)], SOFA3)
fluff(660, 640, 48); fluff(770, 676, 40)
# arms
box(84, 470, 92, 280, SOFA2); oval(130, 472, 52, 40, SOFA)
box(848, 470, 92, 280, SOFA2); oval(894, 472, 52, 40, SOFA)
box(150, 742, 34, 58, (90, 60, 36)); box(840, 742, 34, 58, (90, 60, 36))
# torn cushion cover flung to the floor, zipper gaping
shape([(96, 836), (268, 806), (300, 896), (128, 926)], SOFA2)
shape([(140, 846), (252, 828), (268, 876), (156, 894)], (22, 52, 60))
fluff(206, 858, 44)
# fluff absolutely everywhere: air, floor, lamp
for x, y, r in [(180, 300, 34), (330, 210, 28), (700, 180, 36), (820, 300, 30),
                (250, 700, 40), (800, 790, 46), (640, 880, 42), (380, 920, 38),
                (120, 620, 32), (920, 620, 34), (560, 250, 26), (90, 430, 28)]:
    fluff(x, y, r)
for x, y in [(300, 820), (720, 820), (860, 920), (180, 960), (520, 966)]:
    fluff(x, y, 30, (250, 242, 224))

# ---- the golden retriever: proud, upright, blameless ----
limb(660, 880, 806, 812, 52, GOLD2)               # tail, held high
fluff(818, 806, 30, CREAM)
oval(512, 806, 202, 184, INK)
oval(512, 798, 192, 174, GOLD)                    # body
oval(512, 828, 124, 132, CREAM)                   # chest ruff
for x, y in [(452, 742), (512, 724), (572, 742)]:
    fluff(x, y, 34, CREAM)
oval(368, 896, 96, 62, GOLD2); oval(656, 896, 96, 62, GOLD2)
box(428, 816, 54, 142, GOLD); box(542, 816, 54, 142, GOLD)
oval(455, 962, 58, 30, CREAM); oval(569, 962, 58, 30, CREAM)
for x in (430, 455, 480, 544, 569, 594):
    limb(x, 948, x, 972, 5, GOLD2)
# one paw rests proprietorially on a lump of evidence
fluff(672, 944, 40)
# ears, feathered
oval(352, 520, 64, 146, GOLD2); oval(672, 520, 64, 146, GOLD2)
oval(362, 546, 38, 108, (186, 122, 48)); oval(662, 546, 38, 108, (186, 122, 48))
# head held high
oval(512, 492, 182, 166, INK)
oval(512, 484, 172, 156, GOLD)
oval(512, 416, 124, 64, (244, 196, 112))
fluff(512, 336, 40)                               # fluff hat, worn with dignity
fluff(448, 362, 26)
# muzzle, serene smile, one incriminating tuft on the nose
oval(512, 580, 106, 76, CREAM)
oval(512, 536, 42, 30, INK)
oval(497, 526, 14, 9, (130, 118, 112))
fluff(548, 522, 20)
curve(512, 588, 52, 0.18 * math.pi, 0.82 * math.pi, 8, INK)
oval(512, 640, 30, 20, PINK)                      # tongue tip, unbothered
# eyes gazing nobly into the middle distance, away from the sofa
for cx in (430, 594):
    oval(cx, 466, 40, 46, WHITE)
    oval(cx - 14, 460, 18, 22, INK)
    oval(cx - 8, 450, 7, 7, WHITE)
curve(430, 414, 44, 1.18 * math.pi, 1.82 * math.pi, 11, GOLD2)
curve(594, 414, 44, 1.18 * math.pi, 1.82 * math.pi, 11, GOLD2)
# red collar with a tag: a respectable citizen
curve(512, 640, 128, 0.22 * math.pi, 0.78 * math.pi, 26, (198, 52, 56))
oval(512, 756, 22, 22, (240, 190, 70))

def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * S * 3:(y + 1) * S * 3]) for y in range(S))
    def part(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    data = (b"\x89PNG\r\n\x1a\n"
            + part(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
            + part(b"IDAT", zlib.compress(raw, 9))
            + part(b"IEND", b""))
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)

if __name__ == "__main__":
    try:
        write_png("/output/entry.png")
    except OSError:
        write_png("entry.png")
