#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news front page (1024x1024 PNG).

Reads stories.json next to this file and renders a newspaper-style front
page: a dated masthead, six top stories, and a dense two-column list of
the day's remaining stories. Output is deterministic: fixed fonts, fixed
layout, no clock, no randomness, no network.

Run:  python3 generate_image.py            (writes entry.png next to it)
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (250, 247, 240)      # warm newsprint
INK = (24, 24, 24)           # near-black text
NAVY = (18, 38, 66)          # masthead band
GOLD = (212, 172, 13)        # masthead accent
MUTED = (90, 90, 90)         # secondary text
RULE = (180, 175, 165)       # hairline rules

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


TAG_COLORS = {
    "UKRAINE": (26, 82, 118),
    "SYRIA": (146, 43, 33),
    "LEBANON": (146, 43, 33),
    "GAZA": (146, 43, 33),
    "WEST BANK": (146, 43, 33),
    "ISRAEL": (146, 43, 33),
    "SUDAN": (120, 66, 18),
    "MIGRANTS": (120, 66, 18),
    "SAUDI": (120, 66, 18),
    "MYANMAR": (14, 102, 85),
    "MEXICO": (14, 102, 85),
    "NOBEL": (108, 52, 131),
    "ESTONIA": (26, 82, 118),
    "CHIPS": (26, 82, 118),
    "FALKLANDS": (26, 82, 118),
    "EPSTEIN": (60, 60, 60),
    "US": (60, 60, 60),
    "IRAN": (146, 43, 33),
    "MARKETS": (14, 102, 85),
    "CULTURE": (108, 52, 131),
    "CRICKET": (108, 52, 131),
}


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead -------------------------------------------------
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.rectangle([0, 104, W, 108], fill=GOLD)
    f_date = font(FONT_BOLD, 40)
    f_sub = font(FONT_REG, 19)
    d.text((24, 18), data["date"], font=f_date, fill=(255, 255, 255))
    d.text((24, 68), data["subtitle"], font=f_sub, fill=(212, 172, 13))
    badge = "40 STORIES"
    f_badge = font(FONT_BOLD, 18)
    bw = d.textlength(badge, font=f_badge)
    d.rounded_rectangle([W - 24 - bw - 24, 30, W - 24, 74], radius=8,
                        outline=(212, 172, 13), width=2)
    d.text((W - 24 - bw - 12, 40), badge, font=f_badge, fill=(255, 255, 255))

    # ---- frame around the news content below the masthead ---------
    d.rectangle([10, 114, W - 10, H - 10], outline=NAVY, width=2)

    # ---- top stories: 2 columns x 3 rows -------------------------
    top = data["top"]
    x0, y0 = 24, 122
    col_w = (W - 48 - 16) // 2
    row_h = 72
    f_tag = font(FONT_BOLD, 13)
    f_head = font(FONT_BOLD, 20)
    f_det = font(FONT_REG, 14)
    for i, story in enumerate(top):
        col = i % 2
        row = i // 2
        x = x0 + col * (col_w + 16)
        y = y0 + row * row_h
        color = hex_to_rgb(story["color"])
        d.rectangle([x, y + 2, x + 5, y + row_h - 10], fill=color)
        tx = x + 14
        d.text((tx, y), story["tag"], font=f_tag, fill=color)
        head_lines = wrap(d, story["headline"], f_head, col_w - 14)[:1]
        d.text((tx, y + 17), head_lines[0], font=f_head, fill=INK)
        det_lines = wrap(d, story["detail"], f_det, col_w - 14)[:2]
        for j, line in enumerate(det_lines):
            d.text((tx, y + 40 + j * 17), line, font=f_det, fill=MUTED)

    # ---- section label --------------------------------------------
    y = 344
    d.rectangle([24, y, W - 24, y + 1], fill=RULE)
    f_sec = font(FONT_BOLD, 16)
    d.text((24, y + 8), "MORE FROM AROUND THE WORLD", font=f_sec, fill=NAVY)
    d.text((W - 24 - 210, y + 8), "34 MORE STORIES", font=f_sec, fill=MUTED)

    # ---- dense list: 2 columns, 17 stories each ------------------
    dense = data["dense"]
    y0d = 378
    row_h2 = 34
    f_dtag = font(FONT_BOLD, 13)
    f_dtext = font(FONT_REG, 15)
    half = (len(dense) + 1) // 2
    for idx, story in enumerate(dense):
        col = 0 if idx < half else 1
        row = idx if idx < half else idx - half
        x = 24 + col * (col_w + 16)
        y = y0d + row * row_h2
        color = TAG_COLORS.get(story["tag"], (60, 60, 60))
        tag = story["tag"] + "  "
        tw = d.textlength(tag, font=f_dtag)
        d.text((x, y), tag, font=f_dtag, fill=color)
        text_w = col_w - tw
        lines = wrap(d, story["text"], f_dtext, text_w)[:2]
        for j, line in enumerate(lines):
            d.text((x + tw, y + j * 17), line, font=f_dtext, fill=INK)
        d.line([x, y + row_h2 - 6, x + col_w, y + row_h2 - 6],
               fill=(225, 221, 212), width=1)

    # ---- footer ----------------------------------------------------
    y = 968
    d.rectangle([24, y, W - 24, y + 1], fill=RULE)
    f_foot = font(FONT_REG, 13)
    f_note = font(FONT_REG, 12)
    d.text((24, y + 10), data["footer"], font=f_foot, fill=MUTED)
    d.text((24, y + 30), data["note"], font=f_note, fill=MUTED)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
