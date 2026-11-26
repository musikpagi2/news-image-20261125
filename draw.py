#!/usr/bin/env python3
"""Draw the front page for THE WORLD TODAY — Wednesday, 25 November 2026.

Fresh build, drawn in this session from news first reported on 25 Nov 2026.
Output: entry.png, 1024x1024 JPEG.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (178, 34, 34)
GREY = (90, 88, 80)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill=INK, leading=None, align="left", max_w=None):
    if leading is None:
        leading = int(fnt.size * 1.25)
    for line in lines:
        lx = x + (max_w - draw.textlength(line, font=fnt)) / 2 if align == "center" else x
        draw.text((lx, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit_font(draw, text, path, start, max_w):
    size = start
    while size > 10:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return font(path, 10)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

d.rectangle([12, 12, W - 13, H - 13], outline=INK, width=2)
MX = 44
CW = W - 2 * MX  # 936

# ---- Masthead ----
y = 16
mast = fit_font(d, "THE WORLD TODAY", SERIF_B, 68, CW)
y = text_block(d, MX, y, ["THE WORLD TODAY"], mast, align="center", max_w=CW)
y += 3
d.line([(MX, y), (W - MX, y)], fill=INK, width=3)
y += 5
d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
y += 8
date_f = font(SANS_B, 24)
y = text_block(d, MX, y, ["WEDNESDAY, 25 NOVEMBER 2026"], date_f, align="center", max_w=CW)
y += 5
d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
y += 11

# ---- Lead story: Gulf / Riyadh ----
kick = font(SANS_B, 19)
d.text((MX, y), "MIDDLE EAST", font=kick, fill=RED)
y += 24
lead_h = font(SERIF_B, 38)
y = text_block(d, MX, y, wrap(d, "DRONE HITS RIYADH TOWER AS GULF TENSIONS FLARE", lead_h, CW),
               lead_h, leading=44)
y += 5

# ---- Illustration: Riyadh skyline at dusk (own layer, clipped to panel) ----
IX, IY, IW, IH = MX, y, CW, 140
panel = Image.new("RGB", (IW, IH), PAPER)
p = ImageDraw.Draw(panel)
sky_top, sky_bot = (38, 48, 84), (238, 138, 58)
for i in range(IH):
    t = i / IH
    r = int(sky_top[0] + (sky_bot[0] - sky_top[0]) * t)
    g = int(sky_top[1] + (sky_bot[1] - sky_top[1]) * t)
    b = int(sky_top[2] + (sky_bot[2] - sky_top[2]) * t)
    p.line([(0, i), (IW, i)], fill=(r, g, b))
# low sun, upper left
p.ellipse([56, 16, 108, 68], fill=(255, 214, 120))
sil = (26, 24, 30)
base = IH - 34
# skyline blocks of varying heights
for bx, bw, bh in [(0, 90, 44), (96, 70, 66), (172, 110, 52), (288, 64, 74),
                   (620, 84, 48), (712, 96, 66), (816, 60, 44), (882, 54, 60)]:
    p.rectangle([bx, base - bh, bx + bw, base], fill=sil)
# KAFD tower: tall twisted tower right of centre, with lit windows
tx, tw, th = 380, 96, 86
p.polygon([(tx, base), (tx + 14, base - th), (tx + tw - 14, base - th),
           (tx + tw, base)], fill=sil)
p.polygon([(tx + 14, base - th), (tx + tw - 14, base - th),
           (tx + tw - 30, base - th - 12), (tx + 30, base - th - 12)], fill=sil)
for wy in range(base - th + 10, base - 8, 12):
    for wx in range(tx + 12, tx + tw - 18, 16):
        p.rectangle([wx, wy, wx + 7, wy + 5], fill=(255, 205, 110))
# smoke plume above the tower top
for cx, cy, r in [(424, 12, 12), (446, 6, 13),
                  (408, 14, 10), (462, 12, 9)]:
    p.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 146, 140))
# small drone silhouette, upper right, with red light
dx, dy = 760, 40
p.ellipse([dx - 26, dy - 6, dx + 26, dy + 6], fill=sil)
p.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=(255, 60, 50))
p.line([(dx - 34, dy - 10), (dx - 18, dy - 2)], fill=sil, width=2)
p.line([(dx + 18, dy - 2), (dx + 34, dy - 10)], fill=sil, width=2)
# ground
p.rectangle([0, base, IW, IH], fill=(18, 22, 34))
img.paste(panel, (IX, IY))
d.rectangle([IX, IY, IX + IW, IY + IH], outline=INK, width=2)
y = IY + IH + 5
cap_f = font(SERIF_I, 15)
y = text_block(d, MX, y,
               ["Smoke over Riyadh's financial district after a Houthi drone struck its tallest tower."],
               cap_f, fill=GREY)
y += 4
lead_b = font(SERIF, 18)
y = text_block(d, MX, y, wrap(d, "A Houthi drone hit a tower in Riyadh's financial district, "
                                  "injuring 11 people, as the group threatened every Saudi Red "
                                  "Sea port. Washington told Americans to leave Iran after "
                                  "attacks in Bahrain, Kuwait and Riyadh.", lead_b, CW), lead_b, leading=22)
y += 8
d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
y += 9

# ---- Two columns: Trade | Israel ----
col_w = 452
col2_x = MX + col_w + 32
y0 = y
bottoms = []
for cx, kicker, head, body in [
    (MX, "TRADE", "US PROPOSES NEW TARIFFS ON 14 PARTNERS",
     "Washington proposes duties of up to 20% — 45% on some Chinese goods — after an "
     "eight-month probe into excess factory capacity. China, the EU, Japan and South "
     "Korea are among the targets; hearings start in January."),
    (col2_x, "ISRAEL", "JUDGES URGE DROPPING KEY NETANYAHU BRIBERY CASE",
     "Judges in Jerusalem recommended prosecutors drop the most serious of three "
     "corruption cases against caretaker Prime Minister Benjamin Netanyahu, saying "
     "conviction chances were low."),
]:
    cy = y0
    d.text((cx, cy), kicker, font=kick, fill=RED)
    cy += 24
    hf = font(SERIF_B, 24)
    cy = text_block(d, cx, cy, wrap(d, head, hf, col_w), hf, leading=28)
    cy += 4
    bf = font(SERIF, 16)
    cy = text_block(d, cx, cy, wrap(d, body, bf, col_w), bf, leading=19)
    bottoms.append(cy)
y = max(bottoms) + 8
d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
y += 9

# ---- Full-width story: Europe / Poland ----
d.text((MX, y), "EUROPE", font=kick, fill=RED)
y += 24
hf = font(SERIF_B, 27)
y = text_block(d, MX, y, wrap(d, "POLAND TO SET UP NO-FLY ZONE ON UKRAINE BORDER", hf, CW),
               hf, leading=31)
y += 3
bf = font(SERIF, 17)
y = text_block(d, MX, y, wrap(d, "Poland said it will soon create a no-fly zone near its border "
                                  "with Ukraine after several airspace incursions it blamed on "
                                  "Russia — and pressed NATO to shoot down Russian missiles over "
                                  "Ukraine.", bf, CW), bf, leading=20)
y += 8
d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
y += 8

# ---- Briefs ----
brief_f = font(SANS, 15)
briefs = [
    "EGYPT — At least 30 killed as a fuel tanker overturns and burns on Cairo's ring road.",
    "BANGLADESH — Garment workers win a 36% minimum-wage rise after weeks of protests.",
    "SPACE — Pakistan's first astronaut flies to China's Tiangong station aboard Shenzhou-24.",
    "COLOMBIA — Police storm a supermarket in Cartagena and free all hostages.",
    "SUDAN — RSF drone attacks kill 19 in Blue Nile state.",
    "PACIFIC — Solomon Islands signs a security treaty with Australia, limiting China's reach.",
]
for b in briefs:
    d.text((MX + 14, y), "•", font=brief_f, fill=RED)
    y = text_block(d, MX + 34, y, wrap(d, b, brief_f, CW - 30), brief_f, leading=18)
    y += 1
y += 5
d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
y += 6
foot_f = font(SANS, 14)
text_block(d, MX, y, ["THE WORLD TODAY  •  25 NOVEMBER 2026  •  All stories as reported on the day."],
           foot_f, fill=GREY, align="center", max_w=CW)

img.save("entry.png", "JPEG", quality=88, optimize=True)
print("saved entry.png", img.size, "final y:", y)
