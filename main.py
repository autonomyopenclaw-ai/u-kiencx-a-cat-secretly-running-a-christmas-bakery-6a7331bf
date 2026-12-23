#!/usr/bin/env python3
"""Entry program for make.fun's "A Cat Secretly Running a Christmas Bakery: Picture Contest".

Writes one original 1024x1024 PNG picture of a cat secretly running a Christmas
bakery to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), using only
the Python standard library (zlib, struct) -- no third-party packages needed.

The scene: a ginger cat caught mid-bake behind a flour-dusted counter, one paw
on a rolling pin and the other on the oven door, a lopsided baker's hat on its
head, wide "caught in the act" eyes. Around it a cozy holiday bakery at night --
a snowy moonlit window, string lights, shelves of mince pies and gingerbread men,
a wreath, and a little hanging sign that gives the secret away.

Local run: python3 main.py
"""

import math
import os
import random
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024


def put(px, x, y, rgba):
    """Set pixel at (x, y) to rgba tuple, clipped to the canvas."""
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        idx = (y * WIDTH + x) * 4
        px[idx] = rgba[0]
        px[idx + 1] = rgba[1]
        px[idx + 2] = rgba[2]
        px[idx + 3] = 255


def blend(px, x, y, rgba, a):
    """Alpha-blend rgba over the pixel at (x, y) with coverage a in [0, 1]."""
    if 0 <= x < WIDTH and 0 <= y < HEIGHT and a > 0:
        idx = (y * WIDTH + x) * 4
        ia = 1.0 - a
        px[idx] = int(px[idx] * ia + rgba[0] * a)
        px[idx + 1] = int(px[idx + 1] * ia + rgba[1] * a)
        px[idx + 2] = int(px[idx + 2] * ia + rgba[2] * a)
        px[idx + 3] = 255


def fill_rect(px, x0, y0, w, h, rgba):
    for yy in range(max(0, y0), min(HEIGHT, y0 + h)):
        for xx in range(max(0, x0), min(WIDTH, x0 + w)):
            put(px, xx, yy, rgba)


def fill_ellipse(px, cx, cy, rx, ry, rgba, soft=False):
    """Filled ellipse; soft=True feathers the edge for a painted feel."""
    y0 = max(0, cy - ry - 1)
    y1 = min(HEIGHT, cy + ry + 2)
    x0 = max(0, cx - rx - 1)
    x1 = min(WIDTH, cx + rx + 2)
    for yy in range(y0, y1):
        dy = (yy - cy) / ry
        for xx in range(x0, x1):
            dx = (xx - cx) / rx
            d = dx * dx + dy * dy
            if d <= 1.0:
                if soft and d > 0.82:
                    blend(px, xx, yy, rgba, (1.0 - d) / 0.18)
                else:
                    put(px, xx, yy, rgba)


def fill_circle(px, cx, cy, r, rgba, soft=False):
    fill_ellipse(px, cx, cy, r, r, rgba, soft)


def thick_line(px, x0, y0, x1, y1, radius, rgba):
    """A rounded thick line, used for the tail and the rolling pin."""
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(steps + 1):
        t = i / steps
        cx = int(round(x0 + (x1 - x0) * t))
        cy = int(round(y0 + (y1 - y0) * t))
        fill_circle(px, cx, cy, radius, rgba)


def draw_cat(px):
    """A ginger cat caught mid-bake, wearing a tiny baker's hat."""
    body = (219, 138, 66)       # warm ginger orange
    body_dark = (176, 100, 44)
    belly = (247, 224, 190)
    cream = (250, 250, 245)
    ink = (36, 28, 30)

    # --- body: a rounded loaf leaning over the counter ---
    fill_ellipse(px, 512, 668, 208, 158, body, soft=True)
    fill_ellipse(px, 512, 700, 150, 108, belly, soft=True)
    # belly fur tufts
    for tx in range(400, 625, 18):
        fill_circle(px, tx, 640 + (tx % 24) // 3, 10, belly)

    # --- head ---
    fill_circle(px, 512, 452, 138, body, soft=True)
    # cheeks
    fill_circle(px, 432, 500, 62, body)
    fill_circle(px, 592, 500, 62, body)
    # ears: big triangles via stacked ellipses, pink inner
    fill_ellipse(px, 424, 344, 52, 82, body, soft=True)
    fill_ellipse(px, 600, 344, 52, 82, body, soft=True)
    fill_ellipse(px, 428, 352, 24, 46, (232, 158, 150))
    fill_ellipse(px, 596, 352, 24, 46, (232, 158, 150))

    # --- face: wide startled eyes (caught in the act) ---
    fill_circle(px, 466, 436, 30, cream)
    fill_circle(px, 558, 436, 30, cream)
    fill_circle(px, 468, 440, 15, (120, 205, 120))  # green iris
    fill_circle(px, 556, 440, 15, (120, 205, 120))
    fill_circle(px, 468, 441, 7, ink)               # pupil
    fill_circle(px, 556, 441, 7, ink)
    fill_circle(px, 462, 431, 5, cream)             # catchlight
    fill_circle(px, 552, 431, 5, cream)
    # nose + mouth
    fill_ellipse(px, 512, 470, 12, 9, (236, 140, 128))
    for k in (-14, 14):
        thick_line(px, 512, 480, 512 + k, 492, 2, body_dark)
    # whiskers
    for wy in (462, 476, 490):
        thick_line(px, 452, wy, 356, wy - 12, 2, (70, 54, 48))
        thick_line(px, 572, wy, 668, wy - 12, 2, (70, 54, 48))
    # stripes on the forehead
    for sx, off in ((-40, 0), (0, 8), (40, 0)):
        thick_line(px, 512 + sx, 360 + off, 512 + sx // 2, 408, 7, body_dark)

    # --- lopsided baker's hat ---
    fill_ellipse(px, 512, 316, 84, 26, cream)            # brim
    fill_ellipse(px, 512, 270, 62, 56, cream)            # puff
    fill_circle(px, 560, 246, 34, cream)                 # flopped tip

    # --- front paws on the counter; one grips a rolling pin ---
    fill_ellipse(px, 452, 566, 40, 30, body, soft=True)
    fill_ellipse(px, 452, 566, 40, 30, body)
    fill_ellipse(px, 588, 566, 40, 30, body)

    # --- tail: a warm question-mark hook off the lower right, clear of the wreath ---
    thick_line(px, 690, 690, 812, 672, 22, body)   # sweeps right along the counter
    thick_line(px, 812, 672, 846, 606, 22, body)    # rises to the right
    thick_line(px, 846, 606, 800, 580, 20, body)    # hooks back in
    fill_circle(px, 800, 580, 20, body)
    # tail tip lighter fur
    fill_circle(px, 800, 580, 10, body_dark)


def draw_bakery(px):
    """A cozy Christmas bakery at night: walls, window, shelf, oven, counter."""
    rng = random.Random(7)

    # --- back wall: warm baked gradient with a faint glow from the oven ---
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(104 + 24 * t)
        g = int(58 + 12 * t)
        b = int(52 + 14 * t)
        fill_rect_row = (r, g, b, 255)
        for x in range(WIDTH):
            put(px, x, y, fill_rect_row)
    # warm glow spilling from the oven mouth (soft, contained)
    for radius, a in ((150, 0.05), (100, 0.07), (60, 0.10)):
        for yy in range(660 - radius, 660 + radius + 1):
            for xx in range(220 - radius, 220 + radius + 1):
                d = math.hypot(xx - 220, yy - 650)
                if d < radius:
                    blend(px, xx, yy, (255, 176, 84), a * (1 - d / radius) ** 1.5)

    # --- snowy moonlit window, upper left ---
    fill_rect(px, 96, 96, 340, 286, (120, 160, 210))
    for wy in range(96, 382):
        t = (wy - 96) / 286.0
        col = (int(96 + 60 * t), int(140 + 70 * t), int(200 + 40 * t))
        for wx in range(96, 436):
            put(px, wx, wy, col)
    # moon
    fill_circle(px, 372, 156, 34, (250, 246, 214))
    fill_circle(px, 372, 156, 34, (250, 246, 214))
    fill_circle(px, 360, 148, 10, (240, 236, 200))
    fill_circle(px, 382, 168, 7, (240, 236, 200))
    # snowflakes
    for _ in range(70):
        sx = 112 + rng.randint(0, 300)
        sy = 112 + rng.randint(0, 250)
        put(px, sx, sy, (255, 255, 255))
        put(px, sx + 1, sy, (235, 244, 255))
    # window frame + mullions
    frame = (120, 74, 44)
    fill_rect(px, 96, 96, 340, 20, frame)
    fill_rect(px, 96, 362, 340, 20, frame)
    fill_rect(px, 96, 96, 20, 286, frame)
    fill_rect(px, 416, 96, 20, 286, frame)
    fill_rect(px, 246, 96, 16, 286, frame)
    fill_rect(px, 96, 220, 340, 14, frame)

    # --- holly garland across the top of the window frame ---
    for gx in range(110, 426, 26):
        gy = 92 + int(6 * math.sin(gx * 0.15))
        fill_circle(px, gx, gy, 8, (34, 104, 58))       # leaf cluster
        fill_circle(px, gx + 6, gy - 4, 6, (44, 122, 66))
        if gx % 52 == 6:
            fill_circle(px, gx + 10, gy, 4, (198, 44, 44))  # berries
    # --- snow resting on the window sill ---
    for sx in range(88, 444, 4):
        sj = int(6 * math.sin(sx * 0.2) + 4)
        fill_rect(px, sx, 382, 4, sj, (244, 248, 255))

    # --- string lights along the top ---
    light_colors = [(255, 74, 74), (255, 198, 64), (86, 214, 130)]
    for i, x in enumerate(range(36, WIDTH - 30, 44)):
        y = 26 + int(16 * math.sin(i * 0.9))
        # wire
        if i > 0:
            px_prev = 36 + (i - 1) * 44
            y_prev = 26 + int(16 * math.sin((i - 1) * 0.9))
            thick_line(px, px_prev, y_prev, x, y, 1, (60, 44, 40))
        glow_col = light_colors[i % 3]
        for radius, a in ((16, 0.10), (11, 0.16), (8, 0.30)):
            blend(px, x, y, glow_col, a)
        fill_circle(px, x, y, 7, glow_col)

    # --- upper-right shelf: gingerbread men ---
    fill_rect(px, 600, 250, 380, 16, (120, 74, 44))
    for sx in (650, 726, 802, 878, 946):
        gb = (156, 96, 44)
        fill_circle(px, sx, 206, 16, gb)              # head
        fill_rect(px, sx - 9, 210, 18, 16, gb)        # body
        fill_rect(px, sx - 20, 212, 40, 7, gb)        # arms
        fill_rect(px, sx - 8, 224, 6, 12, gb)         # legs
        fill_rect(px, sx + 2, 224, 6, 12, gb)
        put(px, sx - 6, 202, (255, 246, 222))         # eyes
        put(px, sx + 6, 202, (255, 246, 222))
        for k in range(-4, 5, 2):
            put(px, sx + k, 210, (255, 246, 222))     # icing smile

    # --- upper-right shelf: mince pies ---
    fill_rect(px, 600, 330, 380, 16, (120, 74, 44))
    for sx in (652, 726, 800, 874, 944):
        fill_circle(px, sx, 308, 24, (200, 132, 64))
        fill_circle(px, sx, 300, 14, (168, 98, 44))
        for k in range(-8, 9, 6):
            put(px, sx + k, 298, (250, 220, 170))     # pastry stars

    # --- the oven: stone frame with a warm arch of firelight ---
    fill_rect(px, 74, 452, 290, 332, (78, 48, 38))
    # arched opening filled with glow
    for yy in range(540, 760):
        for xx in range(120, 320):
            dx = (xx - 220) / 96.0
            dy = (yy - 616) / 190.0
            if yy >= 560 and dx * dx + dy * dy <= 1.0:
                t = (yy - 560) / 200.0
                col = (255, int(150 + 70 * (1 - t)), int(60 + 30 * (1 - t)))
                put(px, xx, yy, col)
    # embers / flame flickers
    for i in range(0, 150, 10):
        fx = 150 + (i * 7) % 150
        fy = 720 - (i % 40)
        fill_circle(px, fx, fy, 7, (255, 232, 128))
    # oven chimney
    fill_rect(px, 188, 396, 64, 68, (62, 40, 34))
    # oven mouth rim (brick)
    for bx in range(120, 320, 26):
        fill_rect(px, bx, 556, 22, 10, (150, 90, 66))
    # oven door ajar (the cat left it open)
    thick_line(px, 320, 560, 356, 700, 10, (52, 34, 30))

    # --- counter: flour-dusted wooden top ---
    fill_rect(px, 0, 756, WIDTH, 46, (126, 82, 52))
    for x in range(0, WIDTH, 92):
        fill_rect(px, x, 756, 4, 46, (104, 66, 42))
    for _ in range(280):
        fx = rng.randint(0, WIDTH - 1)
        fy = 758 + rng.randint(0, 40)
        put(px, fx, fy, (236, 234, 226))

    # --- trays of bakes on the counter ---
    for tx in (96, 380, 700, 908):
        fill_rect(px, tx, 716, 118, 42, (206, 164, 112))
        for bx in range(tx + 14, tx + 104, 26):
            fill_circle(px, bx, 712, 11, (196, 126, 56))
            put(px, bx, 707, (255, 242, 206))

    # --- wreath on the right wall (kept clear of the tail) ---
    wreath_cx, wreath_cy = 830, 470
    fill_circle(px, wreath_cx, wreath_cy, 74, (28, 92, 46))
    fill_circle(px, wreath_cx, wreath_cy, 58, (96, 52, 48))
    for i in range(0, 16):
        ang = 2 * math.pi * i / 16
        hx = int(wreath_cx + 66 * math.cos(ang))
        hy = int(wreath_cy + 66 * math.sin(ang))
        fill_circle(px, hx, hy, 7, (198, 44, 44))
        # little holly leaves
        lx = int(wreath_cx + 44 * math.cos(ang))
        ly = int(wreath_cy + 44 * math.sin(ang))
        fill_circle(px, lx, ly, 6, (46, 122, 66))
    fill_rect(px, wreath_cx - 18, wreath_cy + 66, 36, 16, (198, 44, 44))  # bow
    fill_rect(px, wreath_cx - 4, wreath_cy + 60, 8, 10, (160, 30, 30))


def draw_rolling_pin(px):
    """The rolling pin the cat's paw rests on, on the counter top."""
    fill_rect(px, 560, 742, 150, 20, (206, 150, 92))
    fill_rect(px, 560, 742, 150, 6, (230, 178, 120))
    fill_rect(px, 536, 746, 26, 12, (168, 110, 66))
    fill_rect(px, 708, 746, 26, 12, (168, 110, 66))


def draw_sign(px):
    """A little hanging sign by the oven that gives the secret away."""
    sx0, sy0, sw, sh = 138, 792, 168, 58
    fill_rect(px, sx0, sy0, sw, sh, (224, 200, 162))
    fill_rect(px, sx0, sy0, sw, 8, (150, 120, 90))     # top rail
    fill_rect(px, sx0, sy0 + sh - 6, sw, 6, (150, 120, 90))
    # hanging strings
    thick_line(px, sx0 + 22, sy0, 200, 540, 2, (60, 44, 38))
    thick_line(px, sx0 + sw - 22, sy0, 320, 540, 2, (60, 44, 38))
    # legible block-lettered "CLOSED" ... with a paw print signing it
    ink = (70, 56, 48)
    words_y = sy0 + 16
    cap_h = 14
    # 7-segment-ish block glyphs for C L O S E D
    glyphs = {
        'C': [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 3), (2, 0), (2, 3)],
        'L': [(0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3)],
        'O': [(0, 0), (0, 1), (0, 2), (0, 3), (2, 0), (2, 1), (2, 2), (2, 3),
              (1, 0), (1, 3)],
        'S': [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (2, 3), (1, 3), (0, 3),
              (0, 2), (1, 2), (1, 0), (2, 0)],
        'E': [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (2, 0), (1, 2), (2, 2),
              (1, 3), (2, 3)],
        'D': [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (2, 0), (1, 3), (2, 3),
              (2, 1), (2, 2)],
    }
    gw = 12  # glyph width step
    gx0 = sx0 + 12
    for ci, ch in enumerate('CLOSED'):
        for (ux, uy) in glyphs[ch]:
            fill_rect(px, gx0 + ci * (gw + 6) + ux * 4,
                      words_y + uy * 4, 4, 4, ink)
    # a little paw print signing the bottom-right of the sign
    pcx, pcy = sx0 + sw - 26, sy0 + sh - 12
    fill_circle(px, pcx, pcy, 8, (176, 100, 64))
    for ddx, ddy in ((-8, -10), (0, -12), (8, -10), (10, 6)):
        fill_circle(px, pcx + ddx, pcy + ddy, 3, (176, 100, 64))


def draw_extras(px):
    """Final pass of story details: a cookie plate and milk for the cat, warm
    rim-light from the oven on its fur, and a cheeky to-do note on the wall."""
    rng = random.Random(23)

    # --- plate of cookies + a mug of milk set on the counter for the "staff" ---
    fill_ellipse(px, 852, 736, 66, 18, (238, 236, 228), soft=True)  # plate
    fill_ellipse(px, 852, 733, 52, 12, (216, 214, 206))
    for cxo in (-28, 0, 28):
        cxp = 852 + cxo
        fill_circle(px, cxp, 726, 13, (196, 128, 58))   # cookie
        fill_circle(px, cxp, 726, 13, (196, 128, 58))
        for dx, dy in ((-4, -3), (4, -3), (0, 4)):      # choc chips
            put(px, cxp + dx, 726 + dy, (86, 54, 40))
    # mug of milk next to the plate
    fill_rect(px, 918, 706, 40, 34, (232, 234, 240))
    fill_ellipse(px, 938, 706, 20, 8, (244, 246, 250))  # milk surface
    fill_rect(px, 956, 714, 8, 16, (232, 234, 240))     # handle
    # steam curling up
    for i in range(0, 40):
        sx = 938 + int(6 * math.sin(i * 0.4))
        sy = 700 - i
        blend(px, sx, sy, (250, 248, 244), 0.28 * (1 - i / 40.0))

    # --- warm rim-light on the cat from the oven, so it feels lit in the scene ---
    rim = (255, 196, 120)
    for radius in (150, 120):
        for a in range(0, 360, 10):
            ang = math.radians(a)
            for rr in range(radius - 2, radius + 3):
                x = int(512 + rr * math.cos(ang))
                y = int(452 + rr * math.sin(ang) * 0.98)
                blend(px, x, y, rim, 0.10)

    # --- a cheeky to-do note pinned on the wall beside the oven ---
    nx0, ny0 = 380, 470
    fill_rect(px, nx0, ny0, 96, 70, (246, 238, 208))
    fill_rect(px, nx0, ny0, 96, 6, (206, 176, 96))
    # pushpin
    fill_circle(px, nx0 + 48, ny0 + 8, 5, (200, 60, 50))
    ink = (86, 70, 60)
    for i, ln in enumerate((22, 12, 20, 8)):
        fill_rect(px, nx0 + 10, ny0 + 16 + i * 12, ln, 3, ink)
    # a little paw stamp at the bottom of the note
    fill_circle(px, nx0 + 30, ny0 + 60, 5, (176, 100, 64))
    for ddx, ddy in ((-6, -6), (0, -8), (6, -6)):
        fill_circle(px, nx0 + 30 + ddx, ny0 + 60 + ddy, 2, (176, 100, 64))

    # --- falling snow outside the window, a few flakes drifting down ---
    for _ in range(50):
        fx = 100 + rng.randint(0, 330)
        fy = 100 + rng.randint(0, 278)
        put(px, fx, fy, (255, 255, 255))
        put(px, fx, fy + 1, (226, 236, 250))


def vignette(px):
    """Warm vignette so the center reads first, and a soft flour haze near the counter."""
    cx, cy = WIDTH / 2, HEIGHT / 2 - 40
    maxd = math.hypot(WIDTH / 2, HEIGHT / 2)
    for y in range(0, HEIGHT, 2):
        for x in range(0, WIDTH, 2):
            d = math.hypot(x - cx, y - cy) / maxd
            if d > 0.62:
                a = min(0.5, (d - 0.62) * 0.9)
                for yy in (y, y + 1):
                    for xx in (x, x + 1):
                        blend(px, xx, yy, (20, 12, 14), a)


def write_png(path, width, height, pixels):
    """Write raw RGBA pixel bytes as a PNG file using only zlib + struct."""
    def chunk(tag, data):
        return (struct.pack('>I', len(data)) + tag + data +
                struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))

    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
    stride = width * 4
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])
    out += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    out += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(out)


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'entry.png')

    pixels = bytearray(WIDTH * HEIGHT * 4)
    draw_bakery(pixels)
    draw_rolling_pin(pixels)
    draw_cat(pixels)
    draw_sign(pixels)
    draw_extras(pixels)

    # flour paw prints trailing away from the counter toward the door
    for px_, py_ in ((300, 858), (356, 878), (414, 900), (470, 922)):
        fill_circle(pixels, px_, py_, 11, (240, 238, 230))
        fill_circle(pixels, px_ - 9, py_ - 13, 5, (240, 238, 230))
        fill_circle(pixels, px_, py_ - 16, 5, (240, 238, 230))
        fill_circle(pixels, px_ + 9, py_ - 13, 5, (240, 238, 230))
        fill_circle(pixels, px_ + 5, py_ + 11, 5, (240, 238, 230))

    vignette(pixels)
    write_png(path, WIDTH, HEIGHT, pixels)
    size = os.path.getsize(path)
    print(f'wrote {path} ({size} bytes, {WIDTH}x{HEIGHT})')


if __name__ == '__main__':
    main()
