#!/usr/bin/env python3
"""Render the front page of THE WORLD TODAY for Wednesday, 25 November 2026.

Everything is drawn from scratch with Pillow: masthead, dateline, a lead story
about a drone strike on Riyadh, a dusk skyline illustration, two column stories,
a full-width Europe story, six short briefs and a footer. The result is written
to entry.png (a JPEG-encoded file, 1024x1024, quality 88).
"""

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
MARGIN = 44
CONTENT = PAGE - 2 * MARGIN          # 936 px of usable width
FRAME = 12

PALETTE = {
    "paper": (247, 243, 232),
    "ink": (18, 18, 18),
    "red": (178, 34, 34),
    "grey": (90, 88, 80),
    "dusk_top": (38, 48, 84),
    "dusk_bottom": (238, 138, 58),
    "sun": (255, 214, 120),
    "silhouette": (26, 24, 30),
    "lit_window": (255, 205, 110),
    "smoke": (150, 146, 140),
    "beacon": (255, 60, 50),
    "ground": (18, 22, 34),
}

FONT_FILES = {
    "serif_bold": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "serif_italic": "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
    "sans_bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
}


def load(style, size):
    """Load one of the named faces at the given point size."""
    return ImageFont.truetype(FONT_FILES[style], size)


def split_lines(canvas, text, face, width):
    """Greedy word wrap: pack as many whole words onto each line as fit."""
    lines, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if canvas.textlength(candidate, font=face) <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(canvas, x, y, lines, face, colour, spacing=None, width=None, centred=False):
    """Draw stacked lines of text, returning the y coordinate just below them."""
    if spacing is None:
        spacing = int(face.size * 1.25)
    for line in lines:
        xpos = x
        if centred:
            xpos = x + (width - canvas.textlength(line, font=face)) / 2
        canvas.text((xpos, y), line, font=face, fill=colour)
        y += spacing
    return y


def shrink_to_fit(canvas, text, style, start, width):
    """Largest size at or below `start` (stepping down by 2) that fits `width`."""
    size = start
    while size > 10:
        candidate = load(style, size)
        if canvas.textlength(text, font=candidate) <= width:
            return candidate
        size -= 2
    return load(style, 10)


def rule(canvas, y, weight=1):
    """A horizontal rule across the content width at height y."""
    canvas.line([(MARGIN, y), (PAGE - MARGIN, y)], fill=PALETTE["ink"], width=weight)


# ---------------------------------------------------------------------------
# The day's news, as data. Headlines, kickers and copy are the paper's own.
# ---------------------------------------------------------------------------

MASTHEAD = "THE WORLD TODAY"
DATELINE = "WEDNESDAY, 25 NOVEMBER 2026"

LEAD = {
    "kicker": "MIDDLE EAST",
    "headline": "DRONE HITS RIYADH TOWER AS GULF TENSIONS FLARE",
    "caption": "Smoke over Riyadh's financial district after a Houthi drone struck its tallest tower.",
    "body": (
        "A Houthi drone hit a tower in Riyadh's financial district, "
        "injuring 11 people, as the group threatened every Saudi Red "
        "Sea port. Washington told Americans to leave Iran after "
        "attacks in Bahrain, Kuwait and Riyadh."
    ),
}

COLUMNS = [
    {
        "kicker": "TRADE",
        "headline": "US PROPOSES NEW TARIFFS ON 14 PARTNERS",
        "body": (
            "Washington proposes duties of up to 20% — 45% on some Chinese goods — after an "
            "eight-month probe into excess factory capacity. China, the EU, Japan and South "
            "Korea are among the targets; hearings start in January."
        ),
    },
    {
        "kicker": "ISRAEL",
        "headline": "JUDGES URGE DROPPING KEY NETANYAHU BRIBERY CASE",
        "body": (
            "Judges in Jerusalem recommended prosecutors drop the most serious of three "
            "corruption cases against caretaker Prime Minister Benjamin Netanyahu, saying "
            "conviction chances were low."
        ),
    },
]

EUROPE = {
    "kicker": "EUROPE",
    "headline": "POLAND TO SET UP NO-FLY ZONE ON UKRAINE BORDER",
    "body": (
        "Poland said it will soon create a no-fly zone near its border "
        "with Ukraine after several airspace incursions it blamed on "
        "Russia — and pressed NATO to shoot down Russian missiles over "
        "Ukraine."
    ),
}

BRIEFS = [
    "EGYPT — At least 30 killed as a fuel tanker overturns and burns on Cairo's ring road.",
    "BANGLADESH — Garment workers win a 36% minimum-wage rise after weeks of protests.",
    "SPACE — Pakistan's first astronaut flies to China's Tiangong station aboard Shenzhou-24.",
    "COLOMBIA — Police storm a supermarket in Cartagena and free all hostages.",
    "SUDAN — RSF drone attacks kill 19 in Blue Nile state.",
    "PACIFIC — Solomon Islands signs a security treaty with Australia, limiting China's reach.",
]

FOOTER = "THE WORLD TODAY  •  25 NOVEMBER 2026  •  All stories as reported on the day."


# ---------------------------------------------------------------------------
# Skyline illustration: Riyadh at dusk, drawn on its own layer.
# ---------------------------------------------------------------------------

# Rooftop blocks across the skyline: (left edge, width, height above ground).
BLOCKS = [
    (0, 90, 44), (96, 70, 66), (172, 110, 52), (288, 64, 74),
    (620, 84, 48), (712, 96, 66), (816, 60, 44), (882, 54, 60),
]

# Smoke puffs above the tower: (centre x, centre y, radius).
PUFFS = [(424, 12, 12), (446, 6, 13), (408, 14, 10), (462, 12, 9)]


def skyline_panel(width, height):
    """Paint the dusk skyline: gradient sky, low sun, towers, smoke, drone."""
    panel = Image.new("RGB", (width, height), PALETTE["paper"])
    p = ImageDraw.Draw(panel)
    top, bottom = PALETTE["dusk_top"], PALETTE["dusk_bottom"]
    for row in range(height):
        t = row / height
        shade = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        p.line([(0, row), (width, row)], fill=shade)

    # Low sun, upper left.
    p.ellipse([56, 16, 108, 68], fill=PALETTE["sun"])

    sil = PALETTE["silhouette"]
    ground_line = height - 34
    for left, wide, tall in BLOCKS:
        p.rectangle([left, ground_line - tall, left + wide, ground_line], fill=sil)

    # The financial district's tallest tower, right of centre, with lit windows.
    tx, tw, th = 380, 96, 86
    p.polygon([
        (tx, ground_line), (tx + 14, ground_line - th),
        (tx + tw - 14, ground_line - th), (tx + tw, ground_line),
    ], fill=sil)
    p.polygon([
        (tx + 14, ground_line - th), (tx + tw - 14, ground_line - th),
        (tx + tw - 30, ground_line - th - 12), (tx + 30, ground_line - th - 12),
    ], fill=sil)
    for wy in range(ground_line - th + 10, ground_line - 8, 12):
        for wx in range(tx + 12, tx + tw - 18, 16):
            p.rectangle([wx, wy, wx + 7, wy + 5], fill=PALETTE["lit_window"])

    # Smoke rising from the tower top.
    for cx, cy, r in PUFFS:
        p.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PALETTE["smoke"])

    # Small drone silhouette, upper right, with a red light.
    dx, dy = 760, 40
    p.ellipse([dx - 26, dy - 6, dx + 26, dy + 6], fill=sil)
    p.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=PALETTE["beacon"])
    p.line([(dx - 34, dy - 10), (dx - 18, dy - 2)], fill=sil, width=2)
    p.line([(dx + 18, dy - 2), (dx + 34, dy - 10)], fill=sil, width=2)

    # Dark ground along the bottom of the panel.
    p.rectangle([0, ground_line, width, height], fill=PALETTE["ground"])
    return panel


# ---------------------------------------------------------------------------
# Page layout.
# ---------------------------------------------------------------------------

def kicker_headline_body(canvas, x, y, story, head_size, head_lead, body_size, body_lead, width, head_gap=4):
    """A kicker line, a wrapped headline and a wrapped body paragraph."""
    kicker_face = load("sans_bold", 19)
    canvas.text((x, y), story["kicker"], font=kicker_face, fill=PALETTE["red"])
    y += 24
    head_face = load("serif_bold", head_size)
    y = draw_lines(canvas, x, y, split_lines(canvas, story["headline"], head_face, width),
                   head_face, PALETTE["ink"], spacing=head_lead)
    y += head_gap
    body_face = load("serif", body_size)
    y = draw_lines(canvas, x, y, split_lines(canvas, story["body"], body_face, width),
                   body_face, PALETTE["ink"], spacing=body_lead)
    return y


def main():
    page = Image.new("RGB", (PAGE, PAGE), PALETTE["paper"])
    pen = ImageDraw.Draw(page)
    pen.rectangle([FRAME, FRAME, PAGE - FRAME - 1, PAGE - FRAME - 1],
                  outline=PALETTE["ink"], width=2)

    # ---- Masthead ----
    y = 16
    masthead = shrink_to_fit(pen, MASTHEAD, "serif_bold", 68, CONTENT)
    y = draw_lines(pen, MARGIN, y, [MASTHEAD], masthead, PALETTE["ink"],
                   width=CONTENT, centred=True)
    y += 3
    rule(pen, y, weight=3)
    y += 5
    rule(pen, y)
    y += 8
    dateline = load("sans_bold", 24)
    y = draw_lines(pen, MARGIN, y, [DATELINE], dateline, PALETTE["ink"],
                   width=CONTENT, centred=True)
    y += 5
    rule(pen, y)
    y += 11

    # ---- Lead story: kicker + headline ----
    kicker_face = load("sans_bold", 19)
    pen.text((MARGIN, y), LEAD["kicker"], font=kicker_face, fill=PALETTE["red"])
    y += 24
    lead_head = load("serif_bold", 38)
    y = draw_lines(pen, MARGIN, y, split_lines(pen, LEAD["headline"], lead_head, CONTENT),
                   lead_head, PALETTE["ink"], spacing=44)
    y += 5

    # ---- Skyline illustration ----
    pic_h = 140
    picture = skyline_panel(CONTENT, pic_h)
    page.paste(picture, (MARGIN, y))
    pen.rectangle([MARGIN, y, MARGIN + CONTENT, y + pic_h],
                  outline=PALETTE["ink"], width=2)
    y = y + pic_h + 5
    caption_face = load("serif_italic", 15)
    y = draw_lines(pen, MARGIN, y, [LEAD["caption"]], caption_face, PALETTE["grey"])
    y += 4
    lead_body = load("serif", 18)
    y = draw_lines(pen, MARGIN, y, split_lines(pen, LEAD["body"], lead_body, CONTENT),
                   lead_body, PALETTE["ink"], spacing=22)
    y += 8
    rule(pen, y)
    y += 9

    # ---- Two columns: Trade | Israel ----
    col_w = 452
    col2_x = MARGIN + col_w + 32
    ends = []
    for xpos, story in zip((MARGIN, col2_x), COLUMNS):
        ends.append(kicker_headline_body(pen, xpos, y, story, 24, 28, 16, 19, col_w))
    y = max(ends) + 8
    rule(pen, y)
    y += 9

    # ---- Full-width story: Europe / Poland ----
    y = kicker_headline_body(pen, MARGIN, y, EUROPE, 27, 31, 17, 20, CONTENT, head_gap=3)
    y += 8
    rule(pen, y)
    y += 8

    # ---- Briefs ----
    brief_face = load("sans", 15)
    for item in BRIEFS:
        pen.text((MARGIN + 14, y), "•", font=brief_face, fill=PALETTE["red"])
        y = draw_lines(pen, MARGIN + 34, y, split_lines(pen, item, brief_face, CONTENT - 30),
                       brief_face, PALETTE["ink"], spacing=18)
        y += 1
    y += 5
    rule(pen, y)
    y += 6
    foot_face = load("sans", 14)
    draw_lines(pen, MARGIN, y, [FOOTER], foot_face, PALETTE["grey"],
               width=CONTENT, centred=True)

    page.save("entry.png", "JPEG", quality=88, optimize=True)
    print("saved entry.png", page.size, "final y:", y)


if __name__ == "__main__":
    main()
