#!/usr/bin/env python3
"""GAYA CUTAWAY: caption sans tebal muncul kata demi kata di atas wajah (kata kunci merah / kotak merah / dicoret),
diselingi cutaway layar penuh: lencana merah berikon + pil garis putus-putus + 2 baris teks tebal + gambar di bawah."""
import os, math
from PIL import Image, ImageDraw, ImageFilter
import gaya_clean as gc
import icons_clean as ic
from gaya_clean import W, H, FPS, POP_B, POP_M, canvas, with_shadow, ASET

RED = (232, 25, 28); WHITE = (255, 255, 255); INK = (18, 20, 26); NAVY_TXT = (28, 40, 108)
PAPER = (236, 236, 238); DARK = (12, 20, 42); DARK2 = (22, 34, 66)
OBJ = os.path.join(ASET, "objek")


def wlen(f, t): return f.getlength(t)


def caption_frames(words, styles, size=66, cy=730, maxw=640):
    """words: [(teks, gaya)] gaya: normal|merah|kotak|coret. Hasil: daftar layer, layer ke-k menampilkan k kata pertama."""
    f = POP_B(size); sp = wlen(f, " ")
    toks = []
    for t, st in words:
        tt = t.upper() if st == "merah" else t
        toks.append(dict(t=tt, st=st, w=wlen(f, tt) + (24 if st == "kotak" else 0)))
    lines, cur, cw = [], [], 0
    for i, tk in enumerate(toks):
        add = tk["w"] + (sp if cur else 0)
        if cur and cw + add > maxw: lines.append(cur); cur, cw = [], 0; add = tk["w"]
        cur.append(i); cw += add
    if cur: lines.append(cur)
    lh = int(size * 1.22); top = cy - lh * len(lines) / 2 + lh / 2
    pos = {}
    for li, ln in enumerate(lines):
        tw = sum(toks[i]["w"] for i in ln) + sp * (len(ln) - 1); x = 360 - tw / 2
        for i in ln: pos[i] = (x, top + li * lh); x += toks[i]["w"] + sp
    out = []
    for k in range(1, len(toks) + 1):
        L = canvas(); d = ImageDraw.Draw(L)
        for i in range(k):
            tk = toks[i]; x, y = pos[i]
            if tk["st"] == "kotak":
                d.rounded_rectangle([x, y - size * 0.62, x + tk["w"], y + size * 0.62], radius=9, fill=RED); d.text((x + 12, y), tk["t"], font=f, fill=WHITE, anchor="lm")
            else:
                d.text((x, y), tk["t"], font=f, fill=RED if tk["st"] == "merah" else WHITE, anchor="lm")
                if tk["st"] == "coret": d.line([(x - 2, y + 2), (x + tk["w"] + 2, y + 2)], fill=RED, width=6)
        out.append(with_shadow(L, blur=9, alpha=0.65))
    return out


def bg(gelap=False):
    if gelap:
        im = Image.new("RGBA", (W, H), DARK + (255,)); d = ImageDraw.Draw(im)
        for y in range(H):
            t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(DARK2[i] * (1 - t) + DARK[i] * t) for i in range(3)) + (255,))
        return im
    im = Image.new("RGBA", (W, H), PAPER + (255,))
    v = Image.new("L", (W, H), 255); ImageDraw.Draw(v).ellipse([-120, 60, W + 120, H + 200], fill=0); v = v.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(Image.new("RGBA", (W, H), (206, 206, 210, 255)), im, v.point(lambda p: int(p * 0.55)))


def dashed_pill(d, x0, y0, x1, y1, color, dash=9, gap=6, width=2):
    r = (y1 - y0) / 2; pts = []
    for a in range(-90, 91, 6): pts.append((x1 - r + r * math.cos(math.radians(a)), y0 + r + r * math.sin(math.radians(a))))
    for a in range(90, 271, 6): pts.append((x0 + r + r * math.cos(math.radians(a)), y0 + r + r * math.sin(math.radians(a))))
    pts.append(pts[0]); acc = 0; draw_on = True; prev = pts[0]
    for p in pts[1:]:
        seg = math.dist(prev, p); acc += seg
        if draw_on: d.line([prev, p], fill=color, width=width)
        lim = dash if draw_on else gap
        if acc >= lim: acc = 0; draw_on = not draw_on
        prev = p
    # sisi atas dan bawah lurus
    for (ya) in (y0, y1):
        x = x0 + r
        while x < x1 - r:
            d.line([(x, ya), (min(x + dash, x1 - r), ya)], fill=color, width=width); x += dash + gap


def badges(items, gelap=False, cy=330):
    L = canvas(); d = ImageDraw.Draw(L); n = len(items); step = 230
    for i, it in enumerate(items):
        cx = 360 + (i - (n - 1) / 2) * step
        d.ellipse([cx - 62, cy - 62, cx + 62, cy + 62], fill=RED)
        d.ellipse([cx - 56, cy - 56, cx + 56, cy + 56], outline=(255, 120, 120, 120), width=2)
        icn = ic.ALL[it["ikon"]](70, (255, 224, 224)); L.alpha_composite(icn, (int(cx - 35), int(cy - 35)))
        if it.get("pil"):
            f = POP_B(15); tw = sum(f.getlength(c) + 2 for c in it["pil"]) - 2; py = cy + 62 + 34
            dashed_pill(d, cx - tw / 2 - 18, py - 18, cx + tw / 2 + 18, py + 18, RED)
            x = cx - tw / 2
            for c in it["pil"]: d.text((x, py), c, font=f, fill=WHITE if gelap else INK, anchor="lm"); x += f.getlength(c) + 2
    return with_shadow(L, blur=10, alpha=0.25)


def caption_line(txt, y, color, size=58):
    L = canvas(); d = ImageDraw.Draw(L); f = POP_B(size)
    while f.getlength(txt) > 640 and size > 30: size -= 2; f = POP_B(size)
    d.text((360, y), txt, font=f, fill=color, anchor="mm"); return L


def gambar_img(nama, bottom=1235, maxw=640, maxh=500, merah=False):
    im = Image.open(os.path.join(OBJ, f"obj-{nama}.png")).convert("RGBA")
    if merah:
        a = im.split()[3]; im = Image.new("RGBA", im.size, RED + (255,)); im.putalpha(a)
    s = min(maxw / im.width, maxh / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    L = canvas(); L.alpha_composite(im, (int(360 - im.width / 2), int(bottom - im.height)))
    return with_shadow(L, blur=16, alpha=0.3)


def bar_png():
    im = Image.new("RGBA", (W, 12), RED + (255,)); ImageDraw.Draw(im).rectangle([0, 10, W, 12], fill=INK + (255,)); return im


def badge_png():
    L = Image.new("RGBA", (96, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([0, 0, 95, 39], radius=20, fill=RED); d.text((48, 21), "+1%", font=POP_B(22), fill=WHITE, anchor="mm"); return L
