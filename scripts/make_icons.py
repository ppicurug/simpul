#!/usr/bin/env python3
"""Generate Simpul icons (variant A: white knot circle, four arms, teal-green).

Usage:
  make_icons.py --preview assets/simpul-icon.png
  make_icons.py --android <path-to-android>/app/src/main/res
  make_icons.py --windows <path-to-trayzor>/src/SyncTrayzor/Icons
Requires Pillow.
"""
import argparse
import os
from PIL import Image, ImageDraw

TEAL = (13, 148, 136)      # #0d9488
GREEN = (34, 197, 94)      # #22c55e
SS = 4                     # supersampling factor


def gradient(size, c1=TEAL, c2=GREEN):
    small = 64
    img = Image.new("RGB", (small, small))
    px = img.load()
    for y in range(small):
        for x in range(small):
            t = (x + y) / (2 * (small - 1))
            px[x, y] = tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return img.resize((size, size), Image.BILINEAR)


def glyph(draw, size, color=(255, 255, 255, 255), scale=1.0):
    """Knot: ring in the middle, one arm out each side. Bold for small sizes."""
    c = size / 2
    r = size * 0.155 * scale
    w = max(2, round(size * 0.075 * scale))
    arm_end = size * 0.5 - size * 0.115 * scale
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        draw.line(
            [c + dx * r * 0.55, c + dy * r * 0.55, c + dx * arm_end, c + dy * arm_end],
            fill=color, width=w,
        )
        ex, ey = c + dx * arm_end, c + dy * arm_end
        draw.ellipse([ex - w / 2, ey - w / 2, ex + w / 2, ey + w / 2], fill=color)
    draw.ellipse([c - r, c - r, c + r, c + r], outline=color, width=w)


def icon(size, badge=None, gray=False, rounded=True):
    big = size * SS
    if gray:
        base = gradient(big, (100, 116, 139), (148, 163, 184)).convert("RGBA")
    else:
        base = gradient(big).convert("RGBA")
    if rounded:
        mask = Image.new("L", (big, big), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            [0, 0, big - 1, big - 1], radius=big * 0.22, fill=255)
        out = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        out.paste(base, (0, 0), mask)
    else:
        out = base
    glyph(ImageDraw.Draw(out), big)
    if badge:
        d = ImageDraw.Draw(out)
        br = big * 0.16
        cx, cy = big * 0.78, big * 0.78
        d.ellipse([cx - br, cy - br, cx + br, cy + br],
                  fill=badge + (255,), outline=(255, 255, 255, 255),
                  width=max(2, big // 64))
    return out.resize((size, size), Image.LANCZOS)


def foreground(size):
    """Adaptive-icon foreground: glyph only, inside the safe zone."""
    big = size * SS
    out = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    glyph(ImageDraw.Draw(out), big, scale=0.72)
    return out.resize((size, size), Image.LANCZOS)


def background(size):
    return gradient(size * SS).resize((size, size), Image.LANCZOS).convert("RGBA")


def save_ico(img, path):
    img.save(path, format="ICO",
             sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64),
                    (128, 128), (256, 256)])


def android(res):
    sizes = {"ldpi": 36, "mdpi": 48, "hdpi": 72, "xhdpi": 96,
             "xxhdpi": 144, "xxxhdpi": 192}
    for density, size in sizes.items():
        d = os.path.join(res, f"mipmap-{density}")
        os.makedirs(d, exist_ok=True)
        icon(size).save(os.path.join(d, "ic_launcher.png"))
        icon(size).save(os.path.join(d, "ic_launcher_round.png"))
        icon(size, badge=(245, 158, 11)).save(
            os.path.join(d, "ic_launcher_photoshoot.png"))
        icon(size, badge=(245, 158, 11)).save(
            os.path.join(d, "ic_launcher_photoshoot_round.png"))
        fg = round(size * 2.25)
        foreground(fg).save(os.path.join(d, "ic_launcher_photoshoot_foreground.png"))
    d = os.path.join(res, "mipmap")
    os.makedirs(d, exist_ok=True)
    background(432).save(os.path.join(d, "ic_background.png"))
    foreground(432).save(os.path.join(d, "ic_foreground.png"))
    # Monochrome (themed icon) vector: ring + four arms, black on transparent.
    mono = """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="192"
    android:viewportHeight="192">
    <path
        android:pathData="M96,66 m-30,0 a30,30 0,1 1,60 0 a30,30 0,1 1,-60 0"
        android:strokeWidth="14"
        android:strokeColor="#000000"
        android:fillColor="#00000000" />
    <path
        android:pathData="M96,52 L96,22 M96,140 L96,170 M52,96 L22,96 M140,96 L170,96"
        android:strokeWidth="14"
        android:strokeColor="#000000"
        android:strokeLineCap="round"
        android:fillColor="#00000000" />
</vector>
"""
    dd = os.path.join(res, "drawable")
    os.makedirs(dd, exist_ok=True)
    with open(os.path.join(dd, "ic_monochrome.xml"), "w") as f:
        f.write(mono)
    print("android icons ->", res)


def windows(icons_dir):
    os.makedirs(icons_dir, exist_ok=True)
    save_ico(icon(256), os.path.join(icons_dir, "default.ico"))
    save_ico(icon(256), os.path.join(icons_dir, "default_tray.ico"))
    save_ico(icon(256, gray=True), os.path.join(icons_dir, "stopped.ico"))
    save_ico(icon(256, badge=(245, 158, 11)),
             os.path.join(icons_dir, "paused_tray.ico"))
    save_ico(icon(256, badge=(220, 38, 38)),
             os.path.join(icons_dir, "alert_tray.ico"))
    for n in (2, 3, 4):
        save_ico(icon(256, badge=(59, 130, 246)),
                 os.path.join(icons_dir, f"syncing_{n}.ico"))
    print("windows icons ->", icons_dir)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview")
    ap.add_argument("--android")
    ap.add_argument("--windows")
    a = ap.parse_args()
    if a.preview:
        icon(1024).save(a.preview)
        print("preview ->", a.preview)
    if a.android:
        android(a.android)
    if a.windows:
        windows(a.windows)
