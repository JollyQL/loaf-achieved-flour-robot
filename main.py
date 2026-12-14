"""Loaf Achieved: a flour-dusted robot's first sourdough.

Writes /output/entry.png (1024x1024). A tiny earnest kitchen robot,
apron and face dusted white from a lost fight with a flour sack,
hoists a wooden board whose lopsided sourdough leans hard to one
side; one glowing eye squints with pride. A tipped sack, a flour
spill and small white footprints tell the story. No text: the proud
face and the sagging loaf are the joke, readable at a glance.

Standard library only: shapes are drawn into a pixel buffer at twice
the final size, box-downsampled for smooth edges, PNG-encoded with
zlib.
"""

import os
import struct
import zlib
from math import cos, sin, pi, hypot

S = 2
OUT = 1024
W = H = OUT * S

WALL = (250, 233, 199)
WALL_D = (243, 218, 176)
FLOOR = (201, 138, 96)
FLOOR_D = (182, 118, 79)
WINDOW = (186, 226, 228)
WINDOW_L = (222, 242, 242)
WOOD = (172, 114, 70)
BOARD = (219, 169, 110)
BOARD_D = (190, 139, 83)
TEAL = (86, 172, 168)
TEAL_D = (57, 134, 134)
TEAL_L = (138, 206, 200)
CREAM = (255, 249, 234)
FACE = (50, 57, 72)
EYE = (255, 216, 98)
PINK = (246, 154, 152)
APRON = (255, 252, 245)
APRON_D = (233, 224, 202)
LOAF = (219, 152, 79)
LOAF_D = (180, 112, 52)
LOAF_L = (243, 194, 120)
SCORE = (252, 230, 184)
FLOUR = (255, 255, 253)
FLOUR_D = (239, 235, 225)
SACK = (226, 201, 156)
SACK_D = (197, 169, 120)
RED = (212, 96, 78)
GREEN = (112, 172, 106)
GOLD = (252, 205, 88)
INK = (74, 54, 44)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def _span(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(x0))
        x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        row = y * W * 3
        self.px[row + x0 * 3:row + (x1 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, color):
        for yy in range(int(y * S), int((y + h) * S)):
            self._span(yy, x * S, (x + w) * S - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            t = ((yy / S - cy) / ry) ** 2
            if t >= 1:
                continue
            dx = rx * (1 - t) ** 0.5
            self._span(yy, (cx - dx) * S, (cx + dx) * S, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
            y = yy / S
            xs = []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(yy, xs[i] * S, xs[i + 1] * S, color)

    def line(self, x1, y1, x2, y2, width, color):
        steps = max(2, int(hypot(x2 - x1, y2 - y1) * S))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                        width / 2, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        steps = max(8, int(abs(a1 - a0) * r))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + r * cos(a), cy + r * sin(a), width / 2, color)

    def rrect(self, x, y, w, h, r, color):
        self.rect(x + r, y, w - 2 * r, h, color)
        self.rect(x, y + r, w, h - 2 * r, color)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.circle(cx, cy, r, color)


def draw(c):
    # Kitchen: wall, floor boards, window, shelf with jars, bunting.
    c.rect(0, 0, OUT, 760, WALL)
    c.rect(0, 760, OUT, OUT - 760, FLOOR)
    for x in range(-200, OUT + 200, 170):
        c.line(x, 760, x - 90, OUT, 5, FLOOR_D)
    c.rect(0, 752, OUT, 12, WALL_D)
    c.rrect(70, 90, 250, 320, 18, WOOD)
    c.rrect(92, 112, 206, 276, 12, WINDOW)
    c.circle(245, 185, 42, GOLD)
    c.ellipse(160, 300, 95, 42, WINDOW_L)
    c.ellipse(250, 345, 80, 36, WINDOW_L)
    c.rect(188, 112, 10, 276, WOOD)
    c.rect(92, 240, 206, 10, WOOD)
    c.rect(690, 205, 280, 16, WOOD)
    for x, col, h in ((720, RED, 74), (795, TEAL, 96), (875, GOLD, 66)):
        c.rrect(x, 205 - h, 56, h, 10, col)
        c.rect(x - 4, 205 - h - 14, 64, 16, WOOD)
    for i in range(9):
        x = 60 + i * 112
        y = 42 + 26 * sin(i / 8 * pi)
        c.poly([(x, y), (x + 62, y + 6), (x + 31, y + 58)],
               [RED, GOLD, TEAL_L, PINK][i % 4])
    c.ellipse(512, 945, 360, 58, (232, 188, 148))
    c.ellipse(512, 945, 300, 44, (240, 205, 168))

    # Tipped flour sack, spill and footprints (the lost fight).
    c.ellipse(215, 905, 150, 34, FLOUR)
    c.ellipse(300, 925, 110, 26, FLOUR_D)
    c.poly([(95, 905), (150, 770), (265, 745), (300, 880), (235, 920)],
           SACK)
    c.poly([(150, 770), (265, 745), (285, 800), (175, 828)], SACK_D)
    c.ellipse(255, 790, 62, 30, FLOUR)
    c.circle(150, 845, 26, FLOUR)
    c.circle(205, 875, 20, FLOUR)
    for x, y in ((360, 905), (410, 930), (455, 900)):
        c.ellipse(x, y, 17, 10, FLOUR)

    # Robot legs and feet.
    c.rrect(438, 800, 52, 105, 20, TEAL_D)
    c.rrect(536, 800, 52, 105, 20, TEAL_D)
    c.ellipse(458, 922, 52, 24, INK)
    c.ellipse(568, 922, 52, 24, INK)
    c.ellipse(458, 914, 30, 13, FLOUR)
    c.ellipse(575, 916, 24, 11, FLOUR)

    # Body with a flour-dusted apron.
    c.rrect(392, 560, 242, 285, 70, TEAL)
    c.rrect(392, 560, 242, 60, 30, TEAL_L)
    c.poly([(448, 610), (580, 610), (612, 838), (416, 838)], APRON)
    c.poly([(448, 610), (580, 610), (590, 680), (438, 680)], APRON_D)
    c.line(448, 615, 420, 560, 13, APRON_D)
    c.line(580, 615, 608, 560, 13, APRON_D)
    c.rrect(478, 730, 74, 62, 12, APRON_D)
    for x, y, r in ((470, 700, 30), (555, 665, 22), (520, 795, 26),
                    (450, 790, 16), (585, 760, 15)):
        c.circle(x, y, r, FLOUR)
    c.circle(512, 640, 17, RED)

    # Arms raised, holding the board overhead.
    c.line(410, 615, 298, 352, 46, TEAL)
    c.line(618, 615, 728, 352, 46, TEAL)
    c.circle(410, 615, 34, TEAL_D)
    c.circle(618, 615, 34, TEAL_D)
    c.circle(295, 344, 30, TEAL_D)
    c.circle(730, 344, 30, TEAL_D)
    c.circle(295, 334, 17, FLOUR)
    c.circle(730, 334, 15, FLOUR)

    # Head: dark face screen, one squinting proud eye, flour everywhere.
    c.line(420, 380, 398, 330, 12, TEAL_D)
    c.circle(394, 318, 24, RED)
    c.circle(386, 310, 9, PINK)
    c.rrect(368, 368, 288, 228, 78, TEAL)
    c.circle(368, 482, 30, TEAL_D)
    c.circle(656, 482, 30, TEAL_D)
    c.rrect(402, 400, 220, 164, 62, FACE)
    c.circle(462, 472, 27, EYE)
    c.circle(470, 462, 10, CREAM)
    c.arc(566, 486, 30, pi * 1.12, pi * 1.88, 13, EYE)   # squint of pride
    c.arc(512, 505, 42, pi * 0.18, pi * 0.82, 12, EYE)   # grin
    c.ellipse(438, 528, 24, 13, PINK)
    c.ellipse(592, 528, 24, 13, PINK)
    for x, y, r in ((420, 405, 34), (600, 392, 28), (512, 378, 24),
                    (392, 470, 20), (638, 500, 18), (560, 428, 15)):
        c.circle(x, y, r, FLOUR)
    c.circle(438, 452, 12, FLOUR)
    c.circle(598, 540, 10, FLOUR)

    # Board and the hilariously lopsided loaf, leaning right.
    c.rrect(268, 310, 500, 34, 16, BOARD)
    c.rect(268, 334, 500, 10, BOARD_D)
    for x in (330, 450, 580, 700):
        c.circle(x, 327, 7, BOARD_D)
    c.ellipse(560, 274, 205, 66, LOAF_D)
    c.ellipse(548, 250, 198, 74, LOAF)
    c.ellipse(492, 214, 128, 52, LOAF_L)
    c.ellipse(668, 254, 92, 58, LOAF)          # the sagging shoulder
    c.ellipse(700, 286, 66, 38, LOAF_D)
    for x, y in ((430, 220), (515, 200), (600, 212)):
        c.line(x - 34, y + 16, x + 34, y - 16, 15, SCORE)
    for x, y, r in ((455, 182, 16), (560, 170, 13), (650, 200, 11)):
        c.circle(x, y, r, FLOUR)

    # Flour clouds, sparkles and two small hearts.
    for x, y, r in ((250, 330, 26), (292, 300, 18), (790, 320, 24),
                    (830, 355, 16), (180, 520, 18), (862, 540, 20)):
        c.circle(x, y, r, FLOUR)
    for x, y in ((205, 235), (845, 250), (760, 140), (330, 150)):
        c.poly([(x, y - 26), (x + 8, y - 8), (x + 26, y), (x + 8, y + 8),
                (x, y + 26), (x - 8, y + 8), (x - 26, y), (x - 8, y - 8)],
               GOLD)
    for x, y, s in ((150, 640, 1.0), (878, 660, 0.8)):
        c.circle(x - 17 * s, y, 19 * s, PINK)
        c.circle(x + 17 * s, y, 19 * s, PINK)
        c.poly([(x - 33 * s, y + 8 * s), (x + 33 * s, y + 8 * s),
                (x, y + 52 * s)], PINK)


def encode_png(c):
    raw = bytearray()
    for y in range(OUT):
        raw.append(0)
        top = (2 * y) * W * 3
        bot = (2 * y + 1) * W * 3
        for x in range(OUT):
            i = top + 2 * x * 3
            j = bot + 2 * x * 3
            for ch in range(3):
                raw.append((c.px[i + ch] + c.px[i + 3 + ch] +
                            c.px[j + ch] + c.px[j + 3 + ch]) // 4)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    # Draw at 2x, downsample in encode_png: smooth edges, exact size.
    canvas = Canvas()
    draw(canvas)
    png = encode_png(canvas)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(png)
    print(f"wrote /output/entry.png ({OUT}x{OUT}, {len(png)} bytes)")


if __name__ == "__main__":
    main()
