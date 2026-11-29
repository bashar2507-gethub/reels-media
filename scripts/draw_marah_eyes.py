"""Draw Marah's two glowing white eyes on a frame where the image model left her face blank.

    python scripts/draw_marah_eyes.py in.jpg out.jpg X1,Y1 X2,Y2   (eye centres in pixels)
"""
import sys
from PIL import Image, ImageDraw, ImageFilter
src, out, *pts = sys.argv[1:]
im = Image.open(src).convert("RGB")
k = 4
layer = Image.new("RGBA", (im.width * k, im.height * k), (0, 0, 0, 0))
glow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
d, g = ImageDraw.Draw(layer), ImageDraw.Draw(glow)
for p in pts:
    x, y = (float(v) * k for v in p.split(","))
    rx, ry = 7.5 * k, 8.5 * k
    g.ellipse([x - rx * 1.8, y - ry * 1.8, x + rx * 1.8, y + ry * 1.8], fill=(255, 255, 255, 70))
    d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(255, 255, 255, 255), outline=(20, 22, 30, 255), width=int(1.6 * k))
glow = glow.filter(ImageFilter.GaussianBlur(6 * k))
glow.alpha_composite(layer)
glow = glow.resize(im.size, Image.LANCZOS)
base = im.convert("RGBA"); base.alpha_composite(glow)
base.convert("RGB").save(out, quality=95)
