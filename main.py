#!/usr/bin/env python3
"""THE WORLD TODAY -- Sunday 6 December 2026.

A one-page newspaper front page summing up the world's news of
Sunday 6 December 2026, drawn with pure Python stdlib and written
to /output/entry.png (1024x1024, deterministic).

Stories (all as reported on 6 December 2026):
  lead   - US military executes Nidal Hasan by firing squad at Fort Hood
            (carried out Saturday 5 Dec, first military execution since 1961)
  mine   - Pakistan: eight hostages dead as the Reko Diq mine siege ends
  tunnel - 26 killed in a truck fire inside an expressway tunnel in Fujian
  gulf   - Saudi-led coalition answers Houthi threats to Riyadh
  waltz  - Trump names UN ambassador Mike Waltz press secretary
  mi6    - MI6 chief: over 600,000 Russian troops killed in Ukraine
  derby  - North London derby: leaders Arsenal visit Spurs today, 16:30 GMT
  briefs - Lagarde to chair the WEF; US jobs fall; Modi in Tirupati;
           Indonesia's $194bn Bali pipeline; henna on UNESCO's list
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (24, 24, 24)
RED = (163, 22, 33)
BLUE = (29, 78, 137)
GOLD = (176, 132, 40)
GREY = (110, 108, 100)
LGREY = (214, 209, 196)
GREEN = (46, 110, 66)
SKY = (178, 205, 224)
DARK = (52, 58, 64)

buf = bytearray(W * H * 3)
for i in range(0, W * H * 3, 3):
    buf[i], buf[i + 1], buf[i + 2] = PAPER


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o], buf[o + 1], buf[o + 2] = c


def rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        for xx in range(x0, x1):
            buf[o], buf[o + 1], buf[o + 2] = c
            o += 3


def hline(x, y, w, c, t=1):
    rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    rect(x, y, t, h, c)


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) ** 2) ** 0.5)
        for xx in range(cx - dx, cx + dx + 1):
            px(xx, yy, c)


def disc(cx, cy, r, c):
    circle(cx, cy, r, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def tri(x0, y0, x1, y1, x2, y2, c):
    # filled triangle via scanline
    pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    for y in range(ay, cy + 1):
        if y < by:
            t = 0 if by == ay else (y - ay) / (by - ay)
            xa = ax + (bx - ax) * t
        else:
            xa = bx
        t2 = 0 if cy == ay else (y - ay) / (cy - ay)
        xb = ax + (cx - ax) * t2
        lo, hi = sorted([int(xa), int(xb)])
        for x in range(lo, hi + 1):
            px(x, y, c)


# ---- 5x7 bitmap font ('#' = on) -------------------------------------------
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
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
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01110", "10001", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10101", "01110", "00101", "11110", "00100"),
    '*': ("00000", "10101", "00100", "11111", "00100", "10101", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '•': ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
    '—': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}
BLANK = ("00000",) * 7


def glyph(ch):
    return FONT.get(ch, BLANK)


def text_w(s, sc):
    return len(s) * 6 * sc - sc


def draw_text(x, y, s, sc, c, align='l'):
    s = s.upper()
    if align == 'c':
        x -= text_w(s, sc) // 2
    elif align == 'r':
        x -= text_w(s, sc)
    cx = x
    for ch in s:
        g = glyph(ch)
        for r in range(7):
            row = g[r]
            for cc in range(5):
                if row[cc] == '1':
                    rect(cx + cc * sc, y + r * sc, sc, sc, c)
        cx += 6 * sc
    return cx


def wrap(s, sc, width):
    words = s.split()
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if text_w(t, sc) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def block(x, y, s, sc, c, width, leading=None, align='l'):
    leading = leading or int(9 * sc)
    yy = y
    for ln in wrap(s, sc, width):
        draw_text(x, yy, ln, sc, c, align)
        yy += leading
    return yy

# ---- flat illustrations ----------------------------------------------------

def us_flag(x, y, w, h):
    # stripes
    stripe = max(1, h // 13)
    for i in range(13):
        c = RED if i % 2 == 0 else PAPER
        rect(x, y + i * stripe, w, stripe, c)
    cw, ch = int(w * 0.4), stripe * 7
    rect(x, y, cw, ch, BLUE)
    for r in range(4):
        for cc in range(5):
            px(x + 4 + cc * (cw // 6), y + 3 + r * (ch // 5), PAPER)


def draw_lead_art(x, y, w, h):
    rect(x, y, w, h, SKY)
    disc(x + w - 52, y + 42, 26, GOLD)          # low sun
    rect(x, y + h - 58, w, 58, (120, 96, 66))  # ground
    # base wall
    rect(x + 18, y + h - 108, w - 36, 50, (150, 148, 140))
    for bx in range(x + 18, x + w - 18, 34):
        vline(bx, y + h - 108, 50, GREY)
    # flagpole + flag
    vline(x + w // 2, y + 18, h - 76, INK, 4)
    disc(x + w // 2 + 1, y + 16, 5, GOLD)
    us_flag(x + w // 2 + 6, y + 22, 132, 70)
    # fence posts
    for fx in range(x + 8, x + w - 8, 26):
        rect(fx, y + h - 58, 5, 22, INK)
    rect(x, y, w, 3, INK)
    rect(x, y + h - 3, w, 3, INK)


def draw_mine_art(x, y, w, h):
    rect(x, y, w, h, (226, 214, 178))
    tri(x, y + h, x + w // 2, y + 8, x + w, y + h, (146, 122, 88))  # hill
    # headframe tower
    tx = x + w // 2
    line(tx - 34, y + h - 6, tx - 8, y + 12, INK)
    line(tx + 34, y + h - 6, tx + 8, y + 12, INK)
    line(tx - 34, y + h - 6, tx + 34, y + h - 6, INK)
    line(tx - 22, y + h - 40, tx + 22, y + h - 40, INK)
    disc(tx, y + 18, 12, INK)
    disc(tx, y + 18, 6, GOLD)
    line(tx, y + 30, tx, y + h - 6, INK)
    # ore carts
    rect(x + 14, y + h - 26, 34, 16, DARK)
    rect(x + 56, y + h - 26, 34, 16, DARK)
    disc(x + 24, y + h - 8, 5, INK)
    disc(x + 40, y + h - 8, 5, INK)
    disc(x + 66, y + h - 8, 5, INK)
    disc(x + 82, y + h - 8, 5, INK)


def draw_tunnel_art(x, y, w, h):
    rect(x, y, w, h, (196, 190, 176))
    tri(x, y + h, x + w // 3, y + 10, x + 2 * w // 3, y + h, (96, 110, 84))
    tri(x + w // 3, y + h, x + 2 * w // 3, y + 26, x + w, y + h, (120, 132, 104))
    # tunnel mouth: rounded arch, flat bottom at the road
    cx, cy = x + w // 2, y + h - 14
    for yy in range(y + 30, cy + 1):
        dy = cy - yy
        if 0 <= dy <= 58:
            dx = int((58 * 58 - dy * dy) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1):
                px(xx, yy, DARK)
    # road
    rect(x, y + h - 14, w, 14, (90, 88, 82))
    # smoke puffs
    for sx, sy, sr in ((x + w // 2 - 46, y + 26, 14), (x + w // 2 - 8, y + 14, 18),
                       (x + w // 2 + 34, y + 26, 13), (x + w // 2 + 8, y + 40, 11)):
        disc(sx, sy, sr, (150, 148, 142))
        disc(sx, sy, sr, (168, 166, 160))
    # truck silhouette in the dark
    rect(cx - 26, y + h - 52, 52, 26, (200, 60, 40))
    rect(cx - 26, y + h - 52, 52, 6, (220, 90, 60))


def draw_podium_art(x, y, w, h):
    rect(x, y, w, h, BLUE)
    # backdrop flags
    us_flag(x + 12, y + 6, 62, 32)
    rect(x + w - 74, y + 6, 62, 32, RED)
    rect(x + w - 74, y + 16, 62, 5, PAPER)
    rect(x + w - 74, y + 26, 62, 5, PAPER)
    # speaker silhouette
    cx = x + w // 2
    disc(cx, y + 24, 12, (210, 190, 170))
    rect(cx - 17, y + 34, 34, 12, DARK)
    # microphones
    line(cx - 14, y + 46, cx - 24, y + 30, INK)
    line(cx + 14, y + 46, cx + 24, y + 30, INK)
    disc(cx - 25, y + 28, 4, INK)
    disc(cx + 25, y + 28, 4, INK)
    # podium
    rect(cx - 34, y + 46, 68, h - 46, INK)
    rect(cx - 34, y + 46, 68, 5, GOLD)
    draw_text(cx, y + 56, "USA", 2, PAPER, 'c')


def draw_map_art(x, y, w, h):
    rect(x, y, w, h, (210, 222, 214))
    # stylised front line
    pts = [(x + 10, y + h - 18), (x + 60, y + h - 44), (x + 120, y + h - 28),
           (x + 180, y + h - 52), (x + 250, y + h - 34), (x + w - 12, y + h - 56)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        line(ax, ay, bx, by, RED)
        line(ax, ay + 2, bx, by + 2, RED)
    # pins
    for px_, py_, c in ((x + 60, y + h - 44, RED), (x + 180, y + h - 52, RED),
                        (x + 120, y + 30, BLUE), (x + 250, y + 34, BLUE)):
        disc(px_, py_, 8, c)
        disc(px_, py_, 3, PAPER)
    # compass
    disc(x + w - 30, y + 26, 14, PAPER)
    draw_text(x + w - 30, y + 19, "N", 2, INK, 'c')
    # scale bar
    rect(x + 12, y + 12, 52, 4, INK)
    rect(x + 12, y + 12, 26, 4, PAPER)


def draw_derby_art(x, y, w, h):
    rect(x, y, w, h, GREEN)
    # pitch stripes
    for i in range(5):
        if i % 2 == 0:
            rect(x, y + i * (h // 5), w, h // 5, (52, 122, 74))
    # centre line + circle
    vline(x + w // 2, y, h, PAPER, 3)
    cx, cy = x + w // 2, y + h // 2
    for yy in range(cy - 26, cy + 27):
        dx = int((26 * 26 - (yy - cy) ** 2) ** 0.5)
        for xx in range(cx - dx, cx + dx + 1):
            if abs((xx - cx) ** 2 + (yy - cy) ** 2 - 26 * 26) < 70:
                px(xx, yy, PAPER)
    # ball
    disc(x + w - 38, y + h - 34, 15, PAPER)
    disc(x + w - 38, y + h - 34, 5, INK)
    for dx, dy in ((-10, -6), (10, -6), (-10, 7), (10, 7), (0, -12)):
        disc(x + w - 38 + dx, y + h - 34 + dy, 2, INK)
    # goal posts
    rect(x + 12, y + 12, 5, 36, PAPER)
    rect(x + 12, y + 12, 62, 5, PAPER)
    rect(x + 69, y + 12, 5, 36, PAPER)


# ---- layout ----------------------------------------------------------------

MX = 24
CW = W - 2 * MX  # 976

def rule(y, c=INK, t=2):
    hline(MX, y, CW, c, t)

# masthead
draw_text(W // 2, 14, "THE WORLD TODAY", 7, INK, 'c')
hline(MX, 70, CW, INK, 4)
hline(MX, 76, CW, INK, 1)
draw_text(W // 2, 84, "SUNDAY 6 DECEMBER 2026  •  ONE DAY, ONE PAGE, THE WHOLE WORLD", 2, RED, 'c')
hline(MX, 106, CW, INK, 1)

# ---- lead story ----
y = 118
draw_text(MX, y, "UNITED STATES  •  FORT HOOD, TEXAS", 2, RED)
y += 24
y = block(MX, y, "FIRING SQUAD EXECUTES FORT HOOD GUNMAN", 4, INK, CW, leading=38)
y += 6
hline(MX, y, CW, LGREY, 1)
y += 10
deck_w = 560
draw_lead_art(MX + deck_w + 24, y, CW - deck_w - 24, 148)
yy = block(MX, y, "Nidal Hasan, who killed 13 people at the Texas base in 2009, "
                  "is put to death by a 14-soldier firing squad.", 2, INK, deck_w, leading=20)
yy = block(MX, yy + 4, "The first US military execution since 1961 — and the first "
                       "by firing squad since 1945. He was pronounced dead at 1.17pm.",
           2, GREY, deck_w, leading=20)
y += 148
y += 12
rule(y, INK, 3)
y += 12

# ---- row 2: two stories ----
row2_y = y
col_w = (CW - 24) // 2
for cx, kicker, head, deck, art in (
    (MX, "PAKISTAN  •  REKO DIQ", "EIGHT HOSTAGES DEAD AS MINE SIEGE ENDS",
     "Pakistan says all gunmen are killed after the assault on the "
     "copper mine camp. An Australian and South Africans are among the dead.",
     draw_mine_art),
    (MX + col_w + 24, "CHINA  •  FUJIAN", "26 KILLED IN TUNNEL BLAZE",
     "A truck catches fire inside an expressway tunnel and fills it "
     "with smoke. Rescue teams pull survivors from the wreckage.",
     draw_tunnel_art),
):
    yy = row2_y
    draw_text(cx, yy, kicker, 2, RED)
    yy += 22
    yy = block(cx, yy, head, 3, INK, col_w, leading=29)
    yy += 5
    yy = block(cx, yy, deck, 2, INK, col_w, leading=20)
    yy += 6
    art(cx, yy, col_w, 82)
    vline(MX + col_w + 12, row2_y, 253, LGREY, 1)
y = row2_y + 253
y += 12
rule(y, INK, 3)
y += 12

# ---- row 3: three stories ----
row3_y = y
col3 = (CW - 48) // 3
for cx, kicker, head, deck, art in (
    (MX, "WASHINGTON", "TRUMP NAMES WALTZ PRESS SECRETARY",
     "UN ambassador Mike Waltz takes the White House podium from 1 January.",
     draw_podium_art),
    (MX + col3 + 24, "UKRAINE  •  LONDON", "MI6: 600,000 RUSSIAN TROOPS KILLED",
     "Britain's spy chief puts the Russian death toll in Ukraine past 600,000.",
     draw_map_art),
    (MX + 2 * col3 + 48, "SPORT  •  LONDON", "DERBY DAY IN NORTH LONDON",
     "Leaders Arsenal visit Spurs at 16:30 GMT. De Zerbi chases a first derby win.",
     draw_derby_art),
):
    yy = row3_y
    draw_text(cx, yy, kicker, 2, RED)
    yy += 20
    yy = block(cx, yy, head, 2, INK, col3, leading=21)
    yy += 4
    yy = block(cx, yy, deck, 2, GREY, col3, leading=19)
    yy += 6
    art(cx, yy, col3, 76)
    if cx > MX:
        vline(cx - 12, row3_y, 224, LGREY, 1)
y = row3_y + 224
y += 10
rule(y, INK, 3)
y += 8

# ---- footer briefs ----
draw_text(MX, y, "ALSO TODAY", 2, RED)
y += 20
draw_text(MX, y, "LAGARDE TO CHAIR WORLD ECONOMIC FORUM  •  US ECONOMY LOSES 6,000 JOBS IN NOVEMBER", 2, INK)
y += 19
draw_text(MX, y, "MODI IN TIRUPATI  •  INDONESIA'S $194BN BALI PIPELINE  •  HENNA JOINS UNESCO LIST", 2, INK)
y += 19
draw_text(MX, y, "US F-16 PILOT RESCUED OFF OMAN", 2, INK)
y += 19
hline(MX, y, CW, INK, 2)
y += 8
draw_text(W // 2, y, "ALL STORIES AS REPORTED ON SUNDAY 6 DECEMBER 2026", 2, GREY, 'c')


# ---- PNG writer (filter 0, zlib level 9, deterministic) --------------------
def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(buf[yy * W * 3:(yy + 1) * W * 3]) for yy in range(H))
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    outdir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    save_png(path)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
