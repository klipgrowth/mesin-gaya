"""Ikon garis gaya Clean yang mengikuti kata di audio. Digambar 4x lalu diperkecil.
Semua fungsi: nama(size=110, acc=ACCENT) -> gambar RGBA. acc = warna sorot (biru muda di kartu biru)."""
from PIL import Image, ImageDraw, ImageFont
import os

WHITE = (255, 255, 255)
ACCENT = (75, 106, 245)
ASET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aset")
LW = 36


def _c(): return Image.new("RGBA", (512, 512), (0, 0, 0, 0))
def _f(im, size): return im.resize((size, size), Image.LANCZOS)


def skyline(size=110, acc=ACCENT):                       # "Singapura"
    im = _c(); d = ImageDraw.Draw(im)
    d.line([(40, 440), (472, 440)], fill=WHITE, width=LW)
    d.rounded_rectangle([70, 270, 170, 430], radius=10, outline=WHITE, width=LW - 6)
    d.rounded_rectangle([195, 130, 305, 430], radius=10, outline=WHITE, width=LW - 6)
    d.rounded_rectangle([330, 220, 440, 430], radius=10, outline=WHITE, width=LW - 6)
    d.line([(250, 130), (250, 60)], fill=acc, width=LW - 6)
    d.ellipse([234, 36, 266, 68], fill=acc)
    for y in (190, 250, 310):
        d.line([(232, y), (268, y)], fill=acc, width=22)
    return _f(im, size)


def quote(size=110, acc=ACCENT):                         # "quote-unquote"
    im = _c(); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(ASET, "Poppins-Bold.ttf"), 560)
    d.text((256, 330), "“", font=f, fill=WHITE, anchor="mm")
    return _f(im, size)


def reply(size=110, acc=ACCENT):                         # "membalas"
    im = _c(); d = ImageDraw.Draw(im)
    d.polygon([(60, 200), (210, 80), (210, 320)], fill=WHITE)
    d.line([(210, 200), (330, 200), (410, 240), (430, 310), (390, 380), (290, 400)], fill=acc, width=46, joint="curve")
    return _f(im, size)


def thumbs_down(size=110, acc=ACCENT):                   # "tidak in the good way"
    im = _c(); d = ImageDraw.Draw(im)
    d.rounded_rectangle([50, 235, 140, 460], radius=16, outline=acc, width=LW - 4)
    pts = [(170, 250), (250, 250), (298, 100), (340, 70), (372, 100), (366, 160), (340, 235), (440, 235), (475, 270),
           (462, 330), (478, 372), (456, 420), (438, 462), (170, 462), (170, 250)]
    d.line(pts, fill=WHITE, width=LW - 4, joint="curve")
    return _f(im.transpose(Image.FLIP_TOP_BOTTOM), size)


def broken_link(size=110, acc=ACCENT):                   # "tidak kooperatif"
    def link(cx, cy):
        l = Image.new("RGBA", (420, 420), (0, 0, 0, 0)); ld = ImageDraw.Draw(l)
        ld.rounded_rectangle([20, 140, 400, 280], radius=70, outline=WHITE, width=LW)
        l = l.rotate(45, resample=Image.BICUBIC)
        im.alpha_composite(l, (cx - 210, cy - 210))
    im = _c(); d = ImageDraw.Draw(im)
    link(160, 160); link(352, 352)
    d.line([(268, 216), (298, 150)], fill=acc, width=30)      # percikan di titik putus
    d.line([(216, 268), (150, 298)], fill=acc, width=30)
    d.line([(236, 236), (276, 276)], fill=acc, width=30)
    return _f(im, size)


def swap(size=110, acc=ACCENT):                          # "jual ... beli"
    im = _c(); d = ImageDraw.Draw(im)
    d.line([(90, 170), (350, 170)], fill=WHITE, width=40); d.polygon([(340, 100), (450, 170), (340, 240)], fill=WHITE)
    d.line([(160, 340), (420, 340)], fill=acc, width=40); d.polygon([(170, 270), (60, 340), (170, 410)], fill=acc)
    return _f(im, size)


def warning(size=110, acc=ACCENT):                       # "risk"
    im = _c(); d = ImageDraw.Draw(im)
    d.line([(256, 70), (452, 420), (60, 420), (256, 70)], fill=WHITE, width=LW + 4, joint="curve")
    d.rounded_rectangle([238, 190, 274, 320], radius=10, fill=acc)
    d.ellipse([236, 345, 276, 385], fill=acc)
    return _f(im, size)


def pin(size=110, acc=ACCENT):                           # "Indonesia" (lokasi)
    im = _c(); d = ImageDraw.Draw(im)
    d.ellipse([130, 50, 382, 302], outline=WHITE, width=LW)
    d.line([(150, 260), (256, 450), (362, 260)], fill=WHITE, width=LW, joint="curve")
    d.ellipse([216, 120, 296, 200], fill=acc)
    return _f(im, size)


def question(size=110, acc=ACCENT):                      # pertanyaan penutup
    im = _c(); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(ASET, "Poppins-Bold.ttf"), 520)
    d.text((256, 270), "?", font=f, fill=WHITE, anchor="mm")
    return _f(im, size)


def dial(size=110, acc=ACCENT):                          # "bereaksi", ukuran/level
    import math
    im = _c(); d = ImageDraw.Draw(im)
    d.ellipse([66, 86, 446, 466], outline=WHITE, width=LW - 4)
    for k in range(9):
        a = math.radians(-210 + k * 30); x1, y1 = 256 + 150 * math.cos(a), 276 + 150 * math.sin(a); x2, y2 = 256 + 176 * math.cos(a), 276 + 176 * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=WHITE, width=14)
    a = math.radians(-35); d.line([(256, 276), (256 + 140 * math.cos(a), 276 + 140 * math.sin(a))], fill=acc, width=28)
    d.ellipse([228, 248, 284, 304], fill=acc)
    return _f(im, size)


def tag(size=110, acc=ACCENT):                           # "jual", label harga
    im = _c(); d = ImageDraw.Draw(im)
    d.line([(90, 80), (290, 80), (450, 240), (290, 430), (90, 240), (90, 80)], fill=WHITE, width=LW, joint="curve")
    d.ellipse([140, 130, 200, 190], fill=acc)
    return _f(im, size)


def cart(size=110, acc=ACCENT):                          # "beli", keranjang
    im = _c(); d = ImageDraw.Draw(im)
    d.line([(40, 100), (110, 100), (175, 330), (400, 330), (450, 170), (135, 170)], fill=WHITE, width=LW - 4, joint="curve")
    d.ellipse([190, 370, 250, 430], fill=acc); d.ellipse([340, 370, 400, 430], fill=acc)
    return _f(im, size)


ALL = {"skyline": skyline, "quote": quote, "reply": reply, "thumbs_down": thumbs_down, "broken_link": broken_link,
       "swap": swap, "warning": warning, "pin": pin, "question": question, "dial": dial, "tag": tag, "cart": cart}

if __name__ == "__main__":
    sheet = Image.new("RGB", (len(ALL) * 150, 340), (21, 21, 21))
    blue = Image.new("RGB", (len(ALL) * 150, 170), (37, 64, 190)); sheet.paste(blue, (0, 170))
    for i, (n, fn) in enumerate(ALL.items()):
        a = fn(120, ACCENT); sheet.paste(a, (i * 150 + 15, 25), a)
        b = fn(120, (150, 170, 255)); sheet.paste(b, (i * 150 + 15, 195), b)
    sheet.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tmp", "ikon_sheet.png"))
