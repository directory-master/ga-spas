#!/usr/bin/env python3
"""Generate UnwindMap brand images: PWA/app icons + favicons (repo root) and the
og-default share card. Also re-stamps the wordmark on images/og-cover.jpg.

    python3 scripts/make-icons.py

Wordmark = "Unwind" (cream) + "Map" (gold) on the forest gradient, with a gold
rule. Tiny sizes (<= 48px) use a "U" monogram so they stay legible.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
IMG = os.path.join(ROOT, 'images')
FOREST_TOP = (58, 74, 55)
FOREST_BOT = (28, 37, 28)
CREAM = (246, 241, 233)
GOLD = (201, 162, 75)
SAGE = (139, 154, 126)

SERIF_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
SERIF = "/System/Library/Fonts/Supplemental/Georgia.ttf"


def font(path, size):
    return ImageFont.truetype(path, max(8, int(size)))


def gradient(w, h):
    col = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        col.putpixel((0, y), tuple(int(a * (1 - t) + b * t) for a, b in zip(FOREST_TOP, FOREST_BOT)))
    return col.resize((w, h))


def fit(text, path, target_w):
    s = 8
    while font(path, s + 2).getlength(text) < target_w and s < 4000:
        s += 2
    return font(path, s)


def wordmark(d, cx, cy, target_w, rule=True):
    """Draw Unwind(cream)+Map(gold) centred on (cx, cy); returns font."""
    f = fit("UnwindMap", SERIF_BOLD, target_w)
    segs = [("Unwind", CREAM), ("Map", GOLD)]
    total = sum(f.getlength(t) for t, _ in segs)
    x = cx - total / 2
    for t, color in segs:
        d.text((x, cy), t, font=f, fill=color, anchor="lm")
        x += f.getlength(t)
    if rule:
        rw = total * 0.92
        rx = cx - rw / 2
        ry = cy + f.size * 0.55
        d.rounded_rectangle([rx, ry, rx + rw, ry + max(2, f.size * 0.06)], radius=f.size * 0.03, fill=GOLD)
    return f


def icon(size, pad=0.80):
    img = gradient(size, size)
    d = ImageDraw.Draw(img)
    if size <= 48:
        f = fit("U", SERIF_BOLD, size * 0.55)
        d.text((size / 2, size * 0.47), "U", font=f, fill=CREAM, anchor="mm")
        r = max(1.5, size * 0.07)
        d.ellipse([size * 0.72 - r, size * 0.70 - r, size * 0.72 + r, size * 0.70 + r], fill=GOLD)
        return img
    wordmark(d, size / 2, size * 0.52, size * pad)
    if size >= 96:
        ef = font(SERIF_BOLD, size * 0.06)
        d.text((size / 2, size * 0.31), "G E O R G I A", font=ef, fill=SAGE, anchor="mm")
    return img


def save(img, name):
    img.save(os.path.join(ROOT, name), "PNG")
    print("wrote", name)


for s in (36, 48, 72, 96, 144, 192, 512):
    save(icon(s), f"android-icon-{s}x{s}.png")
save(icon(512, pad=0.60), "android-icon-512-maskable.png")   # maskable safe zone
for s in (57, 60, 72, 76, 114, 120, 144, 152, 180):
    save(icon(s), f"apple-icon-{s}x{s}.png")
save(icon(192), "apple-icon.png")
save(icon(192), "apple-icon-precomposed.png")
for s in (70, 144, 150, 310):
    save(icon(s), f"ms-icon-{s}x{s}.png")
for s in (16, 32, 96):
    save(icon(s), f"favicon-{s}x{s}.png")
icon(48).save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
print("wrote favicon.ico")

# og-default.jpg — 1200x630 share card
og = gradient(1200, 630)
d = ImageDraw.Draw(og)
d.text((600, 150), "G E O R G I A", font=font(SERIF_BOLD, 30), fill=SAGE, anchor="mm")
wordmark(d, 600, 290, 700)
d.text((600, 490), "Georgia's spa & wellness directory", font=font(SERIF_BOLD, 34), fill=CREAM, anchor="mm")
og.save(os.path.join(IMG, "og-default.jpg"), "JPEG", quality=90)
print("wrote images/og-default.jpg")

# og-cover.jpg — cover the old wordmark on the flat cream panel, then stamp ours.
# Idempotent: only touches the box (60..400, 75..205), filled row-by-row with the
# panel colour sampled just right of it.
p = os.path.join(IMG, "og-cover.jpg")
cv = Image.open(p).convert("RGB")
d = ImageDraw.Draw(cv)
for y in range(75, 206):
    d.line([(60, y), (400, y)], fill=cv.getpixel((420, y)))
f = font(SERIF, 86)
x = 72
d.text((x, 135), "Unwind", font=f, fill=(26, 38, 30), anchor="lm")
d.text((x + f.getlength("Unwind"), 135), "Map", font=f, fill=(111, 138, 108), anchor="lm")
cv.save(p, "JPEG", quality=92)
print("wrote images/og-cover.jpg")
