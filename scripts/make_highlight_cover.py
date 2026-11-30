"""Instagram highlight covers for the series «تمرين العضلة» (owner, 2026-11-30): 1080x1920, a simple machine/
dumbbell icon drawn here (no logos), centred in the circle Instagram shows. Writes assets/highlights/*.jpg."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/highlights"
W, H = 1080, 1920
CX, CY = W // 2, H // 2
AMBER = (242, 169, 59)
INK = (14, 22, 26)
TEAL = (18, 58, 64)
WHITE = (255, 255, 255)


def machine(d: ImageDraw.ImageDraw, k: int, colour, hole) -> None:
    """A gym machine's weight stack: two guide rods, a pulley on top, the cable, a stack of plates and the pin
    (the series is machines only, so no dumbbell)."""
    def box(x0, y0, x1, y1, fill, r=0):
        d.rounded_rectangle([(CX + x0) * k, (CY + y0) * k, (CX + x1) * k, (CY + y1) * k], radius=r * k, fill=fill)

    box(-150, -205, -132, 215, colour, 6)               # guide rods
    box(132, -205, 150, 215, colour, 6)
    box(-170, -225, 170, -195, colour, 10)               # top bar
    d.ellipse([(CX - 40) * k, (CY - 262) * k, (CX + 40) * k, (CY - 182) * k], fill=colour)   # pulley
    d.ellipse([(CX - 14) * k, (CY - 236) * k, (CX + 14) * k, (CY - 208) * k], fill=hole)
    box(-5, -190, 5, -40, colour)                        # cable down to the stack
    for i in range(6):                                   # plates
        y = -30 + i * 42
        box(-118, y, 118, y + 34, colour, 6)
    box(-150, 215, 150, 240, colour, 8)                  # base
    d.ellipse([(CX + 40) * k, (CY + 62) * k, (CX + 64) * k, (CY + 86) * k], fill=hole)          # pin hole
    box(40, 69, 110, 79, hole, 4)                        # pin


def cover(bg_top, bg_bottom, ring, icon, name: str) -> Path:
    k = 3
    img = Image.new("RGB", (W * k, H * k))
    d = ImageDraw.Draw(img)
    for y in range(H * k):
        t = y / (H * k)
        d.line([(0, y), (W * k, y)], fill=tuple(int(bg_top[i] + (bg_bottom[i] - bg_top[i]) * t) for i in range(3)))
    r = 330
    d.ellipse([(CX - r) * k, (CY - r) * k, (CX + r) * k, (CY + r) * k], outline=ring, width=14 * k)
    machine(d, k, icon, bg_bottom)
    img = img.resize((W, H), Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    img.save(path, quality=95)
    return path


def main() -> None:
    print(cover(INK, TEAL, AMBER, AMBER, "series_cover_dark.jpg"))
    print(cover(AMBER, (226, 140, 40), INK, INK, "series_cover_amber.jpg"))


if __name__ == "__main__":
    main()
