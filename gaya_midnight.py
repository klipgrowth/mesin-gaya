#!/usr/bin/env python3
"""GAYA MIDNIGHT: layar terbagi. Atas = panel infografis navy (caption serif berkata kunci miring tembaga + kartu garis),
bawah = wajah. Penutup: kolom ketik berisi CTA + handle."""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import gaya_clean as gc
import icons_clean as ic
from gaya_clean import W, H, FPS, canvas, with_shadow, ASET

NAVY_TOP = (22, 37, 72); NAVY_BOT = (6, 13, 32); CARD = (9, 17, 44); CARD_LINE = (66, 78, 118)
CREAM = (244, 238, 228); COPPER = (232, 169, 106); MUTE = (150, 162, 194); INK = (11, 18, 40)
DIV_Y = 644                      # garis pemisah panel / wajah
PERSON_Y, PERSON_H = 645, 635


def MONO(s): return ImageFont.truetype(os.path.join(ASET, "DejaVuSansMono.ttf"), s)
def SERIF_R(s): return ImageFont.truetype(os.path.join(ASET, "Lora-Variable.ttf"), s)
def SERIF_I(s): return gc.SERIF(s)


def bg(divider=True, full=False):
    im = Image.new("RGBA", (W, H), NAVY_BOT + (255,)); px = im.load()
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(top)
    ymax = H if full else DIV_Y
    for y in range(ymax + 1):
        t = y / ymax; c = tuple(int(NAVY_TOP[i] * (1 - t) + (14, 26, 56)[i] * t) for i in range(3)); d.line([(0, y), (W, y)], fill=c + (255,))
    im.alpha_composite(top)
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([60, 300, W - 60, 900] if full else [60, 120, W - 60, 560], fill=60)
    glow = glow.filter(ImageFilter.GaussianBlur(120)); tint = Image.new("RGBA", (W, H), (60, 84, 150, 255))
    im = Image.composite(tint, im, glow)
    if divider: ImageDraw.Draw(im).line([(0, DIV_Y), (W, DIV_Y)], fill=(120, 134, 176, 255), width=1)
    return im


def text_c(d, cx, cy, txt, f, fill, spacing=0):
    w = sum(f.getlength(c) + spacing for c in txt) - spacing if spacing else f.getlength(txt)
    x = cx - w / 2
    if spacing:
        for c in txt: d.text((x, cy), c, font=f, fill=fill, anchor="lm"); x += f.getlength(c) + spacing
    else: d.text((x, cy), txt, font=f, fill=fill, anchor="lm")
    return w


def caption_img(segs, cy=190, size=44, maxw=640):
    """segs: [(teks, miring?)]; miring = kata kunci tembaga"""
    def meas(sz): return sum((SERIF_I(sz) if it else SERIF_R(sz)).getlength(t) for t, it in segs)
    while meas(size) > maxw and size > 30: size -= 2
    L = canvas(); d = ImageDraw.Draw(L); x = 360 - meas(size) / 2
    for t, it in segs:
        f = SERIF_I(size) if it else SERIF_R(size); d.text((x, cy), t, font=f, fill=COPPER if it else CREAM, anchor="lm"); x += f.getlength(t)
    return L


def card_img(spec, x0, y0, w=300, h=336):
    L = canvas(); d = ImageDraw.Draw(L)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=26, fill=CARD + (238,), outline=CARD_LINE + (255,), width=2)
    cx = x0 + w / 2
    if spec.get("label"): text_c(d, cx, y0 + 34, spec["label"], MONO(14), MUTE, spacing=4)
    if spec.get("ikon"):
        icn = ic.ALL[spec["ikon"]](104, COPPER); L.alpha_composite(icn, (int(cx - 52), int(y0 + 64)))
    if spec.get("kecil"): text_c(d, cx, y0 + h - 98, spec["kecil"].upper(), MONO(13), MUTE, spacing=3)
    if spec.get("besar"):
        sz = 54
        while SERIF_I(sz).getlength(spec["besar"]) > w - 36 and sz > 26: sz -= 2
        text_c(d, cx, y0 + h - 52, spec["besar"], SERIF_I(sz), COPPER if spec.get("aksen") else CREAM)
    return with_shadow(L, blur=16, alpha=0.4)


def bar_png():
    im = Image.new("RGBA", (W, 12), COPPER + (255,)); ImageDraw.Draw(im).rectangle([0, 10, W, 12], fill=INK + (255,)); return im


def badge_png():
    L = Image.new("RGBA", (96, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([0, 0, 95, 39], radius=20, fill=COPPER); d.text((48, 21), "+1%", font=gc.POP_B(22), fill=INK, anchor="mm")
    return L
