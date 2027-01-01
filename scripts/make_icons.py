#!/usr/bin/env python3
"""Generate Pairthing icons (final icon approved 24 Dec 2026).

Design: four ring segments on a teal-green squircle; the top-right
segment is gold, the other three white. Geometry/colors measured from
the approved master PNG (cincin-empat-a-emas-terpisah-rapih.png) so the
build does not need the binary master in the repo.

Usage:
  make_icons.py --preview assets/pairthing-icon.png
  make_icons.py --android <path-to-android>/app/src/main/res
  make_icons.py --windows <path-to-trayzor>/src/SyncTrayzor/Icons
Requires Pillow.
"""
import argparse
import math
import os
from PIL import Image, ImageDraw

TEAL = (13, 148, 136)      # #0d9488
GREEN = (34, 197, 94)      # #22c55e
GOLD = (245, 183, 49)      # #f5b731, measured from the master icon
WHITE = (255, 255, 255)
SS = 4                     # supersampling factor

# Ring geometry as fractions of the icon size (measured from master).
R_OUT = 0.298
R_IN = 0.175
GAP_HALF = 0.027           # half-width of the straight cross gap
GAP_DEG = 6.0              # same gap as an angle, for the vector icon


def gradient(size, c1=TEAL, c2=GREEN):
    small = 64
    img = Image.new("RGB", (small, small))
    px = img.load()
    for y in range(small):
        for x in range(small):
            t = (x + y) / (2 * (small - 1))
            px[x, y] = tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return img.resize((size, size), Image.BILINEAR)


def ring(size, scale=1.0, gold=GOLD, white=WHITE, ss=SS):
    """Four ring segments (NE gold) on transparency, `size` px square.

    Built as a full annulus cut by a straight cross, matching the
    parallel segment gaps of the approved master icon.
    """
    big = size * ss
    c = big / 2
    r_out = big * R_OUT * scale
    r_in = big * R_IN * scale
    mask = Image.new("L", (big, big), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([c - r_out, c - r_out, c + r_out, c + r_out], fill=255)
    d.ellipse([c - r_in, c - r_in, c + r_in, c + r_in], fill=0)
    gap = big * GAP_HALF * scale
    d.rectangle([c - gap, 0, c + gap, big], fill=0)
    d.rectangle([0, c - gap, big, c + gap], fill=0)
    out = Image.new("RGBA", (big, big), white + (255,))
    gold_layer = Image.new("RGBA", (big, big), gold + (255,))
    # Gold only in the top-right quadrant.
    quad = Image.new("L", (big, big), 0)
    ImageDraw.Draw(quad).rectangle([c, 0, big, c], fill=255)
    out.paste(gold_layer, (0, 0), quad)
    out.putalpha(mask)
    return out.resize((size, size), Image.LANCZOS)


def icon(size, badge=None, gray=False, rounded=True):
    big = size * SS
    if gray:
        base = gradient(big, (100, 116, 139), (148, 163, 184)).convert("RGBA")
        glyph = ring(big, gold=(203, 213, 225), white=WHITE, ss=1)
    else:
        base = gradient(big).convert("RGBA")
        glyph = ring(big, ss=1)
    if rounded:
        mask = Image.new("L", (big, big), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            [0, 0, big - 1, big - 1], radius=big * 0.22, fill=255)
        out = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        out.paste(base, (0, 0), mask)
    else:
        out = base
    out.alpha_composite(glyph)
    if badge:
        d = ImageDraw.Draw(out)
        br = big * 0.16
        cx, cy = big * 0.78, big * 0.78
        d.ellipse([cx - br, cy - br, cx + br, cy + br],
                  fill=badge + (255,), outline=(255, 255, 255, 255),
                  width=max(2, big // 64))
    return out.resize((size, size), Image.LANCZOS)


def foreground(size):
    """Adaptive-icon foreground: ring only, inside the safe zone."""
    return ring(size, scale=0.72)


def background(size):
    return gradient(size * SS).resize((size, size), Image.LANCZOS).convert("RGBA")


def banner(width, height):
    """Wide banner (Android TV): gradient with the ring centred."""
    base = gradient(max(width, height)).resize((width, height)).convert("RGBA")
    glyph = ring(height)
    base.alpha_composite(glyph, ((width - height) // 2, 0))
    return base


def monochrome_vector():
    """Themed-icon vector: four ring arcs, black on transparent."""
    c, r_mid, stroke = 96.0, 45.0, 24.0
    paths = []
    for start, end in ((-90, 0), (0, 90), (90, 180), (180, 270)):
        a1 = math.radians(start + GAP_DEG)
        a2 = math.radians(end - GAP_DEG)
        x1, y1 = c + r_mid * math.cos(a1), c + r_mid * math.sin(a1)
        x2, y2 = c + r_mid * math.cos(a2), c + r_mid * math.sin(a2)
        paths.append(
            f'    <path\n'
            f'        android:pathData="M{x1:.1f},{y1:.1f} '
            f'A{r_mid:.0f},{r_mid:.0f} 0 0 1 {x2:.1f},{y2:.1f}"\n'
            f'        android:strokeWidth="{stroke:.0f}"\n'
            f'        android:strokeColor="#000000"\n'
            f'        android:fillColor="#00000000" />')
    return ('<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="24dp"\n'
            '    android:height="24dp"\n'
            '    android:viewportWidth="192"\n'
            '    android:viewportHeight="192">\n'
            + "\n".join(paths) + "\n</vector>\n")


def save_ico(img, path):
    img.save(path, format="ICO",
             sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64),
                    (128, 128), (256, 256)])


def android(res):
    sizes = {"ldpi": 36, "mdpi": 48, "hdpi": 72, "xhdpi": 96,
             "xxhdpi": 144, "xxxhdpi": 192}
    # In-app logo / notification / banner sizes per density (upstream).
    logo = {"ldpi": 32, "mdpi": 42, "hdpi": 63, "xhdpi": 84,
            "xxhdpi": 126, "xxxhdpi": 167}
    logo_black = {"ldpi": 18, "mdpi": 24, "hdpi": 36, "xhdpi": 48,
                  "xxhdpi": 72, "xxxhdpi": 96}
    notify = {"mdpi": 24, "hdpi": 32, "xhdpi": 48, "xxhdpi": 72,
              "xxxhdpi": 96}
    banner_w = {"ldpi": 120, "mdpi": 160, "hdpi": 240, "xhdpi": 320,
                "xxhdpi": 480, "xxxhdpi": 640}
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
        # Replace the upstream in-app Syncthing logo + TV banner too.
        dd = os.path.join(res, f"drawable-{density}")
        os.makedirs(dd, exist_ok=True)
        icon(logo[density]).save(os.path.join(dd, "ic_syncthing_logo.png"))
        ring(logo_black[density], gold=(0, 0, 0), white=(0, 0, 0)).save(
            os.path.join(dd, "ic_syncthing_logo_black.png"))
        w = banner_w[density]
        banner(w, round(w * 9 / 16)).save(os.path.join(dd, "banner.png"))
        if density in notify:
            ring(notify[density], gold=WHITE, white=WHITE).save(
                os.path.join(dd, "ic_stat_notify.png"))
    night = os.path.join(res, "drawable-night")
    os.makedirs(night, exist_ok=True)
    ring(24, gold=WHITE, white=WHITE).save(
        os.path.join(night, "ic_syncthing_logo_black.png"))
    d = os.path.join(res, "mipmap")
    os.makedirs(d, exist_ok=True)
    background(432).save(os.path.join(d, "ic_background.png"))
    foreground(432).save(os.path.join(d, "ic_foreground.png"))
    dd = os.path.join(res, "drawable")
    os.makedirs(dd, exist_ok=True)
    with open(os.path.join(dd, "ic_monochrome.xml"), "w") as f:
        f.write(monochrome_vector())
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
    # Installer wizard small image (upstream SyncTrayzor logo).
    installer = os.path.normpath(
        os.path.join(icons_dir, "..", "..", "..", "installer"))
    if os.path.isdir(installer):
        wizard = Image.new("RGB", (55, 55), (255, 255, 255))
        wizard.paste(icon(55), (0, 0), icon(55))
        wizard.save(os.path.join(installer, "icon.bmp"))
        print("installer wizard icon ->", installer)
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
