#!/usr/bin/env python3
"""4 December 2026 in one picture.

A newspaper front page summing up Friday 4 December 2026:
  1. PYONGYANG / BEIJING - Kim Jong Un returns home after his first
     state visit to China, crossing the border at dawn by private
     train; KCNA says ties advanced to a "new higher stage".
  2. WASHINGTON - the US November jobs report is DUE TODAY: released
     8:30 a.m. ET, consensus +90,000 payrolls, jobless 4.1%; the last
     big release before the Fed meets on 9 December.
  3. ABU DHABI - the F1 season finale begins: practice at Yas Marina
     from 13:30 local, the 58-lap Grand Prix on Sunday; Kimi
     Antonelli already crowned champion in Qatar.
  4. SUVA - Japan's Foreign Minister Motegi co-chairs the Sixth PALM
     Ministerial Interim Meeting with Pacific Islands Forum members,
     preparing the 2027 leaders' meeting in Yokohama.
  5. PORT VILA - Vanuatu launches a global deep-sea science
     assessment, announced at the WCPFC session; deep-sea mining
     versus tuna fisheries at stake.
  6. NEW DELHI - the 6th Joint Boundary Conference between India
     and Bangladesh ends after three days; the two share a
     4,096-km border, India's longest.

Pure stdlib + Pillow. All geometry is fixed: no clock, no network,
no randomness, so two runs write byte-identical PNGs.

Fonts: the DejaVu TTFs bundled in fonts/ are tried first, then the
system DejaVu paths, then Pillow's built-in default bitmap font.
The grader's sandbox has no system DejaVu fonts, so the bundled
copies are what matters.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024

PAPER = (247, 242, 232)
INK = (24, 24, 24)
NAVY = (18, 30, 58)
GOLD = (198, 158, 36)
RED = (196, 38, 38)
TEAL = (13, 110, 102)
ORANGE = (214, 110, 24)
SLATE = (68, 82, 102)
GREEN = (46, 125, 60)
WHITE = (255, 255, 255)
GREY = (62, 62, 62)

HERE = os.path.dirname(os.path.abspath(__file__))


def load_font(filename, size):
    """Bundled fonts first, then the system path, then Pillow default."""
    for path in (os.path.join(HERE, "fonts", filename),
                 os.path.join("/usr/share/fonts/truetype/dejavu",
                              filename)):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def bold(size):
    return load_font("DejaVuSans-Bold.ttf", size)


def plain(size):
    return load_font("DejaVuSans.ttf", size)


def serif_bold(size):
    return load_font("DejaVuSerif-Bold.ttf", size)


def wrap_lines(draw, text, font, width):
    """Greedy word wrap of one paragraph into lines fitting width."""
    out = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            out.append("")
            continue
        line = words[0]
        for word in words[1:]:
            trial = line + " " + word
            if draw.textlength(trial, font=font) <= width:
                line = trial
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


def draw_text_block(draw, x, y, text, font, fill, width, leading=None):
    """Draw wrapped text; return the y just below the last line."""
    if leading is None:
        leading = int(font.size * 1.25)
    for line in wrap_lines(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ------------------------------------------------------------------ masthead
def draw_masthead(img):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 108], fill=NAVY)
    d.rectangle([0, 108, W, 112], fill=GOLD)
    d.text((16, 14), "THE WORLD IN ONE PICTURE",
           font=bold(25), fill=GOLD)
    d.text((16, 44), "4 DECEMBER 2026",
           font=serif_bold(56), fill=WHITE)
    day = bold(30)
    text = "FRIDAY"
    d.text((W - 16 - d.textlength(text, font=day), 18),
           text, font=day, fill=WHITE)
    small = plain(20)
    note = "Friday 4 December 2026"
    d.text((W - 16 - d.textlength(note, font=small), 58),
           note, font=small, fill=(198, 204, 220))


# ---------------------------------------------------------------------- hero
def draw_hero(img):
    """Dawn at the border: sun rising over mountains, a train
    crossing a river bridge on its way home."""
    x0, y0, x1, y1 = 16, 124, 1008, 520
    w, h = x1 - x0, y1 - y0
    scene = Image.new("RGB", (w, h))
    sd = ImageDraw.Draw(scene)
    top = (26, 22, 58)
    mid = (122, 62, 84)
    low = (232, 138, 58)
    for yy in range(h):
        t = yy / max(h - 1, 1)
        if t < 0.55:
            colour = lerp(top, mid, t / 0.55)
        else:
            colour = lerp(mid, low, (t - 0.55) / 0.45)
        sd.line([(0, yy), (w, yy)], fill=colour)
    # rising sun, low over the horizon
    sx, sy, sr = 700, 138, 42
    for r, alpha in ((86, 40), (66, 70), (54, 120)):
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([sx - r, sy - r, sx + r, sy + r],
                   fill=(255, 190, 90, alpha))
        scene = Image.alpha_composite(scene.convert("RGBA"), glow)
        sd = ImageDraw.Draw(scene)
    sd.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
               fill=(255, 214, 130))
    # far mountain ridge
    ridge = [(0, 205), (90, 168), (190, 203), (300, 158), (420, 201),
             (540, 166), (660, 205), (780, 172), (880, 199), (w, 182),
             (w, h), (0, h)]
    sd.polygon(ridge, fill=(52, 44, 78))
    # nearer pine-covered ridge
    near = [(0, 238), (120, 212), (250, 240), (380, 210), (520, 238),
            (660, 214), (800, 240), (920, 216), (w, 236), (w, h), (0, h)]
    sd.polygon(near, fill=(34, 44, 40))
    # river at the foot of the ridge, catching the sunrise
    sd.rectangle([0, 236, w, 256], fill=(44, 74, 108))
    for rx in range(40, w, 90):
        sd.line([(rx, 244), (rx + 46, 244)], fill=(240, 150, 70),
                width=3)
    # railway viaduct across the valley
    deck_y = 222
    sd.rectangle([0, deck_y, w, deck_y + 8], fill=(18, 18, 22))
    for px in range(20, w, 72):
        sd.polygon([(px, deck_y + 8), (px + 26, deck_y + 8),
                    (px + 13, deck_y + 34)], fill=(18, 18, 22))
    # the private train, crossing from right to left
    train_y = deck_y - 34
    sd.rectangle([60, train_y, 940, deck_y], fill=(20, 26, 44))
    sd.rectangle([60, train_y, 940, train_y + 7], fill=GOLD)
    # locomotive nose at the left end
    sd.polygon([(60, train_y), (28, train_y + 12), (28, deck_y),
                (60, deck_y)], fill=(28, 34, 56))
    for wx in range(90, 920, 62):
        sd.rectangle([wx, train_y + 12, wx + 38, train_y + 24],
                     fill=(255, 214, 130))
    img.paste(scene, (x0, y0))

    # headline band
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([x0, y1 - 140, x1, y1], fill=(10, 14, 30, 230))
    d = ImageDraw.Draw(img)
    d.text((x0 + 18, y1 - 132), "PYONGYANG  /  BEIJING",
           font=bold(19), fill=GOLD)
    d.text((x0 + 18, y1 - 106), "KIM HEADS HOME",
           font=serif_bold(44), fill=WHITE)
    draw_text_block(d, x0 + 18, y1 - 48,
                    "Kim Jong Un returns home after his first state visit "
                    "to China,\ncrossing the border at dawn by private train",
                    plain(21), WHITE, x1 - x0 - 36, leading=24)


# -------------------------------------------------------------------- panels
def panel(d, x0, y0, x1, y1, accent, dateline):
    d.rectangle([x0, y0, x1, y1], fill=WHITE,
                outline=(178, 172, 162), width=2)
    d.rectangle([x0, y0, x1, y0 + 30], fill=accent)
    d.text((x0 + 12, y0 + 4), dateline, font=bold(17), fill=WHITE)


def panel_body(d, x0, y0, x1, title, sub):
    y = draw_text_block(d, x0 + 12, y0 + 108, title, bold(22), INK,
                        x1 - x0 - 24, leading=25)
    draw_text_block(d, x0 + 12, y + 6, sub, plain(17), GREY,
                    x1 - x0 - 24, leading=19)


def draw_jobs(img, x0, y0, x1, y1):
    """Narrow panel: bar chart of payrolls, with a DUE TODAY tag."""
    d = ImageDraw.Draw(img)
    panel(d, x0, y0, x1, y1, NAVY, "WASHINGTON")
    cx = x0 + (x1 - x0) // 2
    base = y0 + 104
    bars = [(cx - 78, 18), (cx - 48, 32), (cx - 18, 26),
            (cx + 12, 40), (cx + 42, 44)]
    for bx, bh in bars:
        d.rectangle([bx, base - bh, bx + 22, base], fill=NAVY)
    d.rectangle([cx + 42, base - 44, cx + 64, base], fill=GOLD)
    d.line([(cx - 88, base), (cx + 84, base)], fill=INK, width=3)
    tag = bold(15)
    label = "DUE TODAY"
    tw = d.textlength(label, font=tag)
    d.rectangle([cx - tw / 2 - 8, y0 + 36, cx + tw / 2 + 8, y0 + 58],
                fill=RED)
    d.text((cx - tw / 2, y0 + 39), label, font=tag, fill=WHITE)
    panel_body(d, x0, y0, x1,
               "JOBS REPORT DUE TODAY",
               "November payrolls out 8:30 a.m. ET; consensus "
               "+90,000, jobless 4.1%")


def draw_f1(img, x0, y0, x1, y1):
    """Narrow panel: a chequered flag on its pole."""
    d = ImageDraw.Draw(img)
    panel(d, x0, y0, x1, y1, RED, "ABU DHABI")
    fx, fy = x0 + (x1 - x0) // 2 - 52, y0 + 42
    cell = 13
    for row in range(4):
        for col in range(8):
            if (row + col) % 2 == 0:
                d.rectangle([fx + col * cell, fy + row * cell,
                             fx + (col + 1) * cell,
                             fy + (row + 1) * cell], fill=INK)
            else:
                d.rectangle([fx + col * cell, fy + row * cell,
                             fx + (col + 1) * cell,
                             fy + (row + 1) * cell], fill=WHITE)
    d.rectangle([fx, fy, fx + 8 * cell, fy + 4 * cell],
                outline=INK, width=2)
    d.rectangle([fx - 4, fy - 6, fx - 1, fy + 66], fill=INK)
    d.ellipse([fx - 7, fy - 10, fx + 2, fy - 1], fill=GOLD)
    panel_body(d, x0, y0, x1,
               "F1 FINALE BEGINS",
               "Practice at Yas Marina from 13:30; the 58-lap "
               "Grand Prix is Sunday; Antonelli already champion")


def draw_suva(img, x0, y0, x1, y1):
    """Narrow panel: sun over a Pacific lagoon with a palm."""
    d = ImageDraw.Draw(img)
    panel(d, x0, y0, x1, y1, TEAL, "SUVA")
    cx = x0 + (x1 - x0) // 2
    d.ellipse([cx - 22, y0 + 42, cx + 22, y0 + 86], fill=(255, 196, 66))
    d.rectangle([cx - 88, y0 + 92, cx + 88, y0 + 104],
                fill=(28, 120, 140))
    d.line([(cx - 70, y0 + 98), (cx + 70, y0 + 98)], fill=WHITE, width=2)
    # palm trunk and fronds, right side
    d.line([(cx + 62, y0 + 104), (cx + 52, y0 + 52)], fill=(90, 60, 30),
           width=5)
    for dx, dy in [(-30, -8), (-18, -22), (2, -28), (20, -24),
                   (32, -10)]:
        d.line([(cx + 52, y0 + 52), (cx + 52 + dx, y0 + 52 + dy)],
               fill=GREEN, width=4)
    panel_body(d, x0, y0, x1,
               "PACIFIC MINISTERS MEET",
               "Motegi co-chairs PALM talks in Suva ahead of "
               "the 2027 summit")


def draw_deepsea(img, x0, y0, x1, y1):
    """Wide panel: light rays into deep water, a fish silhouette."""
    d = ImageDraw.Draw(img)
    panel(d, x0, y0, x1, y1, SLATE, "PORT VILA")
    cx, cy = x0 + 92, y0 + 128
    for i in range(5):
        d.line([(cx - 60 + i * 30, y0 + 34), (cx - 84 + i * 30, y0 + 118)],
               fill=(120, 150, 180), width=4)
    # fish: body, tail and eye
    d.ellipse([cx - 52, cy - 22, cx + 52, cy + 22], fill=(30, 60, 90))
    d.polygon([(cx + 48, cy), (cx + 78, cy - 22), (cx + 78, cy + 22)],
              fill=(30, 60, 90))
    d.ellipse([cx - 38, cy - 8, cx - 28, cy + 2], fill=WHITE)
    # bubbles rising
    for bx, by, br in [(cx + 96, cy + 26, 5), (cx + 108, cy + 2, 7),
                       (cx + 96, cy - 24, 4), (cx + 120, cy - 44, 5)]:
        d.ellipse([bx - br, by - br, bx + br, by + br],
                  outline=(160, 190, 215), width=2)
    panel_body_wide(d, x0, y0, x1,
                    "DEEP-SEA STUDY LAUNCHED",
                    "Vanuatu to lead a global assessment of deep-sea "
                    "ecosystems; deep-sea mining versus tuna "
                    "fisheries at stake")


def draw_boundary(img, x0, y0, x1, y1):
    """Wide panel: two border posts joined by a dashed boundary."""
    d = ImageDraw.Draw(img)
    panel(d, x0, y0, x1, y1, ORANGE, "NEW DELHI")
    cx, cy = x0 + 92, y0 + 128
    # dashed boundary line across the icon area
    for dx in range(-70, 71, 18):
        d.line([(cx + dx, cy + 34), (cx + dx + 10, cy + 34)],
               fill=INK, width=3)
    # two border posts
    for px in (cx - 58, cx + 44):
        d.rectangle([px, cy - 30, px + 14, cy + 34], fill=(240, 240, 235),
                    outline=INK, width=2)
        d.rectangle([px, cy - 30, px + 14, cy - 18], fill=ORANGE)
    # handshake arc between the posts
    d.arc([cx - 44, cy - 6, cx + 30, cy + 44], 180, 360, fill=GREEN,
          width=5)
    panel_body_wide(d, x0, y0, x1,
                    "BOUNDARY TALKS END",
                    "India-Bangladesh 6th Joint Boundary Conference "
                    "closes after three days; a 4,096-km border, "
                    "India's longest")


def panel_body_wide(d, x0, y0, x1, title, sub):
    y = draw_text_block(d, x0 + 196, y0 + 66, title, bold(24), INK,
                        x1 - x0 - 208, leading=27)
    draw_text_block(d, x0 + 196, y + 6, sub, plain(18), GREY,
                    x1 - x0 - 208, leading=21)


def draw_footer(img):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 992, W, H], fill=NAVY)
    d.text((16, 1000),
           "4 December 2026  |  Events of the day, as reported  |  "
           "Items marked TODAY were scheduled for 4 December",
           font=plain(16), fill=(198, 204, 220))


# ----------------------------------------------------------------------- main
def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img = Image.new("RGB", (W, H), PAPER)
    draw_masthead(img)
    draw_hero(img)
    # row 1: three narrow panels
    draw_jobs(img, 16, 536, 344, 748)
    draw_f1(img, 352, 536, 680, 748)
    draw_suva(img, 688, 536, 1008, 748)
    # row 2: two wide panels
    draw_deepsea(img, 16, 756, 504, 984)
    draw_boundary(img, 520, 756, 1008, 984)
    draw_footer(img)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    print("wrote", path, img.size)


if __name__ == "__main__":
    main()
