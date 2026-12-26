#!/usr/bin/env python3
"""make_icon.py: draws assets/psxrecomp.png and .ico (needs Pillow). Our own drawing: an R in four parts that float apart, on a night sky.
Nothing in it comes from the game. The runtime looks for these two file names."""
import os
from PIL import Image, ImageDraw, ImageFilter
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets'); N = 2048
def shade(top, bottom):
    g = Image.new('RGB', (1, N)); [g.putpixel((0, y), tuple(int(a + (b - a) * y / N) for a, b in zip(top, bottom))) for y in range(N)]
    return g.resize((N, N))
def mask(draw):
    m = Image.new('L', (N, N), 0); draw(ImageDraw.Draw(m)); return m
def letter(d):
    d.rounded_rectangle((560, 470, 800, 1130), 110, fill=255)                                   # the stem
    d.rounded_rectangle((560, 1210, 800, 1600), 110, fill=255)                                  # its foot
    d.pieslice((760, 470, 1480, 1190), -90, 90, fill=255); d.rounded_rectangle((890, 470, 1100, 1190), 60, fill=255); d.rectangle((1000, 470, 1121, 1190), fill=255)
    d.ellipse((960, 690, 1260, 970), fill=0)                                                    # the bowl
    d.line((1120, 1330, 1370, 1500), fill=255, width=230); [d.ellipse((x - 115, y - 115, x + 115, y + 115), fill=255) for x, y in ((1120, 1330), (1370, 1500))]    # the leg
im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); tile = mask(lambda d: d.rounded_rectangle((90, 90, N - 90, N - 90), 420, fill=255))
im.paste(shade((44, 26, 110), (16, 104, 122)), (0, 0), tile)
d = ImageDraw.Draw(im)
for x, y, r in ((420, 420, 22), (1640, 380, 30), (1730, 860, 18), (330, 980, 20), (1560, 1720, 24), (420, 1700, 16), (1050, 290, 16)): d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 190, 255))
m = mask(letter); dark = Image.new('RGBA', (N, N), (8, 10, 40, 0)); dark.putalpha(Image.composite(m, Image.new('L', (N, N), 0), tile).filter(ImageFilter.GaussianBlur(26)).point(lambda v: v * 7 // 10))
im.alpha_composite(dark, (0, 34)); im.paste(shade((255, 226, 110), (240, 110, 60)), (0, 0), m)
im.resize((512, 512), Image.LANCZOS).save(f'{W}/psxrecomp.png', optimize=True)
im.resize((256, 256), Image.LANCZOS).save(f'{W}/psxrecomp.ico', sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
