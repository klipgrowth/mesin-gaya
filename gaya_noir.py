#!/usr/bin/env python3
"""GAYA NOIR: gelap minimalis. Wajah penuh + caption serif yang menyorot kata yang sedang diucapkan (kata berikutnya abu-abu),
label bab + garis progres, kartu judul hitam di awal, tata letak terbagi dengan diagram tangga. Penutup: kartu hitam rata kiri."""
import os
from PIL import Image, ImageDraw, ImageFont
from gaya_clean import W, H, FPS, canvas, ASET

WHITE = (244, 244, 242); GREY = (140, 140, 138); DIM = (84, 84, 84)
CAP_Y, LAB_Y, BAR_Y = 904, 793, 828          # tata letak wajah penuh (caption di bawah 85% tinggi layar = aman)
SPLIT_H, SPLIT_CAP_Y = 800, 880               # tata letak terbagi: video 0..800, diagram di atas gradien, caption di bawah


def _f(name, size, wght=500):
    f = ImageFont.truetype(os.path.join(ASET, name), size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f


def SR(s, w=500): return _f("Lora-Variable.ttf", s, w)
def SI(s, w=500): return _f("Lora-Italic-Variable.ttf", s, w)


def rgba(c, a): return tuple(c) + (int(max(0, min(255, a * 255))),)


CAPW = 500
CAPFACE = None   # fungsi ukuran->font untuk subtitle (mis. Poppins Bold gaya Clean); None = Lora


def sh_text(d, xy, txt, font, fill, anchor="lm", sombra=False):
    """sombra=True: kontur hitam tebal (kontras tinggi di latar terang)"""
    if sombra and fill[3] > 0:
        d.text(xy, txt, font=font, fill=fill, anchor=anchor, stroke_width=3, stroke_fill=(0, 0, 0, int(235 * fill[3] / 255)))
    else:
        d.text(xy, txt, font=font, fill=fill, anchor=anchor)


def draw_words(d, cx, cy, toks, size_r, size_i, cur_color_fn, sombra=False):
    """toks: [(teks, miring?)]; cur_color_fn(i) -> warna RGBA. Teks di tengah cx, anchor tengah vertikal."""
    fonts = [(CAPFACE(size_r) if CAPFACE else (SI(size_i, CAPW) if it else SR(size_r, CAPW))) for _, it in toks]
    sp = (CAPFACE(size_r) if CAPFACE else SR(size_r, CAPW)).getlength(" ")
    total = sum(f.getlength(t) for (t, _), f in zip(toks, fonts)) + sp * (len(toks) - 1)
    x = cx - total / 2
    for i, ((t, _), f) in enumerate(zip(toks, fonts)):
        sh_text(d, (x, cy), t, f, cur_color_fn(i), "lm", sombra); x += f.getlength(t) + sp
    return total


def measure(toks, size_r, size_i):
    sp = (CAPFACE(size_r) if CAPFACE else SR(size_r, CAPW)).getlength(" ")
    return sum((CAPFACE(size_r) if CAPFACE else (SI(size_i, CAPW) if it else SR(size_r, CAPW))).getlength(t) for t, it in toks) + sp * (len(toks) - 1)


def vgrad(y0, y1, a0, a1, color=(0, 0, 0)):
    """lapisan gradien vertikal hitam (alpha a0 di y0 -> a1 di y1), penuh di luar rentang."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for y in range(y0, min(y1, H)):
        t = (y - y0) / max(1, (y1 - y0)); d.line([(0, y), (W, y)], fill=color + (int(255 * (a0 + (a1 - a0) * t)),))
    if y1 < H: d.rectangle([0, y1, W, H], fill=color + (int(255 * a1),))
    return L
