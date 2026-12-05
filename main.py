#!/usr/bin/env python3
"""Draw the front page of Saturday 5 December 2026 in one PNG image.

Standard library only. Writes $MAKEFUN_OUTPUT_DIR/entry.png (or
./output/entry.png when the variable is unset). Fully deterministic:
two runs write byte-identical files.

The image is a 1024x1024 front page: masthead with the date, a lead
story (the Bitcoin crash), six more stories in a grid, and a bottom
strip with two further stories. All stories were verified against
reporting published on 5 December 2026.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ---------------------------------------------------------
PAPER = (247, 245, 239)
INK = (18, 18, 20)
NAVY = (11, 31, 58)
NAVY_LT = (28, 52, 86)
RED = (178, 34, 34)
RED_LT = (226, 88, 88)
GOLD = (201, 162, 39)
TEAL = (15, 118, 110)
GREEN = (34, 120, 60)
GREY = (90, 90, 96)
LGREY = (228, 226, 220)
WHITE = (255, 255, 255)
SKY = (214, 232, 244)
SAND = (238, 226, 200)

# ---- 5x7 bitmap font --------------------------------------------------
# Each glyph: 7 rows of 5 bits, '#' = on. Covers A-Z, 0-9 and punctuation.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + (x1 - x0) * 3] = bytes(c) * (x1 - x0)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            x = x0 + dx * i // steps
            y = y0 + dy * i // steps
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                else:
                    if abs(d2 - r * r) <= r:
                        self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # filled triangle via scanline fill
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for y in range(ay, cy + 1):
            if y < by:
                xa = ax + (bx - ax) * (y - ay) // max(by - ay, 1) if by != ay else ax
                xb = ax + (cx - ax) * (y - ay) // max(cy - ay, 1) if cy != ay else ax
            else:
                xa = bx + (cx - bx) * (y - by) // max(cy - by, 1) if cy != by else bx
                xb = ax + (cx - ax) * (y - ay) // max(cy - ay, 1) if cy != ay else ax
            if xa > xb:
                xa, xb = xb, xa
            self.rect(xa, y, xb - xa + 1, 1, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s.upper():
            g = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def wrap(self, x, y, s, scale, c, max_w, line_h=None):
        """Greedy word wrap; returns y after the last line."""
        if line_h is None:
            line_h = 9 * scale
        words = s.split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        for ln in lines:
            self.text(x, y, ln, scale, c)
            y += line_h
        return y


def chunk(typ, data):
    c = struct.pack('>I', len(data)) + typ + data
    return c + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ---- icons ------------------------------------------------------------
def icon_flag(cv, x, y, s):
    # simple flag on a pole
    cv.vline(x + 2, y, 40, INK, 2)
    cv.rect(x + 6, y, 40, 9, RED)
    cv.rect(x + 6, y + 9, 40, 9, WHITE)
    cv.rect(x + 6, y + 18, 40, 9, RED)
    cv.rect(x + 6, y, 16, 12, NAVY)


def icon_mine(cv, x, y, s):
    cv.triangle(x, y + 40, x + 26, y, x + 52, y + 40, GREY)
    cv.triangle(x + 30, y + 40, x + 52, y + 8, x + 74, y + 40, (120, 120, 126))
    cv.circle(x + 62, y + 6, 8, GOLD)


def icon_drum(cv, x, y, s):
    # voting drum with a marble dropping in
    cv.rect(x + 8, y + 14, 44, 34, RED)
    cv.rect(x + 8, y + 14, 44, 8, (140, 20, 20))
    cv.rect(x + 28, y, 4, 14, INK)
    cv.circle(x + 30, y - 6, 6, GOLD)
    cv.circle(x + 30, y + 30, 7, WHITE)
    cv.text(x + 26, y + 24, "B", 1, INK)


def icon_skyline(cv, x, y, s):
    cv.rect(x, y + 22, 14, 26, NAVY)
    cv.rect(x + 18, y + 10, 14, 38, NAVY_LT)
    cv.rect(x + 36, y + 28, 14, 20, NAVY)
    cv.circle(x + 55, y + 40, 8, GOLD)
    cv.rect(x + 50, y + 40, 10, 8, GOLD)


def icon_crowd(cv, x, y, s):
    for dx, col in ((0, RED), (20, NAVY), (40, TEAL)):
        cv.circle(x + dx + 8, y + 10, 8, col)
        cv.rect(x + dx, y + 20, 16, 18, col)
    cv.triangle(x + 52, y + 6, x + 60, y + 22, x + 68, y + 6, GOLD)


def icon_blast(cv, x, y, s):
    # explosion starburst over a building
    cv.rect(x + 8, y + 26, 44, 22, NAVY)
    cv.rect(x + 14, y + 32, 6, 6, GOLD)
    cv.rect(x + 26, y + 32, 6, 6, GOLD)
    cv.rect(x + 38, y + 32, 6, 6, GOLD)
    cx, cy = x + 30, y + 12
    for dx, dy in ((-16, -8), (-6, -14), (6, -14), (16, -8), (-18, 2),
                   (18, 2), (-10, 8), (10, 8)):
        cv.line(cx, cy, cx + dx, cy + dy, RED, 3)
    cv.circle(cx, cy, 5, GOLD)


def draw_chart(cv, x, y, w, h):
    """Bitcoin's fall: a red line plunging down, with grid and labels."""
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, GREY)  # placeholder border drawn as outline below
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    for gy in range(1, 4):
        cv.hline(x + 6, y + gy * h // 4, w - 12, LGREY)
    pts = [(0, 8), (14, 18), (28, 14), (42, 34), (56, 30), (70, 52),
           (84, 62), (98, 58), (112, 84), (126, 96), (140, 92),
           (154, 118), (168, 128), (182, 122), (196, 140), (210, 152),
           (224, 146), (238, 168), (252, 178), (266, 172), (280, 188)]
    # scale points into the box
    sx = lambda px: x + 8 + px * (w - 16) // 280
    sy = lambda py: y + 8 + py * (h - 16) // 200
    for i in range(len(pts) - 1):
        cv.line(sx(pts[i][0]), sy(pts[i][1]), sx(pts[i + 1][0]),
                sy(pts[i + 1][1]), RED, 4)
    # area fill under the line
    for i in range(len(pts) - 1):
        xa, ya = sx(pts[i][0]), sy(pts[i][1])
        xb, yb = sx(pts[i + 1][0]), sy(pts[i + 1][1])
        top = min(ya, yb)
        cv.rect(xa, top, max(xb - xa, 1), sy(200) - top, (248, 220, 220))
        cv.line(xa, ya, xb, yb, RED, 4)
    cv.text(x + w - 108, y + 8, "$60,000", 2, GREY)
    cv.text(x + 10, y + h - 30, "$42,000", 2, RED)


def story_cell(cv, x, y, w, h, kicker, head, sub, accent, icon):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, LGREY)  # outline trick: redraw inner white
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    cv.rect(x, y, 6, h, accent)
    icon(cv, x + 18, y + 34, 1)
    tx = x + 96
    cv.text(tx, y + 12, kicker, 2, accent)
    cv.text(tx, y + 34, head, 3, INK)
    cv.wrap(tx, y + 62, sub, 2, GREY, w - 110, 20)


def draw():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ------------------------------------------------------
    cv.rect(0, 0, W, 148, NAVY)
    cv.rect(0, 148, W, 6, RED)
    cv.text_centred(W // 2, 16, "THE WORLD IN ONE DAY", 2, GOLD)
    cv.text_centred(W // 2, 48, "SATURDAY 5 DECEMBER 2026", 5, WHITE)
    cv.text_centred(W // 2, 106, "THE DAY'S WORLD NEWS IN ONE PICTURE",
                    2, (180, 196, 214))
    # small globe at the right of the masthead
    gx, gy = 936, 66
    cv.circle(gx, gy, 34, NAVY_LT, fill=False)
    cv.circle(gx, gy, 34, (120, 150, 190), fill=False)
    cv.vline(gx, gy - 34, 68, (120, 150, 190))
    cv.hline(gx - 34, gy, 68, (120, 150, 190))
    cv.circle(gx - 12, gy - 10, 7, GOLD)
    cv.circle(gx + 14, gy + 12, 6, TEAL)

    # ---- lead story: Bitcoin -------------------------------------------
    ly, lh = 168, 258
    cv.rect(16, ly, W - 32, lh, WHITE)
    cv.rect(16, ly, W - 32, lh, LGREY)
    cv.rect(17, ly + 1, W - 34, lh - 2, WHITE)
    cv.rect(16, ly, W - 32, 6, RED)
    cv.text(36, ly + 22, "MARKETS", 2, RED)
    cv.text(36, ly + 48, "BITCOIN CRASHES", 6, INK)
    cv.text(36, ly + 108, "FALLS TO $42,000, LOWEST SINCE", 3, INK)
    cv.text(36, ly + 140, "FEBRUARY 2024, DOWN 17% A DAY", 3, INK)
    cv.wrap(36, ly + 188,
            "Quantum-security fears spark a $4bn sell-off.", 2, GREY, 560)
    cv.wrap(36, ly + 214,
            "Ether under $1,400 as crypto routs worldwide.", 2, GREY, 560)
    draw_chart(cv, 620, ly + 22, 368, 214)

    # ---- grid of six stories -------------------------------------------
    gy, gh, gap = 442, 138, 12
    cw = (W - 32 - gap) // 2
    cells = [
        ("USA", "FORT HOOD EXECUTION",
         "First US military execution since 1961. Firing squad, 1pm CT.",
         RED, icon_flag),
        ("PAKISTAN", "REKO DIQ HOSTAGES",
         "Militants storm Barrick's copper-gold mine camp; hostages seized.",
         (140, 90, 20), icon_mine),
        ("THE GAMBIA", "GAMBIA VOTES TODAY",
         "Voters drop marbles in drums. Barrow seeks a third term.",
         GREEN, icon_drum),
        ("QATAR", "DOHA FORUM OPENS",
         "24th Doha Forum: 6,750 people from 126 countries gather.",
         NAVY, icon_skyline),
        ("LEBANON", "BEIRUT PROTESTS, DAY 5",
         "Hezbollah crowds clash with troops; leader Qassem to speak.",
         (150, 60, 20), icon_crowd),
        ("UKRAINE", "MISSILES HIT KYIV",
         "Russian missiles strike homes; 2 killed, 11 hurt, HQ hit.",
         (90, 60, 130), icon_blast),
    ]
    for i, (kick, head, sub, accent, icon) in enumerate(cells):
        cx = 16 + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (gh + gap)
        story_cell(cv, cx, cy, cw, gh, kick, head, sub, accent, icon)

    # ---- bottom strip: two more stories ---------------------------------
    by, bh = 884, 116
    cv.rect(16, by, W - 32, bh, NAVY)
    cv.rect(16, by, W - 32, 4, GOLD)
    cv.text(36, by + 18, "INDIA", 2, GOLD)
    cv.text(36, by + 42, "PUTIN-MODI SUMMIT", 3, WHITE)
    cv.wrap(36, by + 72,
            "Leaders agree to widen trade beyond oil and defence.", 2,
            (200, 210, 224), 440)
    cv.vline(W // 2, by + 16, bh - 32, NAVY_LT, 2)
    mx = W // 2 + 20
    cv.text(mx, by + 18, "CLIMATE", 2, GOLD)
    cv.text(mx, by + 42, "STRONGEST EL NINO EVER", 3, WHITE)
    cv.wrap(mx, by + 72,
            "UN: it peaks in Dec-Jan and will run into 2027.", 2,
            (200, 210, 224), 440)

    # ---- footer ----------------------------------------------------------
    cv.text_centred(W // 2, 1012, "ALL STORIES REPORTED ON SATURDAY 5 DECEMBER 2026",
                    1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "./output"
    os.makedirs(out_dir, exist_ok=True)
    cv = draw()
    path = os.path.join(out_dir, "entry.png")
    n = write_png(cv, path)
    print("wrote %s (%d bytes)" % (path, n))


if __name__ == "__main__":
    main()
