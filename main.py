#!/usr/bin/env python3
"""The World - 28 November 2026.

A front-page image summing up Saturday 28 November 2026 world news:
nine stories across Europe, the Middle East, America, Asia, Oceania,
Africa and the markets. Pure standard library only: a 5x7 bitmap font
drawn onto a bytearray canvas, and a hand-rolled PNG writer (struct +
zlib). No network, no randomness, no clock, so every run writes the
same bytes. Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
"""
import os
import struct
import zlib

W = 1024
H = 1024
MARGIN = 40

PAPER = (250, 246, 236)
INK = (24, 24, 24)
ACCENT = (158, 32, 24)
RULE = (120, 110, 95)
MUTED = (90, 84, 72)

# ---- 5x7 bitmap font ----
# One glyph per line: seven rows of five bits, written as seven adjacent
# string literals so the shape of each letter stays readable.
FONT = {
    'A': '01110' '10001' '10001' '11111' '10001' '10001' '10001',
    'B': '11110' '10001' '10001' '11110' '10001' '10001' '11110',
    'C': '01110' '10001' '10000' '10000' '10000' '10001' '01110',
    'D': '11110' '10001' '10001' '10001' '10001' '10001' '11110',
    'E': '11111' '10000' '10000' '11110' '10000' '10000' '11111',
    'F': '11111' '10000' '10000' '11110' '10000' '10000' '10000',
    'G': '01110' '10001' '10000' '10111' '10001' '10001' '01111',
    'H': '10001' '10001' '10001' '11111' '10001' '10001' '10001',
    'I': '01110' '00100' '00100' '00100' '00100' '00100' '01110',
    'J': '00111' '00010' '00010' '00010' '00010' '10010' '01100',
    'K': '10001' '10010' '10100' '11000' '10100' '10010' '10001',
    'L': '10000' '10000' '10000' '10000' '10000' '10000' '11111',
    'M': '10001' '11011' '10101' '10101' '10001' '10001' '10001',
    'N': '10001' '11001' '10101' '10011' '10001' '10001' '10001',
    'O': '01110' '10001' '10001' '10001' '10001' '10001' '01110',
    'P': '11110' '10001' '10001' '11110' '10000' '10000' '10000',
    'Q': '01110' '10001' '10001' '10001' '10101' '10010' '01101',
    'R': '11110' '10001' '10001' '11110' '10100' '10010' '10001',
    'S': '01111' '10000' '10000' '01110' '00001' '00001' '11110',
    'T': '11111' '00100' '00100' '00100' '00100' '00100' '00100',
    'U': '10001' '10001' '10001' '10001' '10001' '10001' '01110',
    'V': '10001' '10001' '10001' '10001' '10001' '01010' '00100',
    'W': '10001' '10001' '10001' '10101' '10101' '11011' '10001',
    'X': '10001' '10001' '01010' '00100' '01010' '10001' '10001',
    'Y': '10001' '10001' '01010' '00100' '00100' '00100' '00100',
    'Z': '11111' '00001' '00010' '00100' '01000' '10000' '11111',
    '0': '01110' '10001' '10011' '10101' '11001' '10001' '01110',
    '1': '00100' '01100' '00100' '00100' '00100' '00100' '01110',
    '2': '01110' '10001' '00001' '00110' '01000' '10000' '11111',
    '3': '11111' '00010' '00100' '00010' '00001' '10001' '01110',
    '4': '00010' '00110' '01010' '10010' '11111' '00010' '00010',
    '5': '11111' '10000' '11110' '00001' '00001' '10001' '01110',
    '6': '00110' '01000' '10000' '11110' '10001' '10001' '01110',
    '7': '11111' '00001' '00010' '00100' '01000' '01000' '01000',
    '8': '01110' '10001' '10001' '01110' '10001' '10001' '01110',
    '9': '01110' '10001' '10001' '01111' '00001' '00010' '01100',
    ' ': '00000' '00000' '00000' '00000' '00000' '00000' '00000',
    '.': '00000' '00000' '00000' '00000' '00000' '01100' '01100',
    ',': '00000' '00000' '00000' '00000' '01100' '00100' '01000',
    "'": '00100' '00100' '01000' '00000' '00000' '00000' '00000',
    '-': '00000' '00000' '00000' '01110' '00000' '00000' '00000',
    ':': '00000' '01100' '01100' '00000' '01100' '01100' '00000',
    ';': '00000' '01100' '01100' '00000' '01100' '00100' '01000',
    '(': '00010' '00100' '01000' '01000' '01000' '00100' '00010',
    ')': '01000' '00100' '00010' '00010' '00010' '00100' '01000',
    '"': '01010' '01010' '00000' '00000' '00000' '00000' '00000',
    '%': '11001' '11010' '00010' '00100' '01000' '01011' '10011',
    '&': '01100' '10010' '10100' '01000' '10101' '10010' '01101',
    '/': '00001' '00010' '00010' '00100' '01000' '01000' '10000',
    '?': '01110' '10001' '00001' '00110' '00100' '00000' '00100',
    '!': '00100' '00100' '00100' '00100' '00100' '00000' '00100',
    '+': '00000' '00100' '00100' '01110' '00100' '00100' '00000',
    '=': '00000' '00000' '11111' '00000' '11111' '00000' '00000',
    '_': '00000' '00000' '00000' '00000' '00000' '00000' '11111',
    '$': '00100' '01111' '10100' '01110' '00101' '11110' '00100',
    '#': '01010' '01010' '11111' '01010' '11111' '01010' '01010',
    '*': '00000' '00100' '10101' '01110' '10101' '00100' '00000',
    '|': '00100' '00100' '00100' '00100' '00100' '00100' '00100',
}

# All page text is drawn in capitals: the font holds capitals, digits
# and punctuation only.
def _up(s):
    return s.upper()


# ---- canvas: a flat RGB bytearray ----
_buf = bytearray(PAPER[0] for _ in range(W * H * 3))
# paint the paper colour across the whole canvas
for _i in range(0, W * H * 3, 3):
    _buf[_i] = PAPER[0]
    _buf[_i + 1] = PAPER[1]
    _buf[_i + 2] = PAPER[2]


def _rect(x, y, w, h, color):
    if w <= 0 or h <= 0:
        return
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        _buf[o:o + len(row)] = row


def _hline(x1, x2, y, color, thick=1):
    _rect(x1, y, x2 - x1, thick, color)


def _glyph(ch, x, y, s, color):
    bits = FONT.get(ch)
    if bits is None:
        return
    for r in range(7):
        row = bits[r * 5:(r + 1) * 5]
        for c in range(5):
            if row[c] == '1':
                _rect(x + c * s, y + r * s, s, s, color)


def _text(txt, x, y, sc, color):
    cx = x
    for ch in _up(txt):
        _glyph(ch, cx, y, sc, color)
        cx += 6 * sc
    return cx


def _text_w(txt, sc):
    return max(0, len(txt) * 6 * sc - sc)


def _center(txt, y, sc, color):
    w = _text_w(txt, sc)
    _text(txt, (W - w) // 2, y, sc, color)


def _wrap(txt, sc, max_w):
    words = txt.split()
    lines, cur = [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if _text_w(t, sc) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def _lines_draw(lines, x, y, s, leading, color=INK):
    for ln in lines:
        _text(ln, x, y, s, color)
        y += leading
    return y


# ---- the nine stories ----
# Bodies are trimmed so every grid body fits three lines at scale 3
# (25 chars a line in a 458px column) and the lead body three lines.
LEAD = (
    'UKRAINE  -  THE WAR IN EUROPE',
    'Record drone night over Russia and Ukraine',
    'Russia said it downed 1,246 drones, 460 aimed at Moscow. Ukraine said '
    '162 launched, 10 civilians killed. Kyiv proposed a Black Sea ceasefire.',
)

GRID = [
    ('SAUDI ARABIA  -  MIDDLE EAST',
     'Missile aimed at Riyadh shot down',
     'Saudi defences downed a Houthi cruise missile aimed at Riyadh.'),
    ('UNITED STATES',
     'Trump doubles down after midterm rebuke',
     'New tariffs on China, Japan, Korea, EU; inflation hit 3.8%.'),
    ('MARKETS  -  ECONOMY',
     'Stocks rally in best week since April 2025',
     'S&P 500 rose 1.6%, Nasdaq 2.3%; Seoul jumped 4.3%.'),
    ('TAIWAN',
     'Taiwan votes yes to nuclear power again',
     'Nuclear power backed 7.4m to 4.6m; China sent 33 warplanes, 8 ships.'),
    ('AFGHANISTAN',
     'Blast beside a school kills 7 pupils',
     'A mining depot blast beside a school killed seven, injured up to 99.'),
    ('AUSTRALIA',
     'Coalition ends 12 years of Labor in Victoria',
     'Wilson, 36, first elected female premier; Carroll lost seat after 123 days'),
    ('KENYA',
     'Cult leader guilty over 123 starvation deaths',
     'Mackenzie guilty of 123 deaths; serving 200 years for 191 murders.'),
    ('FALKLANDS  -  SOUTH AMERICA',
     "Tribunal rejects Argentina's oil bid",
     "Tribunal ruled 18-3; Sea Lion's 1.7bn barrels can be drilled."),
]

FOOTER = ('9 STORIES FROM SATURDAY 28 NOVEMBER 2026  -  '
          'REUTERS, AP, SPA, AAP, CEC, UN')


def _story_h(kick, head, body, col_w):
    """Height of one grid story at the page scales: kicker 2, headline 3,
    body 3. Returned so the row height is the taller of its two stories."""
    h = 14 + 4                       # kicker (7 rows x scale 2) + gap
    h += len(_wrap(head, 3, col_w)) * 26 + 4   # headline, leading 26
    h += len(_wrap(body, 3, col_w)) * 28       # body, leading 28
    return h


def draw_page():
    y = 18
    # Masthead
    _center('THE WORLD', y, 9, INK)
    y += 63 + 6
    _center('Saturday, 28 November 2026', y, 3, ACCENT)
    y += 21 + 6
    _hline(MARGIN, W - MARGIN, y, INK, 3)
    _hline(MARGIN, W - MARGIN, y + 7, INK, 1)
    y += 14

    # Lead story, full width
    _text(LEAD[0], MARGIN, y, 2, ACCENT)
    y += 14 + 4
    lead_head = _wrap(LEAD[1], 4, W - 2 * MARGIN)
    y = _lines_draw(lead_head, MARGIN, y, 4, 35)
    y += 5
    lead_body = _wrap(LEAD[2], 3, W - 2 * MARGIN)
    y = _lines_draw(lead_body, MARGIN, y, 3, 28)
    y += 6
    _hline(MARGIN, W - MARGIN, y, RULE, 2)
    y += 10
    grid_y = y

    # Grid: 2 columns x 4 rows. Each row's height is the taller of its two
    # stories; a fixed gap sits between rows and the divider is drawn in
    # the middle of that gap, so it can never touch a kicker.
    col_w = (W - 2 * MARGIN - 28) // 2
    gap = 12
    rows = []
    for r in range(4):
        a = GRID[2 * r]
        b = GRID[2 * r + 1]
        rows.append(max(_story_h(*a, col_w), _story_h(*b, col_w)))
    row_y = grid_y
    for r in range(4):
        if r:
            # divider in the middle of the gap above this row
            _hline(MARGIN, W - MARGIN, row_y - gap // 2, RULE, 1)
        for i in (0, 1):
            kick, head, body = GRID[2 * r + i]
            cx = MARGIN + i * (col_w + 28)
            cy = row_y
            _text(kick, cx, cy, 2, ACCENT)
            cy += 14 + 4
            hl = _wrap(head, 3, col_w)
            cy = _lines_draw(hl, cx, cy, 3, 26)
            cy += 4
            bl = _wrap(body, 3, col_w)
            _lines_draw(bl, cx, cy, 3, 28)
        row_y += rows[r] + gap
    # vertical rule between the columns, spanning the grid only
    mid_x = MARGIN + col_w + 14
    _rect(mid_x, grid_y, 1, row_y - gap - grid_y, RULE)

    # Footer
    fy = row_y - gap + 4
    _hline(MARGIN, W - MARGIN, fy, INK, 2)
    _center(FOOTER, fy + 10, 2, MUTED)
    return fy + 10 + 14


# ---- PNG writer (struct + zlib) ----
def _png_bytes():
    stride = W * 3
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += _buf[yy * stride:(yy + 1) * stride]

    def _chunk(kind, data):
        head = struct.pack('>I', len(data)) + kind + data
        tail = struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
        return head + tail

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    out = bytearray(b'\x89PNG\r\n\x1a\n')
    out += _chunk(b'IHDR', ihdr)
    out += _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    out += _chunk(b'IEND', b'')
    return bytes(out)


def main():
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(outdir, exist_ok=True)
    bottom = draw_page()
    data = _png_bytes()
    path = os.path.join(outdir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(data)
    print('wrote %s (%d bytes, %dx%d, page bottom %d)' % (path, len(data), W, H, bottom))


if __name__ == '__main__':
    main()
