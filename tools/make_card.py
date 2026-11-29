#!/usr/bin/env python3
"""Redraw the link-preview card and the favicon PNGs for the E2M Lab site.

Run from anywhere:  python tools/make_card.py     (needs Pillow)

Writes:
  img/og-card.jpg        1200 x 630, the picture that link previews show
                         (WhatsApp, Slack, LinkedIn). Laid out like the
                         home-page hero: title on ink, high-speed frame
                         on black.
  favicon-32.png         raster copy of favicon.svg for browsers that do
                         not take SVG icons
  apple-touch-icon.png   180 x 180, full-bleed, for iOS home screens

Colours and type match the tokens in css/style.css. Change them there
first, then here.
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK, PAPER, EMBER, SOFT = (0x12, 0x26, 0x3A), (0xFB, 0xFB, 0xF9), (0xF2, 0xA1, 0x1A), (0xC9, 0xD3, 0xD8)


def path(*parts):
    return os.path.join(ROOT, *parts)


def font(size, weight, width):
    f = ImageFont.truetype(path("fonts", "archivo-var.woff2"), size)
    f.set_variation_by_axes([weight, width])
    return f


def icon(size, rounded):
    """The drawing in favicon.svg: ink tile, amber dot, paper arrowhead."""
    k = 8
    n = 64 * k
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if rounded:
        d.rounded_rectangle([0, 0, n - 1, n - 1], radius=12 * k, fill=INK)
    else:
        d.rectangle([0, 0, n, n], fill=INK)
    d.ellipse([11 * k, 23 * k, 29 * k, 41 * k], fill=EMBER)
    d.polygon([(34 * k, 20 * k), (52 * k, 32 * k), (34 * k, 44 * k)], fill=PAPER)
    return im.resize((size, size), Image.LANCZOS)


def card():
    w, h, x = 1200, 630, 72
    im = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(im)
    # brand mark
    d.rounded_rectangle([x, 126, x + 20, 146], radius=4, fill=EMBER)
    d.text((x + 34, 84), "E2M", font=font(64, 900, 62), fill=PAPER)
    # title on two lines, then the affiliation
    title = font(104, 800, 68)
    d.text((x, 214), "Energy-to-", font=title, fill=PAPER)
    d.text((x, 314), "Motion Lab", font=title, fill=PAPER)
    small = font(27, 400, 100)
    d.text((x, 456), "Faculty of Mechanical Engineering", font=small, fill=SOFT)
    d.text((x, 492), "Technion – Israel Institute of Technology", font=small, fill=SOFT)
    # the hero frame on its black panel
    x0, y0, x1, y1 = 640, 150, 1128, 480
    d.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=(0, 0, 0))
    frame = Image.open(path("img", "array-ignition-poster.jpg")).convert("RGB")
    fw = (x1 - x0) - 44
    fh = round(fw * frame.height / frame.width)
    im.paste(frame.resize((fw, fh), Image.LANCZOS), (x0 + 22, y0 + ((y1 - y0) - fh) // 2))
    return im


if __name__ == "__main__":
    card().save(path("img", "og-card.jpg"), quality=88, optimize=True)
    icon(32, True).save(path("favicon-32.png"))
    icon(180, False).convert("RGB").save(path("apple-touch-icon.png"))
    print("wrote img/og-card.jpg, favicon-32.png, apple-touch-icon.png")
