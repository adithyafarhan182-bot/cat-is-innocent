#!/usr/bin/env python3
"""The Cat Is Innocent.

A flat, bold, single-frame gag rendered with the Python standard library
only (no PIL, so it runs in any pinned python3.13 image): a prim orange
cat sits under a golden halo, paws neatly together, gazing serenely into
the distance -- while a trail of huge teal pawprints leads from a tipped
paint can, across the floor, straight to its own paint-soaked front paws.

Writes one 1024x1024 PNG to /output/entry.png (override the destination
with the ENTRY_PNG environment variable for local testing).
"""

import math
import os
import struct
import zlib

SIZE = 1024          # final image edge, pixels
SS = 2               # supersampling factor for smooth edges
W = SIZE * SS        # working canvas edge

# Palette: warm room, orange cat, one loud teal clue.
WALL = (250, 238, 214)
WALL_SHADE = (243, 222, 188)
FLOOR = (222, 170, 116)
FLOOR_LINE = (201, 148, 94)
RUG = (196, 84, 70)
RUG_RIM = (168, 62, 54)
ORANGE = (244, 141, 52)
ORANGE_DARK = (214, 104, 32)
CREAM = (255, 243, 222)
PINK = (247, 168, 176)
INK = (58, 40, 34)
TEAL = (0, 168, 168)
TEAL_DARK = (0, 132, 140)
TEAL_LIGHT = (64, 199, 196)
GOLD = (246, 190, 44)
CAN = (176, 186, 196)
CAN_DARK = (120, 132, 146)
WHITE = (255, 255, 255)

canvas = bytearray(W * W * 3)


def _span(y, x0, x1, color):
    """Fill one horizontal run on row y (working-canvas coordinates)."""
    if y < 0 or y >= W:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    start = (y * W + x0) * 3
    canvas[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x, y, w, h, color):
    for row in range(int(y * SS), int((y + h) * SS)):
        _span(row, int(x * SS), int((x + w) * SS) - 1, color)


def ellipse(cx, cy, rx, ry, color):
    """Filled axis-aligned ellipse, centre/radii in final-image pixels."""
    top = int((cy - ry) * SS)
    bottom = int((cy + ry) * SS)
    for row in range(top, bottom + 1):
        t = ((row / SS) - cy) / ry
        if abs(t) >= 1.0:
            continue
        half = rx * math.sqrt(1.0 - t * t)
        _span(row, int((cx - half) * SS), int((cx + half) * SS), color)


def ring(cx, cy, rx, ry, thick, color):
    """Ellipse outline of the given thickness (for the halo)."""
    top = int((cy - ry - thick) * SS)
    bottom = int((cy + ry + thick) * SS)
    for row in range(top, bottom + 1):
        fy = row / SS
        t_out = (fy - cy) / (ry + thick / 2)
        t_in = (fy - cy) / max(1.0, ry - thick / 2)
        if abs(t_out) >= 1.0:
            continue
        half_out = (rx + thick / 2) * math.sqrt(1.0 - t_out * t_out)
        if abs(t_in) < 1.0:
            half_in = (rx - thick / 2) * math.sqrt(1.0 - t_in * t_in)
            _span(row, int((cx - half_out) * SS), int((cx - half_in) * SS), color)
            _span(row, int((cx + half_in) * SS), int((cx + half_out) * SS), color)
        else:
            _span(row, int((cx - half_out) * SS), int((cx + half_out) * SS), color)


def polygon(points, color):
    """Filled polygon via scanline intersections."""
    ys = [p[1] for p in points]
    top, bottom = int(min(ys) * SS), int(max(ys) * SS)
    n = len(points)
    for row in range(top, bottom + 1):
        fy = row / SS
        hits = []
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= fy < y2) or (y2 <= fy < y1):
                hits.append(x1 + (fy - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            _span(row, int(hits[i] * SS), int(hits[i + 1] * SS), color)


def thick_line(x1, y1, x2, y2, width, color):
    """A line with round caps: stamp discs along the segment."""
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                width / 2, width / 2, color)


def arc(cx, cy, rx, ry, start_deg, end_deg, width, color):
    """Elliptical arc (whiskers, smiles, closed happy eyes)."""
    steps = max(8, int(abs(end_deg - start_deg) / 3))
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                width / 2, width / 2, color)


def pawprint(cx, cy, scale, color, tilt=0.0):
    """One unmistakable pawprint: big pad plus four toe beans."""
    cos_t, sin_t = math.cos(tilt), math.sin(tilt)

    def place(dx, dy, rx, ry):
        ellipse(cx + (dx * cos_t - dy * sin_t) * scale,
                cy + (dx * sin_t + dy * cos_t) * scale,
                rx * scale, ry * scale, color)

    place(0, 14, 30, 24)                      # main pad
    for dx, dy in ((-38, -16), (-14, -30), (14, -30), (38, -16)):
        place(dx, dy, 11, 15)                 # toes


def paint_splash(cx, cy, rx, ry):
    """Irregular teal puddle: overlapping blobs with a glossy highlight."""
    ellipse(cx, cy, rx, ry, TEAL)
    ellipse(cx - rx * 0.55, cy + ry * 0.25, rx * 0.5, ry * 0.7, TEAL)
    ellipse(cx + rx * 0.6, cy + ry * 0.3, rx * 0.45, ry * 0.65, TEAL)
    ellipse(cx + rx * 0.25, cy - ry * 0.55, rx * 0.4, ry * 0.55, TEAL)
    ellipse(cx - rx * 0.3, cy - ry * 0.3, rx * 0.35, ry * 0.28, TEAL_LIGHT)
    for dx, dy, r in ((-rx * 1.25, ry * 0.5, 9), (rx * 1.2, ry * 0.7, 7),
                      (rx * 0.9, -ry * 0.9, 6), (-rx * 0.9, -ry * 0.8, 5)):
        ellipse(cx + dx, cy + dy, r, r * 0.7, TEAL)


def draw_room():
    rect(0, 0, SIZE, 700, WALL)
    rect(0, 660, SIZE, 44, WALL_SHADE)        # skirting shadow line
    rect(0, 700, SIZE, SIZE - 700, FLOOR)
    for i, y in enumerate((760, 836, 918)):   # floorboards
        rect(0, y, SIZE, 5, FLOOR_LINE)
    # A simple framed picture on the wall, politely crooked.
    polygon([(96, 120), (330, 96), (348, 300), (114, 324)], (150, 104, 66))
    polygon([(118, 140), (312, 120), (326, 282), (132, 302)], (188, 224, 232))
    ellipse(222, 196, 52, 52, GOLD)           # painted sun
    polygon([(132, 302), (326, 282), (320, 236), (250, 262),
             (196, 238), (138, 268)], (120, 184, 110))
    # Round rug under the suspect.
    ellipse(668, 884, 330, 104, RUG_RIM)
    ellipse(668, 876, 318, 96, RUG)
    ellipse(668, 876, 250, 70, (206, 100, 84))


def draw_tipped_can():
    """Paint can on its side at left, teal pouring out of the mouth."""
    paint_splash(238, 828, 150, 44)
    # Body: a chunky cylinder lying down, mouth facing right-down.
    polygon([(120, 688), (252, 724), (238, 824), (106, 788)], CAN)
    polygon([(120, 688), (252, 724), (246, 762), (114, 726)], CAN_DARK)
    ellipse(168, 758, 52, 24, TEAL)           # label band of paint colour
    ellipse(245, 774, 30, 52, CAN_DARK)       # open mouth rim
    ellipse(248, 774, 21, 42, TEAL_DARK)      # paint still inside
    thick_line(252, 806, 286, 838, 20, TEAL)  # pouring stream
    thick_line(132, 712, 196, 730, 10, WHITE)  # tin highlight streak


def draw_trail():
    """The giveaway: huge teal pawprints marching to the cat."""
    prints = [
        (318, 936, 1.15, 0.4),
        (438, 872, 1.2, -0.35),
        (552, 940, 1.25, 0.35),
        (636, 872, 1.05, -0.3),
    ]
    for cx, cy, scale, tilt in prints:
        pawprint(cx, cy, scale, TEAL, tilt)


def draw_cat():
    """The suspect: frontal, prim, haloed, paws together -- and teal."""
    cx = 712
    # Tail curling round the side, tip dipped in paint.
    arc(cx + 140, 796, 92, 96, -80, 165, 46, ORANGE)
    arc(cx + 140, 796, 92, 96, 108, 165, 46, TEAL)
    for a in (-46, -14, 18):                 # tail stripes
        rad = math.radians(a)
        ellipse(cx + 140 + 92 * math.cos(rad), 796 + 96 * math.sin(rad),
                15, 15, ORANGE_DARK)
    # Haunches and body: one calm pear.
    ellipse(cx - 118, 806, 74, 96, ORANGE)
    ellipse(cx + 118, 806, 74, 96, ORANGE)
    ellipse(cx, 700, 148, 196, ORANGE)
    ellipse(cx, 742, 92, 142, CREAM)          # chest bib
    for dy in (612, 648):                     # faint body stripes
        arc(cx - 128, dy, 26, 12, 200, 340, 10, ORANGE_DARK)
        arc(cx + 128, dy, 26, 12, 200, 340, 10, ORANGE_DARK)
    # Front legs straight down, side by side, very proper.
    polygon([(cx - 54, 696), (cx - 10, 696), (cx - 12, 852),
             (cx - 56, 852)], ORANGE)
    polygon([(cx + 10, 696), (cx + 54, 696), (cx + 56, 852),
             (cx + 12, 852)], ORANGE)
    # The incriminating front paws, soaked in teal paint.
    ellipse(cx - 34, 862, 44, 33, TEAL)
    ellipse(cx + 34, 862, 44, 33, TEAL)
    ellipse(cx - 34, 902, 12, 8, TEAL)        # fresh drips under the paws
    ellipse(cx + 40, 906, 9, 6, TEAL)
    ellipse(cx - 46, 852, 14, 9, TEAL_LIGHT)
    ellipse(cx + 22, 852, 14, 9, TEAL_LIGHT)
    for dx in (-46, -34, -22, 22, 34, 46):    # toe separations
        thick_line(cx + dx, 846, cx + dx, 862, 4, TEAL_DARK)
    # Ears.
    polygon([(cx - 138, 420), (cx - 128, 252), (cx - 34, 352)], ORANGE)
    polygon([(cx + 138, 420), (cx + 128, 252), (cx + 34, 352)], ORANGE)
    polygon([(cx - 116, 396), (cx - 110, 300), (cx - 58, 362)], PINK)
    polygon([(cx + 116, 396), (cx + 110, 300), (cx + 58, 362)], PINK)
    # Head: big and round.
    ellipse(cx, 452, 168, 148, ORANGE)
    ellipse(cx, 520, 104, 76, CREAM)          # muzzle area
    for dx in (-44, 0, 44):                   # forehead stripes
        thick_line(cx + dx, 322, cx + dx, 366, 13, ORANGE_DARK)
    # One teal pawprint stamped on the cheek, unnoticed.
    pawprint(cx + 116, 492, 0.52, TEAL, tilt=0.5)
    # Eyes: huge, round, gazing up-left at nothing in particular.
    for dx in (-66, 66):
        ellipse(cx + dx, 448, 34, 40, WHITE)
        ellipse(cx + dx - 10, 436, 17, 21, INK)
        ellipse(cx + dx - 16, 428, 6, 8, WHITE)
    # Raised innocent brows.
    arc(cx - 66, 398, 36, 16, 195, 345, 9, ORANGE_DARK)
    arc(cx + 66, 398, 36, 16, 195, 345, 9, ORANGE_DARK)
    # Nose and tiny smug smile.
    polygon([(cx - 16, 506), (cx + 16, 506), (cx, 528)], (232, 110, 124))
    arc(cx - 20, 524, 22, 16, 15, 150, 7, INK)
    arc(cx + 20, 524, 22, 16, 30, 165, 7, INK)
    # Whiskers, one with a teal bead of paint on the end.
    for dy, tilt in ((-8, -14), (10, 0), (28, 14)):
        thick_line(cx - 84, 512 + dy, cx - 196, 512 + dy + tilt, 5, INK)
        thick_line(cx + 84, 512 + dy, cx + 196, 512 + dy + tilt, 5, INK)
    ellipse(cx + 198, 512, 10, 13, TEAL)
    # Blush.
    ellipse(cx - 122, 522, 26, 15, PINK)
    # The halo: innocence, advertised.
    ring(cx, 238, 104, 30, 17, GOLD)
    ellipse(cx - 60, 222, 30, 8, (255, 226, 130))


def downsample():
    """Average each SSxSS block down to the final SIZE x SIZE image."""
    out = bytearray(SIZE * SIZE * 3)
    area = SS * SS
    for y in range(SIZE):
        for x in range(SIZE):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * W + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += canvas[i]
                    g += canvas[i + 1]
                    b += canvas[i + 2]
            o = (y * SIZE + x) * 3
            out[o] = r // area
            out[o + 1] = g // area
            out[o + 2] = b // area
    return bytes(out)


def write_png(path, pixels):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)                         # filter: none
        raw += pixels[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw_room()
    draw_tipped_can()
    draw_trail()
    draw_cat()
    out = os.environ.get("ENTRY_PNG", "/output/entry.png")
    write_png(out, downsample())


if __name__ == "__main__":
    main()
