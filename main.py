#!/usr/bin/env python3
"""Tongue Out, He Pours His Own Face — make.fun entry, stdlib only.

Renders at 2048x2048 with scanline primitives, box-downscales to
1024x1024 for anti-aliased edges, writes PNG via zlib+struct.
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor
W = H = 1024 * S
rows = [bytearray(W * 3) for _ in range(H)]


def _span(y, x0, x1, color, alpha=255, clip=None):
    if y < 0 or y >= H:
        return
    if clip is not None:
        cx, cy, rx, ry = clip
        t = 1.0 - ((y / S - cy) / ry) ** 2
        if t <= 0:
            return
        dx = rx * math.sqrt(t)
        x0 = max(x0, int((cx - dx) * S))
        x1 = min(x1, int((cx + dx) * S))
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    row = rows[y]
    r, g, b = color
    if alpha >= 255:
        row[x0 * 3:(x1 + 1) * 3] = bytes((r, g, b)) * (x1 - x0 + 1)
    else:
        a = alpha / 255.0
        ia = 1.0 - a
        for x in range(x0, x1 + 1):
            i = x * 3
            row[i] = int(r * a + row[i] * ia)
            row[i + 1] = int(g * a + row[i + 1] * ia)
            row[i + 2] = int(b * a + row[i + 2] * ia)


def _grad_color(grad, y1024):
    top, bot, y0, y1 = grad
    t = min(1.0, max(0.0, (y1024 - y0) / max(1.0, y1 - y0)))
    return tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))


def ellipse(cx, cy, rx, ry, color, alpha=255, clip=None, grad=None):
    y_lo = int((cy - ry) * S)
    y_hi = int((cy + ry) * S)
    for y in range(y_lo, y_hi + 1):
        t = 1.0 - ((y / S - cy) / ry) ** 2
        if t < 0:
            continue
        dx = rx * math.sqrt(t)
        c = _grad_color(grad, y / S) if grad else color
        _span(y, int((cx - dx) * S), int((cx + dx) * S), c, alpha, clip)


def polygon(pts, color, alpha=255, clip=None, grad=None):
    ys = [p[1] for p in pts]
    y_lo, y_hi = int(min(ys) * S), int(max(ys) * S)
    n = len(pts)
    for y in range(y_lo, y_hi + 1):
        yy = y / S
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        c = _grad_color(grad, yy) if grad else color
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(xs[i] * S), int(xs[i + 1] * S), c, alpha, clip)


def capsule(p1, p2, r, color, alpha=255, clip=None):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * r, dx / ln * r
    polygon([(p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny),
             (p2[0] - nx, p2[1] - ny), (p1[0] - nx, p1[1] - ny)],
            color, alpha, clip)
    ellipse(p1[0], p1[1], r, r, color, alpha, clip)
    ellipse(p2[0], p2[1], r, r, color, alpha, clip)


def polyline(pts, r, color, alpha=255, clip=None):
    for a, b in zip(pts, pts[1:]):
        capsule(a, b, r, color, alpha, clip)


def arc(cx, cy, rx, ry, a0, a1, r, color, alpha=255, clip=None, steps=40):
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
            cy + ry * math.sin(a0 + (a1 - a0) * i / steps))
           for i in range(steps + 1)]
    polyline(pts, r, color, alpha, clip)


def rrect(x0, y0, x1, y1, rad, color, alpha=255, clip=None, grad=None):
    polygon([(x0 + rad, y0), (x1 - rad, y0), (x1, y0 + rad), (x1, y1 - rad),
             (x1 - rad, y1), (x0 + rad, y1), (x0, y1 - rad), (x0, y0 + rad)],
            color, alpha, clip, grad)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                   (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        ellipse(cx, cy, rad, rad, color, alpha, clip)


# ---- palette -------------------------------------------------------------
CREAM = (255, 243, 222)
ORANGE = (232, 138, 62)
ORANGE_D = (198, 102, 38)
ORANGE_L = (248, 172, 96)
BROWN = (92, 52, 32)
DARK = (52, 34, 26)
TEAL = (38, 122, 116)
TEAL_D = (26, 92, 90)
RED = (196, 62, 52)
PINK = (246, 150, 140)
STEEL_L = (226, 233, 238)
STEEL = (168, 182, 192)
STEEL_D = (110, 126, 138)

# ---- background: warm cafe ----------------------------------------------
for y in range(H):
    c = _grad_color(((250, 226, 188), (214, 150, 104), 0, 1024), y / S)
    rows[y][:] = bytes(c) * W
# window arch, upper right
polygon([(770, 430), (770, 190), (800, 95), (875, 55), (950, 95),
         (980, 190), (980, 430)], (255, 238, 200))
polygon([(790, 430), (790, 200), (815, 120), (875, 85), (935, 120),
         (960, 200), (960, 430)], (252, 222, 170))
capsule((875, 80), (875, 430), 5, (206, 158, 110))
capsule((790, 255), (960, 255), 5, (206, 158, 110))
rrect(758, 428, 992, 446, 8, (170, 116, 74))
polygon([(772, 150), (812, 108), (818, 300), (786, 340), (772, 300)],
        (64, 140, 134), alpha=200)                    # curtains
polygon([(978, 150), (938, 108), (932, 300), (964, 340), (978, 300)],
        (64, 140, 134), alpha=200)
ellipse(875, 200, 120, 150, (255, 246, 214), alpha=70)
# shelf with cups, upper left
rrect(30, 262, 185, 280, 8, (150, 96, 58))
for i, cx in enumerate((58, 104, 150)):
    col = [(196, 84, 66), (64, 140, 134), (238, 190, 96)][i]
    rrect(cx - 20, 220, cx + 20, 262, 7, col)
    arc(cx + 24, 241, 11, 14, -1.3, 1.3, 5, col)
# pendant lamps + glow
for cx, cy in ((150, 96), (905, 60)):
    capsule((cx, 0), (cx, cy - 28), 4, (120, 80, 52))
    for rr, aa in ((150, 26), (105, 36), (65, 48)):
        ellipse(cx, cy + 26, rr, rr * 0.82, (255, 214, 140), alpha=aa)
    polygon([(cx - 52, cy + 22), (cx + 52, cy + 22), (cx + 24, cy - 30),
             (cx - 24, cy - 30)], (58, 96, 94))
    ellipse(cx, cy + 26, 17, 13, (255, 226, 150))
# soft bokeh
for cx, cy, r in ((60, 420, 34), (985, 540, 42), (70, 640, 24),
                  (960, 330, 26), (330, 70, 20), (700, 120, 30)):
    ellipse(cx, cy, r, r, (255, 232, 190), alpha=52)

# ---- Shiba: ears, torso, head -------------------------------------------
polygon([(150, 320), (196, 84), (228, 92), (330, 208), (300, 330)], ORANGE_D)
polygon([(196, 282), (214, 140), (292, 222)], (250, 196, 158))
polygon([(498, 212), (604, 78), (638, 90), (668, 308), (560, 330)], ORANGE_D)
polygon([(545, 238), (606, 138), (632, 272)], (250, 196, 158))
ellipse(390, 880, 285, 245, ORANGE, grad=(ORANGE_L, ORANGE_D, 660, 1080))
HEAD = (395, 420, 305, 288)
ellipse(*HEAD[:2], HEAD[2], HEAD[3], ORANGE,
        grad=(ORANGE_L, ORANGE, 140, 700))
ellipse(300, 300, 250, 210, (255, 196, 128), alpha=90, clip=HEAD)   # key light
ellipse(560, 620, 240, 200, ORANGE_D, alpha=70, clip=HEAD)           # shade
# fur strokes along the rim
for i in range(18):
    a = math.radians(155 + i * 13)
    x = 395 + 294 * math.cos(a)
    y = 420 + 278 * math.sin(a)
    capsule((x, y), (x - 11 * math.cos(a), y - 11 * math.sin(a)),
            4, ORANGE_D, alpha=65, clip=HEAD)
# cream cheeks + muzzle
ellipse(405, 552, 222, 158, CREAM, grad=((255, 250, 236), (250, 226, 192), 400, 710))
ellipse(405, 470, 120, 105, CREAM, alpha=160)
# flat cap between the ears, tilted, right ear peeking past it
ellipse(418, 168, 158, 62, TEAL_D)
ellipse(418, 150, 140, 52, TEAL)
ellipse(418, 138, 105, 38, (64, 150, 142), alpha=150)
ellipse(472, 202, 118, 27, TEAL_D)                                    # brim
ellipse(418, 104, 16, 12, RED)                                        # button
# brows: raised in concentration
capsule((238, 382), (330, 364), 11, ORANGE_D)
capsule((472, 364), (564, 382), 11, ORANGE_D)
# eyes locked down-right on the cup
for cx in (288, 518):
    ellipse(cx, 452, 44, 50, (255, 252, 246))
    ellipse(cx + 19, 480, 27, 31, (70, 40, 24))
    ellipse(cx + 19, 480, 15, 18, DARK)
    ellipse(cx + 10, 468, 8, 9, (255, 255, 255))
    arc(cx, 446, 46, 52, math.radians(195), math.radians(345), 7, BROWN)
# blush, nose, mouth, tongue tip out
ellipse(205, 548, 52, 30, PINK, alpha=120)
ellipse(402, 536, 44, 31, DARK)
ellipse(388, 526, 15, 9, (120, 96, 86))
capsule((402, 566), (402, 592), 6, BROWN)
arc(368, 578, 36, 26, math.radians(15), math.radians(140), 6, BROWN)
arc(442, 578, 36, 26, math.radians(40), math.radians(165), 6, BROWN)
polygon([(420, 594), (462, 592), (464, 622), (418, 622)], (244, 120, 128))
ellipse(441, 626, 24, 28, (244, 120, 128))
capsule((441, 604), (441, 642), 4, (214, 88, 100))
ellipse(433, 620, 8, 13, (255, 178, 178), alpha=170)

# ---- apron, straps, pocket, neckerchief ----------------------------------
polygon([(252, 672), (540, 672), (598, 1024), (196, 1024)], TEAL,
        grad=((52, 140, 132), TEAL_D, 660, 1024))
capsule((320, 650), (326, 706), 15, TEAL_D)          # neck straps (connect)
capsule((474, 650), (468, 706), 15, TEAL_D)
rrect(252, 664, 542, 706, 16, TEAL_D)                # bib top band
polygon([(316, 648), (397, 680), (478, 648), (442, 724), (397, 762),
         (352, 724)], RED)
ellipse(397, 712, 28, 24, (170, 46, 40))             # knot
polygon([(380, 728), (397, 712), (402, 782), (384, 788)], RED)
polygon([(414, 728), (397, 712), (418, 776), (434, 764)], (178, 52, 44))
capsule((242, 838), (556, 838), 15, TEAL_D)          # waist strap
polygon([(566, 838), (622, 806), (628, 852), (580, 862)], TEAL_D)  # bow
polygon([(566, 838), (616, 876), (596, 902), (566, 864)], TEAL_D)
rrect(318, 792, 478, 892, 18, (32, 106, 102))        # pocket
for x in range(334, 470, 22):                        # stitching
    capsule((x, 808), (x + 11, 808), 3, (250, 226, 170))
capsule((372, 848), (372, 884), 5, (250, 226, 170))  # spoon in pocket
ellipse(372, 834, 15, 19, STEEL_L)
ellipse(372, 834, 9, 12, STEEL)

# ---- counter --------------------------------------------------------------
polygon([(0, 902), (1024, 902), (1024, 1024), (0, 1024)], (146, 92, 54),
         grad=((176, 116, 70), (116, 70, 40), 902, 1024))
capsule((0, 902), (1024, 902), 6, (214, 158, 102))
for x in range(90, 1024, 150):
    capsule((x, 916), (x - 26, 1024), 4, (104, 62, 36), alpha=150)
ellipse(745, 982, 275, 40, (84, 48, 28), alpha=110)  # contact shadow

# ---- cup, saucer, latte art ----------------------------------------------
arc(948, 868, 58, 72, math.radians(-78), math.radians(78), 21, (178, 66, 54))
ellipse(745, 968, 258, 44, (250, 238, 218), grad=(CREAM, (226, 200, 164), 930, 1010))
ellipse(745, 960, 196, 32, (236, 216, 184))
polygon([(542, 798), (948, 798), (918, 918), (862, 962), (628, 962),
         (572, 918)], (198, 76, 60), grad=((222, 104, 80), (168, 58, 46), 790, 970))
ellipse(745, 940, 150, 34, (168, 58, 46))
polygon([(560, 838), (930, 838), (922, 884), (568, 884)], CREAM, alpha=235)
ellipse(745, 922, 28, 21, CREAM)                     # paw-print motif
for dx, dy in ((-40, -16), (-14, -25), (14, -25), (40, -16)):
    ellipse(745 + dx, 922 + dy, 11, 13, CREAM)
ellipse(640, 880, 42, 78, (255, 190, 160), alpha=80)  # gloss
COFFEE = (745, 800, 204, 63)
ellipse(*COFFEE[:2], COFFEE[2], COFFEE[3], (122, 72, 40),
        grad=((150, 92, 52), (96, 54, 30), 740, 864))
arc(745, 800, 204, 63, 0, math.tau, 5, (250, 238, 218))
# latte art: his own face in the foam — big, clear, clipped to the coffee
polygon([(688, 788), (694, 752), (726, 776)], CREAM, clip=COFFEE)
polygon([(764, 776), (796, 752), (802, 788)], CREAM, clip=COFFEE)
ellipse(745, 800, 92, 42, CREAM, clip=COFFEE)
ellipse(712, 796, 9, 6, BROWN, clip=COFFEE)
ellipse(778, 796, 9, 6, BROWN, clip=COFFEE)
ellipse(745, 810, 13, 7, BROWN, clip=COFFEE)
ellipse(756, 824, 11, 6, (244, 120, 128), clip=COFFEE)   # foam tongue
for sx in (-1, 1):                                        # rosetta leaves
    for i in range(3):
        ellipse(745 + sx * (126 + i * 24), 800 - 16 + i * 15,
                21 - i * 4, 10, CREAM, alpha=235, clip=COFFEE)

# ---- arm + pitcher + gripping paw ----------------------------------------
capsule((552, 822), (572, 652), 54, ORANGE)           # arm, ends at the paw
capsule((534, 816), (550, 676), 16, ORANGE_D, alpha=120)
capsule((568, 694), (570, 664), 48, CREAM)            # sleeve cuff
# handle loop + vertical bar behind the paw
arc(572, 598, 56, 76, math.radians(88), math.radians(272), 15, STEEL_D)
arc(572, 598, 56, 76, math.radians(88), math.radians(272), 7, STEEL)
capsule((544, 536), (544, 664), 13, STEEL_D)
# pitcher body, tilted toward the cup, spout low over the foam
polygon([(612, 498), (738, 546), (782, 692), (748, 726), (656, 740),
         (586, 676)], STEEL, grad=(STEEL_L, STEEL_D, 490, 750))
ellipse(672, 712, 62, 28, STEEL)                              # rounded base
polygon([(738, 546), (792, 702), (782, 692)], STEEL)          # spout wedge
capsule((752, 610), (788, 698), 5, STEEL_D, alpha=160)        # spout lip
polygon([(634, 522), (686, 544), (662, 722), (616, 670)], (255, 255, 255),
         alpha=105)                                            # highlight band
polygon([(706, 562), (744, 586), (738, 716), (698, 728)], STEEL_D, alpha=110)
polygon([(612, 498), (738, 546), (726, 574), (618, 530)], (96, 112, 124))
polygon([(624, 508), (726, 552), (718, 568), (630, 528)], CREAM)  # milk surface
capsule((618, 676), (738, 724), 6, STEEL_D, alpha=140)
# paw wrapping the handle: base, then three fingers over the bar
ellipse(562, 610, 52, 66, CREAM, grad=((255, 250, 236), (244, 218, 182), 544, 680))
for i, fy in enumerate((560, 604, 648)):
    capsule((532, fy), (598, fy + 6), 21, CREAM)
    capsule((532, fy + 17), (592, fy + 22), 4, (216, 182, 146))
    ellipse(592, fy + 4, 11, 14, PINK, alpha=200)     # toe beans
capsule((524, 552), (524, 668), 5, (216, 182, 146), alpha=160)

# ---- milk stream: spout -> exact centre of the foam face ------------------
polygon([(776, 694), (790, 700), (752, 792), (741, 792)], (255, 248, 230))
capsule((781, 702), (748, 788), 4, (255, 255, 255))
ellipse(745, 794, 30, 9, (255, 248, 230), alpha=200, clip=COFFEE)

# ---- other paw steadying the saucer ---------------------------------------
capsule((566, 900), (536, 946), 40, ORANGE)
ellipse(522, 952, 64, 38, CREAM, grad=((255, 250, 236), (244, 218, 182), 916, 990))
for dx in (-34, 0, 34):
    capsule((522 + dx, 928), (522 + dx, 958), 4, (216, 182, 146))
    ellipse(522 + dx, 966, 10, 8, PINK, alpha=200)

# ---- steam curls -----------------------------------------------------------
for cx, ph in ((892, 0.0),):
    pts = [(cx + 17 * math.sin(ph + t * 2.6), 740 - t * 108)
           for t in [i / 24 for i in range(25)]]
    polyline(pts, 7, (255, 250, 240), alpha=85)

# ---- downscale 2x2 box + PNG encode ---------------------------------------
out = bytearray()
for y in range(1024):
    r0, r1 = rows[2 * y], rows[2 * y + 1]
    line = bytearray(1024 * 3)
    for x in range(1024):
        i, j = x * 6, x * 3
        line[j] = (r0[i] + r0[i + 3] + r1[i] + r1[i + 3]) >> 2
        line[j + 1] = (r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4]) >> 2
        line[j + 2] = (r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5]) >> 2
    out += b"\x00" + line


def png_bytes(raw):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


data = png_bytes(out)
if len(data) > 1024 * 1024:  # posterize fallback keeps us under 1 MiB
    q = bytearray(out)
    for i in range(len(q)):
        if i % (1024 * 3 + 1):
            q[i] &= 0xFC
    data = png_bytes(q)

candidates = []
env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
if env_dir:
    candidates.append(os.path.join(env_dir, "entry.png"))
candidates += ["/output/entry.png", "output/entry.png", "entry.png"]
for path in candidates:
    try:
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(data)
        print(f"wrote {path} ({len(data)} bytes, 1024x1024)")
        break
    except OSError:
        continue
else:
    raise SystemExit("no writable output path")
