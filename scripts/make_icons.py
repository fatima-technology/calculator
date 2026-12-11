#!/usr/bin/env python3
"""Asaan Calculator ke icons banata hai.

Logo index.html ke favicon SVG wala hi hai (512x512 viewBox):
indigo gol-kona background, safed calculator, indigo display,
halke buttons aur neeche orange bar. Wahi geometry yahan PIL se
draw hoti hai taake PWA, Android launcher aur splash sab par
aik hi logo aaye.

Chalao:  python3 scripts/make_icons.py
Output:  ../calculator/icons/*.png  (PWA)
         android-overrides/res/mipmap-*/ic_launcher*.png
         android-overrides/res/drawable/splash.png
"""
import os
from PIL import Image, ImageDraw

INDIGO = (79, 70, 229, 255)      # #4F46E5
ORANGE = (249, 115, 22, 255)     # #f97316
BUTTON = (190, 220, 214, 255)    # #bedcd6
WHITE = (255, 255, 255, 255)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PWA_ICONS = os.path.join(os.path.dirname(ROOT), "calculator", "icons") if os.path.basename(ROOT) == "calculator-app" else os.path.join(ROOT, "icons")
RES = os.path.join(ROOT, "android-overrides", "res")


def draw_calculator(draw, s):
    """Calculator body draw karo; s = 512 wale design ka scale factor."""
    def box(x, y, w, h):
        return [x * s, y * s, (x + w) * s, (y + h) * s]

    draw.rounded_rectangle(box(128, 84, 256, 344), radius=44 * s, fill=WHITE)
    draw.rounded_rectangle(box(164, 122, 184, 74), radius=20 * s, fill=INDIGO)
    for row_y in (226, 278, 330):
        for col_x in (164, 228, 292):
            draw.rounded_rectangle(box(col_x, row_y, 44, 34),
                                   radius=12 * s, fill=BUTTON)
    draw.rounded_rectangle(box(164, 382, 184, 16), radius=8 * s, fill=ORANGE)


def make_icon(size, maskable=False):
    """size x size icon. Maskable mein background poora bhara hota hai
    aur calculator safe-zone (beech ke ~80%) ke andar rehta hai."""
    ss = 4  # supersampling, kinare saaf aayein
    big = size * ss
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if maskable:
        draw.rectangle([0, 0, big, big], fill=INDIGO)
        # design ko 78% par rakho, beech mein
        scale = big * 0.78 / 512
        offset = (big - 512 * scale) / 2
        layer = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        draw_calculator(ImageDraw.Draw(layer), scale)
        img.alpha_composite(layer, (int(offset), int(offset)))
    else:
        draw.rounded_rectangle([0, 0, big, big], radius=110 * big / 512,
                               fill=INDIGO)
        draw_calculator(draw, big / 512)
    return img.resize((size, size), Image.LANCZOS)


def make_splash(size=1024):
    """Splash: indigo background, beech mein logo (gol konay ke baghair
    calculator seedha background par)."""
    img = Image.new("RGBA", (size, size), INDIGO)
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    scale = size * 0.55 / 512
    offset = (size - 512 * scale) / 2
    draw_calculator(ImageDraw.Draw(layer), scale)
    img.alpha_composite(layer, (int(offset), int(offset)))
    return img


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    print("ban gaya:", path, img.size)


def main():
    for size in (192, 512):
        save(make_icon(size), os.path.join(PWA_ICONS, f"icon-{size}.png"))
        save(make_icon(size, maskable=True),
             os.path.join(PWA_ICONS, f"maskable-{size}.png"))

    if not os.path.isdir(os.path.join(ROOT, "android-overrides")):
        return
    # Android legacy launcher icons (adaptive icon alag XML se hai)
    densities = {"mdpi": 48, "hdpi": 72, "xhdpi": 96,
                 "xxhdpi": 144, "xxxhdpi": 192}
    for name, size in densities.items():
        icon = make_icon(size)
        save(icon, os.path.join(RES, f"mipmap-{name}", "ic_launcher.png"))
        # round wala: gol mask laga do
        round_icon = make_icon(size, maskable=True)
        mask = Image.new("L", (size * 4, size * 4), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, size * 4, size * 4], fill=255)
        round_icon.putalpha(mask.resize((size, size), Image.LANCZOS))
        save(round_icon,
             os.path.join(RES, f"mipmap-{name}", "ic_launcher_round.png"))

    # Adaptive icon foreground (108dp, transparent; background rang
    # values/ic_launcher_background.xml se aata hai). Calculator
    # safe-zone ke andar rakha hai taake gol/chaukor mask mein kate na.
    fg_densities = {"mdpi": 108, "hdpi": 162, "xhdpi": 216,
                    "xxhdpi": 324, "xxxhdpi": 432}
    for name, size in fg_densities.items():
        layer = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
        scale = size * 4 * 0.72 / 512
        offset = (size * 4 - 512 * scale) / 2
        draw_calculator(ImageDraw.Draw(layer), scale)
        fg = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
        fg.alpha_composite(layer, (int(offset), int(offset)))
        save(fg.resize((size, size), Image.LANCZOS),
             os.path.join(RES, f"mipmap-{name}", "ic_launcher_foreground.png"))

    save(make_splash(), os.path.join(RES, "drawable", "splash.png"))


if __name__ == "__main__":
    main()
