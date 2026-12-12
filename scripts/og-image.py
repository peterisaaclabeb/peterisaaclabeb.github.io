"""Make a 1200x630 social share card for a blog post, in the site's terminal style.

Usage (from the repo root):
    py scripts/og-image.py <slug> "<title>" "<one-line subtitle>"

Writes assets/og/<slug>.png. Uses fonts that ship with Windows (Consolas, Segoe UI).
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 630
BG = (12, 11, 9)
PANEL = (21, 19, 15)
CHROME = (18, 16, 16)
LINE = (61, 54, 41)
TEXT = (237, 228, 208)
MUTED = (188, 177, 154)
DIM = (157, 146, 124)
AMBER = (255, 179, 64)
AMBER_DEEP = (216, 145, 58)
GREEN = (159, 216, 147)

FONTS = "C:/Windows/Fonts/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "site.json"), encoding="utf-8") as _f:
    SITE_INFO = json.load(_f)


def font(name, size):
    return ImageFont.truetype(FONTS + name, size)


def wrap(draw, text, fnt, max_w):
    lines, line = [], ""
    for word in text.split():
        test = (line + " " + word).strip()
        if draw.textlength(test, font=fnt) <= max_w:
            line = test
        else:
            lines.append(line)
            line = word
    lines.append(line)
    return lines


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    slug, title, subtitle = sys.argv[1:]

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # terminal window
    x0, y0, x1, y1 = 48, 48, W - 48, H - 48
    d.rounded_rectangle((x0, y0, x1, y1), 14, fill=PANEL, outline=LINE, width=2)
    d.rounded_rectangle((x0 + 1, y0 + 1, x1 - 1, y0 + 56), 13, fill=CHROME)
    d.rectangle((x0 + 1, y0 + 40, x1 - 1, y0 + 56), fill=CHROME)
    d.line((x0, y0 + 56, x1, y0 + 56), fill=LINE, width=2)
    for i in range(3):
        cx = x0 + 34 + i * 28
        if i == 0:
            d.ellipse((cx - 8, y0 + 20, cx + 8, y0 + 36), fill=AMBER_DEEP)
        else:
            d.ellipse((cx - 8, y0 + 20, cx + 8, y0 + 36), outline=LINE, width=2)
    mono_s = font("consola.ttf", 24)
    bar = "peter@cairo: ~/blog"
    d.text(((W - d.textlength(bar, font=mono_s)) / 2, y0 + 15), bar, font=mono_s, fill=DIM)

    # prompt line
    px, py = x0 + 66, y0 + 106
    mono = font("consolab.ttf", 30)
    d.text((px, py), "peter@cairo:~/blog$ ", font=mono, fill=GREEN)
    d.text((px + d.textlength("peter@cairo:~/blog$ ", font=mono), py), "cat " + slug + ".md", font=mono, fill=TEXT)

    # title, shrinking until it fits in 3 lines AND leaves room for the subtitle above the byline
    max_w = x1 - x0 - 132
    ty = py + 70
    fy = y1 - 80  # top of the byline
    sf = font("segoeui.ttf", 30)
    sub_lines = wrap(d, subtitle, sf, max_w)
    for size in (76, 68, 60, 54, 48, 44):
        tf = font("consolab.ttf", size)
        lines = wrap(d, title, tf, max_w)
        lh = int(size * 1.12)
        sy = ty + len(lines) * lh + 22
        room = max(0, (fy - 18 - sy) // 40)  # subtitle lines that fit above the byline
        if len(lines) <= 3 and room >= min(len(sub_lines), 2):
            break
    room = min(room, 2)
    if len(sub_lines) > room and room > 0:  # cut at a word and mark it
        last = sub_lines[room - 1]
        while last and d.textlength(last + "…", font=sf) > max_w:
            last = last.rsplit(" ", 1)[0]
        sub_lines = sub_lines[:room - 1] + [last.rstrip(",.;:") + "…"]
    sub_lines = sub_lines[:room]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i, ln in enumerate(lines):
        gd.text((px, ty + i * lh), ln, font=tf, fill=AMBER + (110,))
    img.paste(glow.filter(ImageFilter.GaussianBlur(10)), (0, 0), glow.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        d.text((px, ty + i * lh), ln, font=tf, fill=AMBER)

    # subtitle
    for i, ln in enumerate(sub_lines):
        d.text((px, sy + i * 40), ln, font=sf, fill=MUTED)

    # footer: avatar + byline
    avatar_path = os.path.join(ROOT, "assets", "peter-avatar.jpg")
    if os.path.exists(avatar_path):
        av = Image.open(avatar_path).convert("RGB").resize((48, 48), Image.LANCZOS)
        d.rectangle((px - 3, fy - 3, px + 51, fy + 51), outline=AMBER, width=2)
        img.paste(av, (px, fy))
        bx = px + 70
    else:
        bx = px
    d.text((bx, fy), SITE_INFO["name"], font=font("segoeuib.ttf", 24), fill=TEXT)
    d.text((bx, fy + 30), SITE_INFO["url"].split("://", 1)[-1].rstrip("/") + "/blog", font=font("consola.ttf", 20), fill=DIM)

    out_dir = os.path.join(ROOT, "assets", "og")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, slug + ".png")
    img.save(out, optimize=True)
    print(out)


if __name__ == "__main__":
    main()
