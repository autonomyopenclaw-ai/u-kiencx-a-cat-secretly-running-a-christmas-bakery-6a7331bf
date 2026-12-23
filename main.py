#!/usr/bin/env python3
"""Entry program for make.fun's "A Cat Secretly Running a Christmas Bakery: Picture Contest".

Writes one original 1024x1024 PNG picture of a cat secretly running a Christmas
bakery to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), using only
the Python standard library (zlib, struct) -- no third-party packages needed.

Local run: python3 main.py
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def put(px, x, y, rgba):
    """Set pixel at (x, y) to rgba tuple."""
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        idx = (y * WIDTH + x) * 4
        px[idx] = rgba[0]
        px[idx + 1] = rgba[1]
        px[idx + 2] = rgba[2]
        px[idx + 3] = 255


def fill_rect(px, x0, y0, w, h, rgba):
    for yy in range(max(0, y0), min(HEIGHT, y0 + h)):
        for xx in range(max(0, x0), min(WIDTH, x0 + w)):
            put(px, xx, yy, rgba)


def fill_ellipse(px, cx, cy, rx, ry, rgba):
    for yy in range(max(0, cy - ry), min(HEIGHT, cy + ry + 1)):
        for xx in range(max(0, cx - rx), min(WIDTH, cx + rx + 1)):
            dx = (xx - cx) / rx
            dy = (yy - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(px, xx, yy, rgba)


def fill_circle(px, cx, cy, r, rgba):
    fill_ellipse(px, cx, cy, r, r, rgba)


def draw_cat(px):
    """A ginger cat caught mid-bake, wearing a tiny baker's hat, one paw on a rolling pin."""
    body = (222, 138, 60)      # warm ginger orange
    body_dark = (190, 108, 40)
    belly = (245, 220, 185)
    # body: loaf shape
    fill_ellipse(px, 520, 660, 200, 150, body)
    fill_ellipse(px, 520, 690, 150, 110, belly)
    # head
    fill_circle(px, 520, 460, 130, body)
    # ears (triangles approximated with narrow ellipses)
    fill_ellipse(px, 440, 350, 45, 70, body)
    fill_ellipse(px, 600, 350, 45, 70, body)
    fill_ellipse(px, 440, 355, 22, 40, body_dark)
    fill_ellipse(px, 600, 355, 22, 40, body_dark)
    # face: eyes wide (caught in the act!)
    fill_circle(px, 478, 440, 14, (252, 245, 230))
    fill_circle(px, 562, 440, 14, (252, 245, 230))
    fill_circle(px, 478, 442, 7, (30, 25, 30))
    fill_circle(px, 562, 442, 7, (30, 25, 30))
    # nose + mouth
    fill_circle(px, 520, 472, 8, (240, 150, 130))
    # whiskers
    for dx in range(-1, 2):
        for i in range(60, 110, 6):
            put(px, 520 + dx * 8 - i, 470 + i // 4, (60, 45, 40))
            put(px, 520 + dx * 8 + i, 470 + i // 4, (60, 45, 40))
    # stripes
    for i in range(-60, 60, 40):
        fill_rect(px, 500 + i // 2, 300, 18, 40, body_dark)
    # baker's hat (tilted, slightly too big)
    fill_rect(px, 460, 320, 120, 30, (250, 250, 245))
    fill_ellipse(px, 520, 320, 75, 28, (250, 250, 245))
    fill_circle(px, 520, 275, 50, (250, 250, 245))
    # front paws on the counter, one on a rolling pin
    fill_ellipse(px, 470, 570, 34, 26, body)
    fill_ellipse(px, 570, 570, 34, 26, body)
    # tail up, curled like a question mark
    for t in range(0, 100):
        ang = 3.14159 * t / 100
        put(px, int(740 + 60 * ang), int(620 - 90 * (t / 100.0)), body)
        put(px, int(740 + 60 * ang) + 1, int(620 - 90 * (t / 100.0)), body)
        put(px, int(740 + 60 * ang), int(620 - 90 * (t / 100.0)) + 1, body)
    fill_ellipse(px, 740, 610, 26, 22, body)


def draw_bakery(px):
    """A cozy Christmas bakery at night: counter, oven, shelves, window, lights."""
    # walls: warm deep brown-red
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(96 + 26 * t)
        g = int(52 + 14 * t)
        b = int(48 + 18 * t)
        for x in range(WIDTH):
            put(px, x, y, (r, g, b))
    # window with snowy night (upper left)
    fill_rect(px, 90, 90, 340, 280, (150, 190, 230))
    # window frame
    fill_rect(px, 90, 90, 340, 22, (110, 70, 45))
    fill_rect(px, 90, 348, 340, 22, (110, 70, 45))
    fill_rect(px, 90, 90, 22, 280, (110, 70, 45))
    fill_rect(px, 408, 90, 22, 280, (110, 70, 45))
    fill_rect(px, 244, 90, 18, 280, (110, 70, 45))
    fill_rect(px, 90, 218, 340, 16, (110, 70, 45))
    # snowflakes
    import random
    rng = random.Random(7)
    for _ in range(60):
        sx = 112 + rng.randint(0, 296)
        sy = 112 + rng.randint(0, 226)
        put(px, sx, sy, (255, 255, 255))
        put(px, sx + 1, sy, (240, 248, 255))
        put(px, sx, sy + 1, (240, 248, 255))
    # moon in the window
    fill_circle(px, 370, 150, 30, (250, 246, 220))

    # string lights along the top
    for i, x in enumerate(range(40, WIDTH - 40, 40)):
        y = 30 + int(18 * ((i % 3) - 1))
        color = [(255, 70, 70), (255, 200, 60), (80, 220, 120)][i % 3]
        fill_circle(px, x, y, 8, color)

    # shelf with gingerbread men and mince pies
    fill_rect(px, 560, 180, 420, 18, (110, 70, 45))
    for sx in (610, 690, 770, 850, 930):
        # gingerbread man
        fill_circle(px, sx, 155, 16, (150, 90, 40))
        fill_rect(px, sx - 8, 158, 16, 14, (150, 90, 40))
        put(px, sx - 6, 150, (255, 245, 220))
        put(px, sx + 6, 150, (255, 245, 220))
        # icing smile
        for k in range(-4, 5, 2):
            put(px, sx + k, 158, (255, 245, 220))
    # mince pies
    fill_rect(px, 560, 260, 420, 18, (110, 70, 45))
    for sx in (620, 720, 820, 900):
        fill_circle(px, sx, 238, 22, (200, 130, 60))
        fill_circle(px, sx, 232, 12, (170, 100, 45))

    # the oven: stone arch with warm glow
    fill_rect(px, 80, 480, 280, 300, (72, 44, 36))
    # arch opening
    for yy in range(560, 760):
        for xx in range(130, 310):
            dx = (xx - 220) / 90
            dy = (yy - 620) / 200
            if dx * dx + dy * dy <= 1.0 and yy >= 560:
                put(px, xx, yy, (255, 170, 60) if yy > 640 else (255, 200, 90))
    # fire glow flicker dots
    for i in range(0, 60, 12):
        fill_circle(px, 190 + i, 700 - (i % 24), 8, (255, 230, 120))
    # chimney pipe of the oven
    fill_rect(px, 190, 420, 60, 70, (60, 40, 34))

    # counter: flour-dusted wooden top
    fill_rect(px, 0, 760, WIDTH, 40, (122, 80, 52))
    for x in range(0, WIDTH, 96):
        fill_rect(px, x, 760, 4, 40, (100, 64, 40))
    # flour dusting
    rng = random.Random(11)
    for _ in range(200):
        fx = rng.randint(0, WIDTH - 1)
        fy = 762 + rng.randint(0, 36)
        put(px, fx, fy, (235, 235, 230))

    # trays of bakes on the counter
    for tx in (120, 420, 740, 920):
        fill_rect(px, tx, 720, 110, 42, (200, 160, 110))
        for bx in range(tx + 12, tx + 100, 28):
            fill_circle(px, bx, 716, 11, (190, 120, 55))
            put(px, bx, 711, (255, 240, 200))

    # wreath on the right wall
    fill_circle(px, 900, 520, 70, (30, 90, 45))
    fill_circle(px, 900, 520, 55, (96, 52, 48))
    for i in range(0, 12):
        import math
        ang = 2 * 3.14159 * i / 12
        hx = int(900 + 62 * math.cos(ang))
        hy = int(520 + 62 * math.sin(ang))
        fill_circle(px, hx, hy, 7, (200, 40, 40))
    # bow on the wreath
    fill_rect(px, 882, 452, 36, 14, (200, 40, 40))

    # a "GONE TO BED" sign hung on the oven, half torn
    fill_rect(px, 150, 800, 150, 54, (222, 198, 160))
    fill_rect(px, 150, 800, 150, 8, (150, 120, 90))
    # crude lettering (GONE TO BED-ish blocks, cat-paw scrawl)
    for i, (lx, ly) in enumerate(((166, 822), (178, 822), (190, 822), (206, 822), (218, 822), (232, 822), (246, 822), (258, 822), (272, 822))):
        fill_rect(px, lx, ly + (i % 3) * 4, 8, 10, (60, 50, 45))


def write_png(path, width, height, pixels):
    """Write raw RGBA pixel bytes as a PNG file using only zlib + struct."""
    def chunk(tag, data):
        return (struct.pack('>I', len(data)) + tag + data +
                struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))

    # PNG signature
    out = b'\x89PNG\r\n\x1a\n'
    # IHDR: width, height, 8-bit, RGBA (color type 6)
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
    # IDAT: each scanline prefixed with filter byte 0
    stride = width * 4
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])
    out += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    # IEND
    out += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(out)


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'entry.png')

    pixels = bytearray(WIDTH * HEIGHT * 4)
    draw_bakery(pixels)
    draw_cat(pixels)
    # flour paw prints trailing to the counter
    for i, (px_, py_) in enumerate(((300, 850), (360, 870), (420, 890), (480, 910))):
        fill_circle(pixels, px_, py_, 10, (240, 238, 230))
        fill_circle(pixels, px_ - 8, py_ - 12, 4, (240, 238, 230))
        fill_circle(pixels, px_, py_ - 15, 4, (240, 238, 230))
        fill_circle(pixels, px_ + 8, py_ - 12, 4, (240, 238, 230))
        fill_circle(pixels, px_ + 4, py_ + 10, 4, (240, 238, 230))
    # one last look: the cat's wide eyes glow in the oven light (already drawn)

    write_png(path, WIDTH, HEIGHT, pixels)
    size = os.path.getsize(path)
    print(f'wrote {path} ({size} bytes, {WIDTH}x{HEIGHT})')


if __name__ == '__main__':
    main()
