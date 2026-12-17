#!/usr/bin/env python3
"""A Friendly Robot Trying to Bake Bread — one 1024x1024 PNG.

Pure-standard-library rasterizer (no PIL assumed in the sandbox):
a tiny earnest kitchen robot, dusted head-to-toe in flour, proudly
hoists a hilariously lopsided sourdough loaf — one cheek of the loaf
ballooned huge, the other pinched small — while steam curls, flour
motes sparkle and the warm kitchen glows behind it. Drawn at 2x and
box-downsampled for smooth edges; PNG written with zlib/struct.
"""

import math
import os
import struct
import zlib

SS = 2
W = 1024 * SS
H = 1024 * SS
buf = bytearray(W * H * 3)

INK = (64, 42, 52)          # warm plum-brown outline
CREAM = (255, 243, 222)
TEAL = (64, 168, 164)
TEAL_D = (38, 120, 122)
CORAL = (244, 114, 92)
GOLD = (246, 183, 84)
BREAD = (222, 144, 66)
BREAD_D = (176, 98, 40)
BREAD_L = (250, 205, 130)
FLOUR = (255, 252, 244)


def _span(y, x0, x1, color, alpha=255):
    if y < 0 or y >= H or alpha <= 0:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    r, g, b = color
    base = (y * W + x0) * 3
    n = x1 - x0 + 1
    if alpha >= 255:
        buf[base:base + 3 * n] = bytes((r, g, b)) * n
    else:
        a = alpha / 255.0
        ia = 1.0 - a
        for ch, c in enumerate((r, g, b)):
            table = bytes(int(c * a + v * ia) for v in range(256))
            seg = bytes(buf[base + ch:base + 3 * n:3]).translate(table)
            buf[base + ch:base + 3 * n:3] = seg


def S(v):
    return v * SS


def rect(x, y, w, h, color, alpha=255):
    for yy in range(int(S(y)), int(S(y + h))):
        _span(yy, S(x), S(x + w) - 1, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255):
    y0, y1 = int(S(cy - ry)), int(S(cy + ry))
    for yy in range(y0, y1 + 1):
        t = (yy / SS - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, S(cx - dx), S(cx + dx), color, alpha)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha)


def rrect(x, y, w, h, rad, color, alpha=255):
    rect(x + rad, y, w - 2 * rad, h, color, alpha)
    rect(x, y + rad, w, h - 2 * rad, color, alpha)
    for cx, cy in ((x + rad, y + rad), (x + w - rad, y + rad),
                   (x + rad, y + h - rad), (x + w - rad, y + h - rad)):
        circle(cx, cy, rad, color, alpha)


def poly(points, color, alpha=255):
    ys = [p[1] for p in points]
    y0, y1 = int(S(min(ys))), int(S(max(ys)))
    n = len(points)
    for yy in range(y0, y1 + 1):
        y = yy / SS
        nodes = []
        for i in range(n):
            x1, y1p = points[i]
            x2, y2p = points[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                nodes.append(x1 + (y - y1p) / (y2p - y1p) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(yy, S(nodes[i]), S(nodes[i + 1]), color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=255):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color, alpha)


def outline_ellipse(cx, cy, rx, ry, width, color):
    ellipse(cx, cy, rx, ry, color)
    # caller paints the interior after; this only lays the rim disc


def star(cx, cy, r, color, alpha=255):
    pts = []
    for i in range(8):
        ang = math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rad * math.cos(ang), cy - rad * math.sin(ang)))
    poly(pts, color, alpha)


def heart(cx, cy, s, color, alpha=255):
    circle(cx - s * 0.42, cy - s * 0.18, s * 0.46, color, alpha)
    circle(cx + s * 0.42, cy - s * 0.18, s * 0.46, color, alpha)
    poly([(cx - s * 0.82, cy), (cx + s * 0.82, cy), (cx, cy + s * 0.95)],
         color, alpha)


def gradient(top, bottom):
    for yy in range(H):
        t = yy / H
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        _span(yy, 0, W - 1, c)


def scene():
    # ---- warm kitchen wall + glow ----
    gradient((255, 214, 160), (250, 176, 128))
    ellipse(512, 430, 560, 470, (255, 232, 190), 120)
    ellipse(512, 430, 400, 340, (255, 240, 205), 120)

    # wall tiles (soft)
    for ty in range(0, 700, 86):
        rect(0, ty, 1024, 3, (240, 190, 140), 90)
    for tx in range(0, 1024, 128):
        rect(tx, 0, 3, 700, (240, 190, 140), 70)

    # window, top-left, morning light
    rrect(66, 60, 252, 300, 26, INK)
    rrect(78, 72, 228, 276, 20, (190, 228, 240))
    circle(150, 140, 40, (255, 224, 130))
    ellipse(250, 150, 52, 24, FLOUR, 220)
    ellipse(215, 132, 36, 20, FLOUR, 220)
    ellipse(140, 312, 58, 34, (150, 205, 150))
    ellipse(252, 320, 50, 28, (128, 190, 138))
    rect(184, 72, 10, 276, INK)
    rect(78, 202, 228, 10, INK)
    # light shaft
    poly([(90, 360), (310, 360), (560, 760), (260, 760)], (255, 240, 190), 46)

    # shelf with jars, top-right
    rect(700, 196, 300, 16, (146, 92, 58))
    rect(700, 196, 300, 6, (176, 116, 74))
    for jx, jc, jh in ((724, CORAL, 78), (792, TEAL, 96), (868, GOLD, 70),
                       (932, (168, 130, 200), 88)):
        rrect(jx, 196 - jh, 52, jh, 10, jc)
        rrect(jx + 6, 196 - jh - 14, 40, 16, 6, INK)
        ellipse(jx + 26, 196 - jh / 2, 15, 20, FLOUR, 90)
    # hanging pans / utensils
    line(730, 250, 730, 300, 7, INK)
    circle(730, 338, 40, (120, 128, 140))
    circle(730, 338, 30, (160, 168, 180))
    line(820, 250, 820, 306, 7, INK)
    ellipse(820, 344, 26, 40, CORAL)
    line(905, 250, 905, 300, 7, INK)
    circle(905, 330, 30, GOLD)
    circle(905, 330, 20, (255, 214, 140))

    # bunting across the top
    for i in range(9):
        bx = 350 + i * 76
        by = 44 + int(26 * math.sin(i / 8 * math.pi))
        col = (CORAL, TEAL, GOLD)[i % 3]
        poly([(bx, by), (bx + 56, by + 6), (bx + 28, by + 62)], col)
    line(340, 40, 1010, 58, 4, INK, 160)

    # ---- counter / table ----
    rect(0, 742, 1024, 282, (166, 104, 64))
    rect(0, 742, 1024, 26, (196, 132, 82))
    for px in range(0, 1024, 170):
        rect(px, 768, 4, 256, (140, 86, 52), 160)
    ellipse(512, 772, 430, 34, (120, 70, 40), 90)   # soft shadow pool

    # checked cloth under the robot
    poly([(210, 760), (830, 760), (900, 900), (140, 900)], (250, 238, 220))
    for i in range(7):
        x = 210 + i * 103
        poly([(x, 760), (x + 48, 760), (x + 22, 900), (x - 26, 900)],
             CORAL, 70)
    for j in range(3):
        y = 786 + j * 44
        poly([(196 - j * 16, y), (844 + j * 16, y),
              (860 + j * 16, y + 22), (180 - j * 16, y + 22)], CORAL, 70)

    # ---- flour sack, left ----
    poly([(96, 640), (210, 640), (226, 792), (80, 792)], (232, 204, 160))
    poly([(96, 640), (210, 640), (226, 792), (80, 792)], INK, 0)
    rrect(88, 622, 130, 34, 14, (214, 182, 132))
    ellipse(153, 640, 52, 16, FLOUR)
    heart(153, 716, 30, CORAL)
    ellipse(120, 800, 66, 14, FLOUR, 200)
    circle(96, 786, 10, FLOUR, 220)
    circle(214, 796, 8, FLOUR, 220)

    # rolling pin + eggs + bowl, right foreground
    line(742, 856, 952, 820, 34, (226, 178, 120))
    line(716, 862, 748, 856, 16, (176, 116, 74))
    line(946, 821, 982, 814, 16, (176, 116, 74))
    ellipse(858, 764, 86, 30, TEAL_D)
    poly([(772, 764), (944, 764), (910, 838), (806, 838)], TEAL)
    ellipse(858, 764, 72, 22, (255, 246, 226))
    circle(828, 756, 17, FLOUR)
    circle(866, 750, 19, FLOUR)
    circle(900, 758, 16, FLOUR)
    ellipse(700, 884, 26, 32, FLOUR)
    ellipse(756, 892, 24, 30, (255, 238, 214))

    # ================= THE ROBOT =================
    # feet + legs (tiny, earnest stance, one foot turned out)
    ellipse(428, 884, 58, 24, INK)
    ellipse(428, 876, 54, 22, CORAL)
    ellipse(612, 884, 58, 24, INK)
    ellipse(612, 876, 54, 22, CORAL)
    rect(446, 800, 34, 66, TEAL_D)
    rect(562, 800, 34, 66, TEAL_D)

    # body: round teal belly with cream apron
    ellipse(520, 690, 178, 168, INK)
    ellipse(520, 686, 168, 158, TEAL)
    ellipse(520, 716, 128, 122, CREAM)                    # apron
    poly([(452, 612), (588, 612), (560, 560), (480, 560)], CREAM)
    heart(520, 724, 40, CORAL)
    # apron pocket with a tiny spoon
    rrect(566, 752, 62, 52, 10, (250, 226, 196))
    line(604, 758, 622, 716, 9, (150, 158, 170))
    ellipse(626, 708, 13, 18, (190, 198, 210))
    # belly gauge + buttons
    circle(520, 664, 25, INK)
    circle(520, 664, 19, (255, 246, 226))
    line(520, 664, 532, 652, 6, CORAL)
    circle(520, 664, 5, INK)
    circle(452, 668, 9, GOLD)
    circle(588, 668, 9, GOLD)

    # arms raised, hoisting the loaf (drawn before loaf, hands after)
    line(366, 636, 302, 366, 46, TEAL_D)
    line(366, 636, 302, 366, 35, TEAL)
    line(674, 636, 740, 354, 46, TEAL_D)
    line(674, 636, 740, 354, 35, TEAL)
    # shoulder rivets
    circle(372, 640, 26, GOLD)
    circle(668, 640, 26, GOLD)
    circle(372, 640, 11, INK)
    circle(668, 640, 11, INK)

    # neck + head
    rect(488, 574, 64, 40, TEAL_D)
    ellipse(520, 470, 196, 160, INK)
    ellipse(520, 464, 186, 150, (255, 238, 214))
    # ears: round dials
    circle(330, 478, 40, INK)
    circle(330, 478, 32, GOLD)
    circle(330, 478, 14, CORAL)
    circle(710, 478, 40, INK)
    circle(710, 478, 32, GOLD)
    circle(710, 478, 14, CORAL)
    # face screen
    ellipse(520, 478, 148, 112, (52, 58, 84))
    ellipse(520, 470, 148, 112, (66, 74, 104), 160)
    # eyes: huge, shining, looking up at the loaf with pride
    for ex in (462, 578):
        ellipse(ex, 466, 34, 44, FLOUR)
        ellipse(ex + 6, 452, 19, 26, INK)
        circle(ex + 12, 440, 8, FLOUR)
    # proud raised brows
    line(426, 420, 494, 408, 11, FLOUR)
    line(546, 408, 614, 420, 11, FLOUR)
    # open delighted mouth
    ellipse(520, 546, 42, 24, INK)
    ellipse(520, 556, 26, 13, CORAL)
    # blush + a tiny glowing nose dot between the eyes
    ellipse(404, 532, 30, 17, (255, 150, 140), 190)
    ellipse(636, 532, 30, 17, (255, 150, 140), 190)
    circle(520, 508, 9, GOLD)
    circle(517, 505, 3, FLOUR)

    # chef hat, tilted, with flour on top
    poly([(404, 342), (636, 310), (624, 398), (416, 414)], INK)
    poly([(414, 346), (626, 316), (616, 390), (424, 404)], FLOUR)
    circle(452, 314, 58, FLOUR)
    circle(540, 284, 68, FLOUR)
    circle(622, 310, 52, FLOUR)
    circle(452, 272, 62, (240, 232, 218), 0)
    ellipse(540, 250, 40, 16, (255, 255, 255))
    line(470, 372, 470, 398, 7, (226, 214, 196))
    line(540, 362, 540, 390, 7, (226, 214, 196))
    line(600, 354, 600, 378, 7, (226, 214, 196))
    # antenna poking through the hat, star tip
    line(648, 342, 706, 262, 10, TEAL_D)
    star(714, 248, 28, GOLD)
    circle(714, 248, 9, CORAL)

    # flour dust all over the robot
    for fx, fy, fr in ((430, 330, 26), (612, 380, 20), (386, 560, 22),
                       (648, 596, 26), (470, 790, 24), (596, 806, 18),
                       (520, 300, 16), (352, 700, 18), (688, 720, 20)):
        ellipse(fx, fy, fr, fr * 0.55, FLOUR, 205)
    for fx, fy in ((452, 470), (600, 452), (500, 640), (560, 760),
                   (420, 740), (640, 660), (380, 620), (660, 540)):
        circle(fx, fy, 7, FLOUR, 230)

    # ================= THE LOPSIDED LOAF =================
    # held high, tilted: left cheek ballooned, right side pinched
    ellipse(516, 214, 288, 120, INK)                       # rim
    ellipse(428, 204, 218, 120, BREAD)                     # huge left cheek
    ellipse(664, 228, 136, 92, BREAD)                      # small right end
    ellipse(428, 178, 192, 88, (232, 164, 84))             # golden top
    ellipse(664, 206, 110, 64, (232, 164, 84))
    ellipse(362, 150, 118, 46, BREAD_L, 200)               # highlight
    ellipse(636, 186, 62, 28, BREAD_L, 170)
    # scoring slashes, following the tilt
    for sx, sy, ln in ((292, 168, 84), (416, 146, 96), (540, 160, 80),
                       (650, 192, 58)):
        line(sx, sy, sx + ln, sy + 26, 16, (255, 240, 208))
        line(sx, sy + 11, sx + ln, sy + 37, 8, BREAD_D, 150)
    # flour dusting on the crust
    for fx, fy, fr in ((380, 122, 40), (536, 114, 32), (676, 164, 24),
                       (272, 206, 26), (596, 262, 30)):
        ellipse(fx, fy, fr, fr * 0.42, FLOUR, 150)
    # a heroic crumb + crack on the pinched end
    line(744, 216, 776, 244, 8, BREAD_D)
    line(776, 244, 762, 272, 8, BREAD_D)
    circle(796, 292, 12, BREAD)
    circle(816, 316, 8, BREAD_L)

    # hands gripping the loaf underside (mitts)
    for hx, hy in ((302, 358), (742, 346)):
        circle(hx, hy, 42, INK)
        circle(hx, hy, 34, CORAL)
        ellipse(hx - 30, hy + 18, 20, 15, CORAL)
        line(hx - 20, hy - 26, hx - 14, hy + 6, 7, (214, 84, 66))
        line(hx + 4, hy - 32, hx + 8, hy + 2, 7, (214, 84, 66))
        ellipse(hx, hy - 30, 24, 12, FLOUR, 200)

    # steam curls of triumph
    for sx, sy in ((330, 96), (520, 70), (700, 104)):
        for i in range(26):
            t = i / 25
            x = sx + 26 * math.sin(t * 5.2)
            y = sy - t * 64
            circle(x, y, 9 - t * 4, FLOUR, int(190 - t * 130))

    # sparkles + flour motes in the air
    for sx, sy, sr in ((176, 452, 26), (862, 440, 30), (916, 596, 22),
                       (128, 580, 20), (806, 150, 20), (238, 150, 18)):
        star(sx, sy, sr, (255, 224, 130))
    for fx, fy in ((250, 500), (790, 560), (180, 700), (880, 700),
                   (420, 120), (640, 90), (300, 640), (740, 640)):
        circle(fx, fy, 6, FLOUR, 210)

    # flour footprints + spill on the cloth
    ellipse(400, 928, 44, 13, FLOUR, 190)
    ellipse(640, 936, 50, 14, FLOUR, 190)
    ellipse(520, 958, 90, 16, FLOUR, 150)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = r0 + W * 3
        base = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            o = base + 3 * x
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] +
                          buf[i1 + 4]) >> 2
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] +
                          buf[i1 + 5]) >> 2
    return bytes(out)


def write_png(path, rgb):
    raw = bytearray()
    stride = 1024 * 3
    for y in range(1024):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    scene()
    rgb = downsample()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", rgb)
    print(f"wrote /output/entry.png ({size} bytes)")


if __name__ == "__main__":
    main()
