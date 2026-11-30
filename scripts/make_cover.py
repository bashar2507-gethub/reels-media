"""A designed cover for a Reel (owner, 2026-11-30, first r031): the character on the exercise, a dark fade top and
bottom, the series badge, a big two-line title and a short line, all inside the 4:5 grid crop (y 285-1635) so the
Instagram profile grid and YouTube show the whole title.

    python scripts/make_cover.py --image images/elevenlabs/r031_chestpress_end_b.png \
        --badge "تمرين العضلة · 1" --title "تمرين الصدر" --title2 "3 أجهزة تكفيك" \
        --line "3 مجموعات × 8–12 تكرار" --drop 260 --out reels/r031/r031-cover-designed.jpg
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from make_gear_stories import font  # noqa: E402

W, H = 1080, 1920
AMBER = (242, 169, 59)
INK = (14, 22, 26)
WHITE = (255, 255, 255)


def cover_fit(img: Image.Image, drop: int = 0) -> Image.Image:
    """Fill the frame; `drop` moves the picture down so the title clears the character's head, and the space
    above is filled with a blurred, darkened copy."""
    s = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    pic = img.crop((x, y, x + W, y + H))
    if not drop:
        return pic
    bg = pic.resize((W * 2, H * 2)).crop((W // 2, 0, W // 2 + W, H)).filter(ImageFilter.GaussianBlur(30))
    moved = Image.new("RGB", (W, H))
    moved.paste(pic, (0, drop))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for y in range(drop, H):
        md.line([(0, y), (W, y)], fill=min(255, int(255 * (y - drop) / 220)))
    return Image.composite(moved, bg, mask)


def text_w(d, t, f):
    b = d.textbbox((0, 0), t, font=f, direction="rtl", language="ar")
    return b, b[2] - b[0], b[3] - b[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--badge", default="")
    ap.add_argument("--title", required=True)
    ap.add_argument("--title2", default="")
    ap.add_argument("--line", default="")
    ap.add_argument("--drop", type=int, default=0, help="move the picture down (px) to clear the title")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    base = cover_fit(Image.open(a.image).convert("RGB"), a.drop).convert("RGBA")
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(H):                      # dark top (title) and bottom (line), clear middle (the character)
        top = max(0.0, 1 - y / 760) ** 1.4 * 235
        bot = max(0.0, (y - 1380) / 540) ** 1.6 * 230
        sd.line([(0, y), (W, y)], fill=INK + (int(max(top, bot)),))
    base.alpha_composite(shade)
    d = ImageDraw.Draw(base)

    y = 300
    if a.badge:                             # amber pill with the series name
        f = font("ExtraBold", 40)
        b, w, h = text_w(d, a.badge, f)
        x0 = (W - w) / 2 - 34
        d.rounded_rectangle([x0, y, x0 + w + 68, y + h + 30], radius=(h + 30) // 2, fill=AMBER)
        d.text((x0 + 34 - b[0], y + 15 - b[1]), a.badge, font=f, fill=INK, direction="rtl", language="ar")
        y += h + 30 + 34
    for text, size, colour in ((a.title, 150, WHITE), (a.title2, 96, AMBER)):
        if not text:
            continue
        f = font("Black", size)
        while text_w(d, text, f)[1] > 980 and f.size > 60:
            f = font("Black", f.size - 6)
        b, w, h = text_w(d, text, f)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).text(((W - w) / 2 - b[0], y - b[1]), text, font=f, fill=(0, 0, 0, 200),
                                  direction="rtl", language="ar", stroke_width=14, stroke_fill=(0, 0, 0, 200))
        base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(base)
        d.text(((W - w) / 2 - b[0], y - b[1]), text, font=f, fill=colour, direction="rtl", language="ar",
               stroke_width=4, stroke_fill=INK)
        y += h + 30
    if a.line:
        f = font("ExtraBold", 54)
        b, w, h = text_w(d, a.line, f)
        yl = 1520
        d.rounded_rectangle([(W - w) / 2 - 36, yl - 18, (W + w) / 2 + 36, yl + h + 22], radius=24,
                            fill=(14, 22, 26, 210), outline=AMBER, width=4)
        d.text(((W - w) / 2 - b[0], yl - b[1]), a.line, font=f, fill=WHITE, direction="rtl", language="ar")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(out, quality=92)
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
