#!/usr/bin/env python3
"""GAYA CLEAN (brand kit v1.1). Layer PNG dibuat dengan Pillow, digabung dengan ffmpeg.
Pakai: python3 gaya_clean.py bahan/test.mp4 MULAI DURASI GESER_X out.mp4 [crf]
"""
import os, sys, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 720, 1280, 30
BLUE_CARD = (37, 64, 190)      # #2540BE
ACCENT = (75, 106, 245)        # #4B6AF5
ACCENT_LIGHT = (150, 170, 255) # serif miring di atas video (lebih terang agar terbaca)
WHITE = (255, 255, 255)
INK = (21, 21, 21)

HERE = os.path.dirname(os.path.abspath(__file__))
ASET = os.path.join(HERE, "aset")
TMP = os.path.join(HERE, "tmp")
os.makedirs(TMP, exist_ok=True)


def font(name, size, var=None):
    f = ImageFont.truetype(os.path.join(ASET, name), size)
    if var:
        try:
            f.set_variation_by_axes([var])
        except Exception:
            pass
    return f


def POP_B(s): return font("Poppins-Bold.ttf", s)
def POP_M(s): return font("Poppins-Medium.ttf", s)
def SERIF(s):
    if os.path.exists(os.path.join(ASET, "Lora-Italic-500.ttf")): return font("Lora-Italic-500.ttf", s)      # statis (tanpa FreeType variable)
    return font("Lora-Italic-Variable.ttf", s, 500)


def canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def text_w(txt, f, spacing=0):
    return sum(f.getlength(c) + spacing for c in txt) - spacing if spacing else f.getlength(txt)


def draw_text(d, cx, y, txt, f, fill, spacing=0, anchor_x="c"):
    w = text_w(txt, f, spacing)
    x = cx - w / 2 if anchor_x == "c" else (cx if anchor_x == "l" else cx - w)
    if spacing:
        for c in txt:
            d.text((x, y), c, font=f, fill=fill)
            x += f.getlength(c) + spacing
    else:
        d.text((x, y), txt, font=f, fill=fill)
    return w


def with_shadow(layer, blur=10, alpha=0.55):
    """bayangan lembut di bawah teks supaya terbaca di atas video"""
    a = layer.split()[3]
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: int(v * alpha)))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh)
    out.alpha_composite(layer)
    return out


# ---------------- ikon garis (digambar 4x lalu diperkecil) ----------------
def icon_canvas(): return Image.new("RGBA", (128 * 4, 128 * 4), (0, 0, 0, 0))
def S(v): return [c * 4 for c in v]


def icon_finish(im, size):
    return im.resize((size, size), Image.LANCZOS)


def icon_trophy(size=110):
    im = icon_canvas(); d = ImageDraw.Draw(im); lw = 28
    d.line(S([36, 20, 92, 20, 92, 52, 80, 72, 48, 72, 36, 52, 36, 20]), fill=WHITE, width=lw, joint="curve")
    d.arc(S([12, 26, 46, 60]), 90, 270, fill=WHITE, width=lw)
    d.arc(S([82, 26, 116, 60]), 270, 90, fill=WHITE, width=lw)
    d.line(S([64, 72, 64, 94]), fill=WHITE, width=lw)
    d.rounded_rectangle(S([40, 94, 88, 108]), radius=24, outline=WHITE, width=lw)
    d.ellipse(S([54, 34, 74, 54]), fill=ACCENT)
    return icon_finish(im, size)


def icon_hourglass(size=110):
    im = icon_canvas(); d = ImageDraw.Draw(im); lw = 28
    d.polygon(S([48, 90, 80, 90, 64, 72]), fill=ACCENT)
    d.polygon(S([40, 24, 88, 24, 64, 62]), fill=ACCENT)
    d.line(S([34, 16, 94, 16]), fill=WHITE, width=lw)
    d.line(S([34, 112, 94, 112]), fill=WHITE, width=lw)
    d.line(S([40, 16, 40, 28, 64, 64, 40, 100, 40, 112]), fill=WHITE, width=lw, joint="curve")
    d.line(S([88, 16, 88, 28, 64, 64, 88, 100, 88, 112]), fill=WHITE, width=lw, joint="curve")
    return icon_finish(im, size)


def icon_target(size=110):
    im = icon_canvas(); d = ImageDraw.Draw(im)
    for r, c in [(60, WHITE), (48, ACCENT), (35, WHITE), (22, ACCENT), (9, INK)]:
        d.ellipse(S([64 - r, 64 - r, 64 + r, 64 + r]), fill=c)
    return icon_finish(im, size)


def icon_magnifier(size=96):
    im = icon_canvas(); d = ImageDraw.Draw(im); lw = 24
    d.ellipse(S([18, 14, 90, 86]), outline=WHITE, width=lw)
    d.line(S([78, 78, 108, 108]), fill=WHITE, width=lw)
    f = ImageFont.truetype(os.path.join(ASET, "Poppins-Bold.ttf"), 44 * 4)
    d.text((54 * 4, 50 * 4), "!", font=f, fill=WHITE, anchor="mm")
    return icon_finish(im, size)


def paste_icon(layer, icon, cx, cy):
    layer.alpha_composite(icon, (int(cx - icon.width / 2), int(cy - icon.height / 2)))


# ---------------- layer ----------------
def pill(layer, cx, cy, txt, f, fill, color, padx=22, pady=11, spacing=2):
    d = ImageDraw.Draw(layer)
    tw = text_w(txt, f, spacing)
    h = f.size + pady * 2
    box = [cx - tw / 2 - padx, cy - h / 2, cx + tw / 2 + padx, cy + h / 2]
    d.rounded_rectangle(box, radius=h / 2 if h < 70 else 18, fill=fill)
    draw_text(d, cx, cy - f.size * 0.68, txt, f, color, spacing)


def caption_line(txt, y_top=852, size=34):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, 360, y_top, txt, POP_B(size), WHITE)
    return with_shadow(L)


def serif_line(txt, y_top, size=74, color=ACCENT_LIGHT):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, 360, y_top, txt, SERIF(size), color)
    return with_shadow(L, blur=8, alpha=0.5)


def label_line(txt, y_top):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, 360, y_top, txt, POP_M(18), WHITE, spacing=4)
    return with_shadow(L, blur=6, alpha=0.5)


def icon_layer(icon, cy=770):
    L = canvas(); paste_icon(L, icon, 360, cy)
    return with_shadow(L, blur=8, alpha=0.45)


def keyword_pill_layer(txt, cy=790):
    L = canvas(); pill(L, 360, cy, txt, POP_B(19), ACCENT, WHITE, padx=20, pady=10, spacing=3)
    return L


def card_layer():
    """kartu biru polos + label kecil + judul kecil (tanpa kata serif besar)"""
    base = Image.new("RGBA", (W, H), BLUE_CARD + (255,))
    # gradasi halus: tengah sedikit lebih terang
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-80, 280, W + 80, 1100], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    light = Image.new("RGBA", (W, H), (110, 140, 255, 255))
    base = Image.composite(light, base, glow)
    d = ImageDraw.Draw(base)
    draw_text(d, 70, 150, "1% LEBIH BAIK", POP_M(17), WHITE, spacing=4, anchor_x="l")
    draw_text(d, 600, 150, "CARA LIHAT", POP_M(17), WHITE, spacing=4, anchor_x="r")
    paste_icon(base, icon_magnifier(88), 360, 470)
    draw_text(d, 360, 560, "dunia ini lomba cari", POP_M(32), WHITE)
    return base


def card_word_layer():
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, 360, 600, "masalah.", SERIF(150), WHITE)
    return L


def card_pill(txt, tag, cy, dark):
    L = canvas()
    d = ImageDraw.Draw(L)
    f = POP_B(26); ft = POP_M(15)
    tw = f.getlength(txt); tg = text_w(tag, ft, 3)
    pw = tw + tg + 70; h = 58
    x0 = 360 - pw / 2
    d.rounded_rectangle([x0, cy - h / 2, x0 + pw, cy + h / 2], radius=10,
                        fill=(13, 24, 90) if dark else WHITE)
    col = WHITE if dark else INK
    d.text((x0 + 26, cy - 17), txt, font=f, fill=col)
    draw_text(d, x0 + 26 + tw + 14, cy - 8, tag, ft, (160, 175, 255) if dark else (110, 110, 120), spacing=3, anchor_x="l")
    return with_shadow(L, blur=10, alpha=0.25)


def bar_track(txt="WAKTU"):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, 360, 988, txt, POP_M(14), WHITE, spacing=4)
    d.rounded_rectangle([230, 1012, 490, 1018], radius=3, fill=(255, 255, 255, 90))
    return L


def bar_fill():
    im = Image.new("RGBA", (260, 6), ACCENT + (255,))
    return im


def badge():
    L = Image.new("RGBA", (96, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([0, 0, 95, 39], radius=20, fill=ACCENT)
    d.text((48, 21), "+1%", font=POP_B(22), fill=WHITE, anchor="mm")
    return L


def save(img, name):
    p = os.path.join(TMP, name)
    img.save(p)
    return p


def main():
    src, ss, dur, gx, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    crf = sys.argv[6] if len(sys.argv) > 6 else "23"

    # ---- timeline (detik) ----
    CARD_S, CARD_E = 3.9, 6.4
    # (nama, png, start, end, y_awal, slide_px)
    L = []
    def add(name, img, s, e, slide=14, x=0, y=0):
        L.append(dict(name=name, png=save(img, name + ".png"), s=s, e=min(e, dur), slide=slide, x=x, y=y))

    # hook 0-2.4: pil kata kunci + caption + serif
    add("hook_pill", keyword_pill_layer("CARA LIHAT DUNIA", 780), 0.15, 2.4)
    add("hook_cap", caption_line("gimana caranya"), 0.25, 2.4)
    add("hook_serif", serif_line("ngelihat", 895), 1.0, 2.4)
    # 2.4-3.9 punch-in
    add("p2_icon", icon_layer(icon_trophy(), 790), 2.4, 3.9)
    add("p2_cap", caption_line("jangan lihat dunia sebagai"), 2.45, 3.9)
    # kartu biru 3.9-6.4
    add("card", card_layer(), CARD_S, CARD_E, slide=0)
    add("card_word", card_word_layer(), CARD_S + 0.5, CARD_E, slide=18)
    add("card_pill1", card_pill("waktu", "HABIS", 880, False), CARD_S + 1.0, CARD_E, slide=14)
    add("card_pill2", card_pill("keputusan", "BINGUNG", 955, True), CARD_S + 1.3, CARD_E, slide=14)
    # 6.4-8.0 wajah
    add("p4_label", label_line("LU HARUS LIHAT", 700), 6.45, 8.0)
    add("p4_icon", icon_layer(icon_target(), 790), 6.45, 8.0)
    add("p4_cap", caption_line("dunia ini adalah tempat"), 6.5, 8.0)
    add("p4_serif", serif_line("lomba", 895), 7.0, 8.0)
    # 8.0-10 punch-in + hourglass + mini bar
    add("p5_icon", icon_layer(icon_hourglass(), 790), 8.05, dur)
    add("p5_cap", caption_line("gak punya"), 8.1, dur)
    add("p5_serif", serif_line("waktu", 895), 8.5, dur)
    add("p5_track", bar_track(), 8.4, dur, slide=0)
    fill_png = save(bar_fill(), "fill.png")
    badge_png = save(badge(), "badge.png")

    # ---- filter graph ----
    cx = int(round(gx * 1280 - 405 / 2)); cx = max(0, min(1280 - 405, cx))
    ZOOM = ("1+0.12*(min(max((t-2)/0.4,0),1)-min(max((t-3.7)/0.2,0),1))"
            "+0.10*min(max((t-8)/0.4,0),1)").replace("t", "(on/30)")
    f = []
    f.append(f"[0:v]crop=405:720:{cx}:0,scale=1440:2560:flags=lanczos,"
             f"zoompan=z='{ZOOM}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.3':d=1:s={W}x{H}:fps={FPS},"
             f"eq=contrast=1.05:saturation=1.03,colorbalance=rm=0.03:bm=-0.03,"
             f"noise=alls=6:allf=t,format=yuv420p[base]")
    f.append(f"color=c=0x4B6AF5:s={W}x10:r={FPS}:d={dur}[barsrc]")
    prev = "base"
    inputs = ["-ss", str(ss), "-t", str(dur), "-i", src]
    idx = 1
    for l in L:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", l["png"]]
        s, e = l["s"], l["e"]
        fi = min(0.2, (e - s) / 3)
        chain = f"[{idx}:v]format=rgba,fade=t=in:st={s}:d={fi}:alpha=1,fade=t=out:st={e - fi}:d={fi}:alpha=1[l{idx}]"
        f.append(chain)
        yexpr = f"{l['slide']}*(1-min(max((t-{s})/0.3,0),1))" if l["slide"] else "0"
        f.append(f"[{prev}][l{idx}]overlay=x=0:y='{yexpr}':enable='between(t,{s},{e})'[v{idx}]")
        prev = f"v{idx}"
        idx += 1
    # mini bar isi (8.4 -> dur)
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", fill_png]
    f.append(f"[{idx}:v]format=rgba,scale=w='max(2,260*min(max((t-8.4)/1.5,0),1))':h=6:eval=frame[fl]")
    f.append(f"[{prev}][fl]overlay=x=230:y=1012:enable='between(t,8.4,{dur})'[vfill]")
    prev = "vfill"; idx += 1
    # progress bar atas + badge
    f.append(f"[{prev}][barsrc]overlay=x='-{W}+{W}*t/{dur}':y=0[vbar]")
    prev = "vbar"
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", badge_png]
    bs = dur - 2
    f.append(f"[{idx}:v]format=rgba,fade=t=in:st={bs}:d=0.25:alpha=1[bd]")
    f.append(f"[{prev}][bd]overlay=x='{W}*t/{dur}-w-4':y=16:enable='gte(t,{bs})'[vout]")

    fg = ";\n".join(f)
    fgp = os.path.join(TMP, "graph.txt")
    open(fgp, "w").write(fg)
    # loudnorm dua tahap: ukur dulu, lalu terapkan agar tepat -14 LUFS, puncak -1 dB
    import json, re
    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", src, "-vn",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("{"):]).group(0))
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    cmd = ["ffmpeg", "-y", "-v", "error", "-stats"] + inputs + [
        "-filter_complex", open(fgp).read(), "-map", "[vout]", "-map", "0:a:0", "-af", af,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", crf, "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), out]
    print(" ".join(cmd[:6]), "... ->", out)
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
