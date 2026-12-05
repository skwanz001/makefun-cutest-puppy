#!/usr/bin/env python3
"""Draw the Cutest Puppy - make.fun bounty u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.

Pure Python 3.13 standard library only (math, os, struct, zlib).
Draws ONE cute puppy procedurally (shapes, pixels, gradients - no copied
artwork, no network) to /output/entry.png, max 1024x1024, under 1 MiB.

Concept (brainstorming call): a giant close-up of a golden puppy's face
filling the frame - head tilted, ONE ear flopped right over the forehead
(asymmetry = instant charm), huge glossy eyes with double catchlights,
wet nose, tongue peeking out, coral bandana with white dots, tiny paws at
the bottom edge, warm peach background with floating hearts and faint paw
prints. First-glance "aww" beats detail: the face is huge, the eyes are
huge, the palette is warm cream / gold / coral.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- canvas
# RGB buffer, row-major. All drawing blends onto it.
buf = bytearray(W * H * 3)


def _row_span(y, x0, x1, r, g, b):
    """Fill integer pixels [ceil(x0), floor(x1)] of row y solid, with
    fractional-coverage anti-aliasing on the two edge pixels."""
    if y < 0 or y >= H:
        return
    lo = math.ceil(x0)
    hi = math.floor(x1)
    base = y * W * 3
    if lo > hi:
        # Sub-pixel thin span: one pixel, partial coverage.
        px = lo
        if 0 <= px < W:
            cov = x1 - x0
            if cov > 0:
                i = base + px * 3
                _blend_px(i, r, g, b, cov)
        return
    if lo < 0:
        lo = 0
    if hi >= W:
        hi = W - 1
    # Left edge pixel (partial coverage when x0 is fractional).
    if lo - 1 >= 0 and x0 > lo - 1:
        cov = lo - x0
        if 0 < cov < 1:
            _blend_px(base + (lo - 1) * 3, r, g, b, cov)
    # Right edge pixel.
    if hi + 1 < W and x1 < hi + 1:
        cov = x1 - hi
        if 0 < cov < 1:
            _blend_px(base + (hi + 1) * 3, r, g, b, cov)
    # Solid interior: fast C-level slice fill.
    if hi >= lo:
        i0 = base + lo * 3
        buf[i0:(base + (hi + 1) * 3)] = bytes((r, g, b)) * (hi - lo + 1)


def _blend_px(i, r, g, b, a):
    """Blend one pixel at byte offset i with coverage/alpha a (0..1)."""
    if a >= 1.0:
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b
    elif a > 0.0:
        ia = 1.0 - a
        buf[i] = int(r * a + buf[i] * ia + 0.5)
        buf[i + 1] = int(g * a + buf[i + 1] * ia + 0.5)
        buf[i + 2] = int(b * a + buf[i + 2] * ia + 0.5)


def ellipse(cx, cy, rx, ry, col, alpha=1.0):
    """Anti-aliased filled ellipse. col is (r, g, b)."""
    r, g, b = col
    y0 = max(0, int(math.floor(cy - ry)))
    y1 = min(H - 1, int(math.ceil(cy + ry)))
    for y in range(y0, y1 + 1):
        dy = (y + 0.5 - cy) / ry
        if dy <= -1.0 or dy >= 1.0:
            continue
        dx = rx * math.sqrt(1.0 - dy * dy)
        _span_alpha(y, cx - dx, cx + dx, r, g, b, alpha)


def _span_alpha(y, x0, x1, r, g, b, alpha):
    """Row span with an extra uniform alpha on top of edge coverage."""
    if alpha >= 1.0:
        _row_span(y, x0, x1, r, g, b)
        return
    if alpha <= 0.0:
        return
    if y < 0 or y >= H:
        return
    lo = math.ceil(x0)
    hi = math.floor(x1)
    base = y * W * 3
    if lo > hi:
        px = lo
        if 0 <= px < W:
            _blend_px(base + px * 3, r, g, b, (x1 - x0) * alpha)
        return
    if lo - 1 >= 0 and x0 > lo - 1:
        _blend_px(base + (lo - 1) * 3, r, g, b, (lo - x0) * alpha)
    if hi + 1 < W and x1 < hi + 1:
        _blend_px(base + (hi + 1) * 3, r, g, b, (x1 - hi) * alpha)
    lo = max(lo, 0)
    hi = min(hi, W - 1)
    for px in range(lo, hi + 1):
        _blend_px(base + px * 3, r, g, b, alpha)


def circle(cx, cy, rad, col, alpha=1.0):
    ellipse(cx, cy, rad, rad, col, alpha)


def poly(pts, col, alpha=1.0):
    """Anti-aliased filled polygon (scanline, fractional edge coverage)."""
    r, g, b = col
    ys = [p[1] for p in pts]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(H - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for k in range(n):
            x1, y1p = pts[k]
            x2, y2p = pts[(k + 1) % n]
            if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                xs.append(x1 + (yc - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            _span_alpha(y, xs[j], xs[j + 1], r, g, b, alpha)


def rot_ellipse_pts(cx, cy, rx, ry, deg, n=48):
    """Outline points of a rotated ellipse (for floppy ears)."""
    th = math.radians(deg)
    ct, st = math.cos(th), math.sin(th)
    pts = []
    for k in range(n):
        a = 2.0 * math.pi * k / n
        x = rx * math.cos(a)
        y = ry * math.sin(a)
        pts.append((cx + x * ct - y * st, cy + x * st + y * ct))
    return pts


def line(x1, y1, x2, y2, w, col, alpha=1.0):
    """Thick line segment, drawn as a thin polygon."""
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy)
    if ln == 0:
        return
    nx, ny = -dy / ln * w / 2.0, dx / ln * w / 2.0
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], col, alpha)


def polyline(pts, w, col, alpha=1.0):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], w, col, alpha)


def vgrad(top, bottom):
    """Vertical gradient background, C-fast per-row slice fills."""
    for y in range(H):
        t = y / (H - 1)
        r = int(top[0] + (bottom[0] - top[0]) * t + 0.5)
        g = int(top[1] + (bottom[1] - top[1]) * t + 0.5)
        b = int(top[2] + (bottom[2] - top[2]) * t + 0.5)
        buf[y * W * 3:(y + 1) * W * 3] = bytes((r, g, b)) * W


# ---------------------------------------------------------------- PNG out
def write_png(path):
    """Minimal PNG encoder: 8-bit RGB, filter 0, zlib. Stdlib only."""
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------- palette (warm)
CREAM = (255, 247, 234)
PEACH = (255, 221, 178)
GLOW = (255, 237, 203)
FUR = (242, 178, 107)       # golden puppy fur
FUR_DARK = (201, 123, 61)    # floppy ears
FUR_DEEP = (168, 100, 40)    # outlines / brows
FUR_LIGHT = (247, 200, 135)  # forehead highlight
MUZZLE = (251, 227, 192)
NOSE = (90, 46, 34)
DARK = (58, 35, 18)          # eyes
PUPIL = (18, 9, 3)
TONGUE = (247, 143, 167)
TONGUE_DARK = (224, 106, 132)
BLUSH = (244, 154, 168)
CORAL = (228, 87, 75)        # bandana
CORAL_DARK = (199, 67, 56)
HEART = (242, 112, 126)
GOLD = (255, 209, 102)       # sparkles
WHITE = (255, 255, 255)


def heart(cx, cy, s, col, alpha=1.0):
    """Little heart: two circles + a downward triangle."""
    circle(cx - s * 0.32, cy - s * 0.18, s * 0.36, col, alpha)
    circle(cx + s * 0.32, cy - s * 0.18, s * 0.36, col, alpha)
    poly([(cx - s * 0.62, cy - s * 0.05), (cx + s * 0.62, cy - s * 0.05),
          (cx, cy + s * 0.75)], col, alpha)


def paw_print(cx, cy, s, col, alpha=1.0):
    """Faint paw print: one big pad + three toe beans."""
    ellipse(cx, cy + s * 0.28, s * 0.52, s * 0.38, col, alpha)
    for dx in (-s * 0.42, 0.0, s * 0.42):
        circle(cx + dx, cy - s * 0.28, s * 0.20, col, alpha)


def sparkle(cx, cy, s, col, alpha=1.0):
    """Four-point star."""
    p = 0.28
    poly([(cx, cy - s), (cx + s * p, cy - s * p), (cx + s, cy),
          (cx + s * p, cy + s * p), (cx, cy + s), (cx - s * p, cy + s * p),
          (cx - s, cy), (cx - s * p, cy - s * p)], col, alpha)


def draw_background():
    vgrad(CREAM, PEACH)
    # Soft sun glow behind the puppy: layered low-alpha ellipses.
    for rad, a in ((560, 0.10), (470, 0.10), (380, 0.10),
                   (290, 0.10), (200, 0.10), (120, 0.10)):
        ellipse(512, 480, rad, rad * 0.92, GLOW, a)
    # Faint paw prints in the corners.
    paw_print(120, 170, 52, FUR_DARK, 0.16)
    paw_print(905, 150, 44, FUR_DARK, 0.16)
    paw_print(890, 890, 48, FUR_DARK, 0.14)
    paw_print(135, 880, 44, FUR_DARK, 0.14)
    # Floating hearts + sparkles.
    heart(158, 330, 34, HEART, 0.92)
    heart(872, 430, 28, HEART, 0.92)
    heart(838, 190, 22, HEART, 0.9)
    heart(212, 700, 20, HEART, 0.85)
    sparkle(300, 170, 16, GOLD, 0.95)
    sparkle(745, 130, 13, GOLD, 0.95)
    sparkle(858, 650, 15, GOLD, 0.9)
    sparkle(168, 620, 12, GOLD, 0.9)
    # Soft ground shadow under the puppy.
    ellipse(512, 956, 330, 42, (138, 90, 46), 0.16)

def draw_puppy():
    # ---- bandana (tucked right under the chin, behind the paws) ----
    poly([(330, 790), (694, 790), (512, 962)], CORAL_DARK)
    poly([(344, 804), (680, 804), (512, 946)], CORAL)
    for dx, dy in ((-80, 40), (0, 58), (80, 40), (-40, 92), (40, 92)):
        circle(512 + dx, 804 + dy, 12, WHITE, 0.85)
    circle(512, 798, 25, CORAL_DARK)
    circle(512, 798, 18, CORAL)

    # ---- head outline + face ----
    ellipse(512, 480, 305, 275, FUR_DEEP)
    ellipse(512, 480, 293, 263, FUR)

    # ---- left ear: hanging down, slightly out ----
    poly(rot_ellipse_pts(262, 432, 96, 192, 26), FUR_DEEP)
    poly(rot_ellipse_pts(268, 436, 84, 178, 26), FUR_DARK)
    poly(rot_ellipse_pts(276, 452, 52, 126, 26), (232, 160, 92))

    # ---- right ear: ONE ear up - half-perky, rounded tip (asymmetry!) ----
    # Outline, then ear, then inner ear, as a wide rounded triangle.
    poly([(632, 318), (782, 272), (742, 148), (688, 146)], FUR_DEEP)
    poly([(644, 306), (768, 266), (734, 164), (694, 162)], FUR_DARK)
    circle(714, 168, 30, FUR_DARK)
    poly([(660, 288), (742, 258), (716, 186), (694, 188)], (232, 160, 92))
    circle(712, 192, 20, (232, 160, 92))

    # ---- forehead tuft + soft shading ----
    poly([(455, 255), (480, 210), (500, 250)], FUR_LIGHT)
    poly([(500, 250), (525, 208), (545, 252)], FUR_LIGHT)
    ellipse(512, 330, 150, 68, FUR_LIGHT, 0.35)
    ellipse(352, 606, 92, 58, FUR_DARK, 0.30)
    ellipse(672, 606, 92, 58, FUR_DARK, 0.30)

    # ---- eyebrows: raised, hopeful ----
    polyline([(352, 362), (392, 344), (432, 352)], 11, FUR_DEEP)
    polyline([(592, 352), (632, 344), (672, 362)], 11, FUR_DEEP)

    # ---- eyes: huge, glossy, looking slightly up ----
    for ex in (395, 629):
        circle(ex, 445, 62, (74, 44, 20))
        circle(ex, 445, 56, DARK)
        circle(ex, 452, 30, PUPIL)
        circle(ex - 18, 425, 16, WHITE)
        circle(ex + 20, 468, 7, WHITE, 0.9)

    # ---- muzzle ----
    ellipse(512, 645, 172, 108, FUR_DARK)
    ellipse(512, 645, 162, 98, MUZZLE)
    ellipse(392, 652, 44, 26, BLUSH, 0.6)
    ellipse(632, 652, 44, 26, BLUSH, 0.6)

    # ---- nose: wet, with a gloss highlight ----
    ellipse(512, 596, 48, 30, NOSE)
    poly([(470, 590), (554, 590), (512, 636)], NOSE)
    ellipse(494, 584, 16, 9, WHITE, 0.85)
    ellipse(484, 606, 5, 8, (58, 26, 16), 0.8)
    ellipse(540, 606, 5, 8, (58, 26, 16), 0.8)

    # ---- mouth: little "w" smile ----
    line(512, 640, 512, 668, 6, NOSE)
    polyline([(512, 668), (482, 692), (452, 672)], 7, NOSE)
    polyline([(512, 668), (542, 692), (572, 672)], 7, NOSE)

    # ---- tongue peeking out ----
    ellipse(512, 718, 52, 58, TONGUE_DARK)
    ellipse(512, 718, 44, 50, TONGUE)
    line(512, 690, 512, 738, 5, TONGUE_DARK)

    # ---- front paws peeking over the bottom edge ----
    for px in (395, 629):
        ellipse(px, 958, 104, 64, FUR_DARK)
        ellipse(px, 958, 94, 54, MUZZLE)
        line(px - 30, 928, px - 30, 972, 5, (201, 138, 75))
        line(px + 30, 928, px + 30, 972, 5, (201, 138, 75))

    # ---- a few fur strokes for texture ----
    for x1, y1, x2, y2 in ((300, 300, 318, 322), (330, 262, 344, 284),
                           (240, 560, 262, 566)):
        line(x1, y1, x2, y2, 5, FUR_DARK, 0.55)


def main():
    draw_background()
    draw_puppy()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png")
    print("wrote /output/entry.png: %d bytes, %dx%d" % (size, W, H))


if __name__ == "__main__":
    main()
