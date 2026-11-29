#!/usr/bin/env python3
"""GAYA KINETIC (brand kit v1.1). Memakai helper dari gaya_clean.py.
Pakai: python3 gaya_kinetic.py bahan/test.mp4 MULAI DURASI GESER_X out.mp4 [crf]
"""
import os, sys, math, json, re, subprocess
from PIL import Image, ImageDraw, ImageFilter
import gaya_clean as gc
from gaya_clean import W, H, FPS, POP_B, POP_M, canvas, text_w, draw_text, with_shadow, S, save, TMP

LIME = (200, 251, 62)      # #C8FB3E
BLACK = (8, 9, 14)         # #08090E
PAPER = (239, 240, 245)    # #EFF0F5
INK = (21, 21, 21)
WHITE = (255, 255, 255)
GREY = (150, 156, 172)


# ---------- ikon (digambar 4x) ----------
def ic(): return Image.new("RGBA", (512, 512), (0, 0, 0, 0))
def fin(im, size): return im.resize((size, size), Image.LANCZOS)


def icon_heart(color, size=84):
    im = ic(); d = ImageDraw.Draw(im)
    pts = []
    for i in range(0, 361, 4):
        t = math.radians(i)
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((256 + x * 11, 240 + y * 11))
    d.line(pts + [pts[0]], fill=color, width=26, joint="curve")
    return fin(im, size)


def icon_bike(color, size=96):
    im = ic(); d = ImageDraw.Draw(im); lw = 22
    d.ellipse([40, 270, 190, 420], outline=color, width=lw)
    d.ellipse([322, 270, 472, 420], outline=color, width=lw)
    d.line([115, 345, 215, 190, 330, 190, 397, 345], fill=color, width=lw, joint="curve")
    d.line([215, 190, 190, 150, 250, 150], fill=color, width=lw, joint="curve")
    d.line([330, 190, 360, 130, 420, 120], fill=color, width=lw, joint="curve")
    return fin(im, size)


def icon_book(color, size=40):
    im = ic(); d = ImageDraw.Draw(im); lw = 36
    d.rounded_rectangle([90, 60, 420, 450], radius=40, outline=color, width=lw)
    d.line([160, 140, 340, 140], fill=color, width=lw)
    return fin(im, size)


def icon_person(color, size=40):
    im = ic(); d = ImageDraw.Draw(im); lw = 36
    d.ellipse([170, 50, 340, 220], outline=color, width=lw)
    d.arc([90, 250, 420, 560], 180, 360, fill=color, width=lw)
    return fin(im, size)


def icon_house(color, size=40):
    im = ic(); d = ImageDraw.Draw(im); lw = 36
    d.line([60, 240, 256, 60, 452, 240], fill=color, width=lw, joint="curve")
    d.line([110, 220, 110, 450, 402, 450, 402, 220], fill=color, width=lw, joint="curve")
    return fin(im, size)


# ---------- layer ----------
def seg_width(segs, f):
    return sum(f.getlength(t) for t, _ in segs)


def caption_pill(segs, cy=905, size=24):
    """pil gelap, teks putih dengan kata kunci lemon (segs = [(teks, warna)])"""
    L = canvas(); d = ImageDraw.Draw(L)
    f = POP_M(size)
    tw = seg_width(segs, f)
    h = size + 26
    x0 = 360 - tw / 2 - 22
    d.rounded_rectangle([x0, cy - h / 2, x0 + tw + 44, cy + h / 2], radius=h / 2, fill=BLACK + (225,))
    x = 360 - tw / 2
    for t, c in segs:
        d.text((x, cy - size * 0.68), t, font=f, fill=c)
        x += f.getlength(t)
    return L


def label(txt, y, color=LIME, cx=360, size=17):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, cx, y, txt, POP_M(size), color, spacing=5)
    return L


def words_layers(words, y, size, gap=22):
    """tiap kata satu layer (masuk berurutan). words = [(teks, warna)]"""
    f = POP_B(size)
    total = sum(f.getlength(t) for t, _ in words) + gap * (len(words) - 1)
    x = 360 - total / 2
    out = []
    for t, c in words:
        L = canvas(); d = ImageDraw.Draw(L)
        d.text((x, y), t, font=f, fill=c)
        out.append(with_shadow(L, blur=12, alpha=0.5) if c == WHITE else with_shadow(L, blur=10, alpha=0.4))
        x += f.getlength(t) + gap
    return out


def text_layer(txt, y, size, color, cx=360, bold=True):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, cx, y, txt, POP_B(size) if bold else POP_M(size), color)
    return L


def slide_bg(dark):
    base = Image.new("RGBA", (W, H), (BLACK if dark else PAPER) + (255,))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([-100, 250, W + 100, 1050], fill=60 if dark else 90)
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    tint = Image.new("RGBA", (W, H), (28, 34, 60, 255) if dark else (255, 255, 255, 255))
    return Image.composite(tint, base, glow)


def chip(txt, sub, icon, cy, x0=44):
    L = canvas(); d = ImageDraw.Draw(L)
    f = POP_B(22); fs = POP_M(13)
    tw = max(f.getlength(txt), fs.getlength(sub))
    w = tw + 78; h = 62
    d.rounded_rectangle([x0, cy - h / 2, x0 + w, cy + h / 2], radius=12, fill=BLACK + (235,))
    L.alpha_composite(icon, (x0 + 16, int(cy - icon.height / 2)))
    d.text((x0 + 66, cy - 22), txt, font=f, fill=WHITE)
    d.text((x0 + 66, cy + 6), sub, font=fs, fill=LIME)
    return L


def pill_black(txt, cy):
    L = canvas(); d = ImageDraw.Draw(L)
    f = POP_B(24); tw = f.getlength(txt); h = 56
    d.rounded_rectangle([360 - tw / 2 - 28, cy - h / 2, 360 + tw / 2 + 28, cy + h / 2], radius=28, fill=BLACK + (255,))
    d.text((360 - tw / 2, cy - 17), txt, font=f, fill=LIME)
    return with_shadow(L, blur=10, alpha=0.18)


def strike(y, x0, x1):
    im = Image.new("RGBA", (int(x1 - x0), 8), LIME + (255,))
    return im


def dot_layer(cx, txt):
    L = canvas(); d = ImageDraw.Draw(L)
    d.ellipse([cx - 14, 876, cx + 14, 904], fill=INK)
    d.ellipse([cx - 7, 883, cx + 7, 897], fill=LIME)
    draw_text(d, cx, 920, txt, POP_M(20), INK)
    return L


def line_layer():
    L = canvas(); d = ImageDraw.Draw(L)
    d.rectangle([200, 888, 520, 892], fill=INK)
    return L


def bar_png():
    im = Image.new("RGBA", (W, 12), LIME + (255,))
    ImageDraw.Draw(im).rectangle([0, 10, W, 12], fill=INK + (255,))
    return im


def badge_png():
    L = Image.new("RGBA", (96, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([0, 0, 95, 39], radius=20, fill=LIME)
    d.text((48, 21), "+1%", font=POP_B(22), fill=INK, anchor="mm")
    return L


def main():
    src, ss, dur, gx, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    crf = sys.argv[6] if len(sys.argv) > 6 else "23"
    L = []

    def add(name, img, s, e, slide=26, x=0, fade=0.12):
        L.append(dict(name=name, png=save(img, name + ".png"), s=s, e=min(e, dur), slide=slide, fade=fade))

    # --- A: wajah 0-3.8 (hook, judul raksasa per kata) ---
    add("a_label", label("GAGAL DI", 118), 0.05, 3.8, slide=12)
    for i, lay in enumerate(words_layers([("umur", WHITE), ("19", LIME)], 150, 112)):
        add(f"a_t{i}", lay, 0.12 + 0.3 * i, 3.8, slide=34)
    add("a_cap1", caption_pill([("gagal di ", WHITE), ("umur", LIME)]), 0.2, 2.2, slide=14)
    add("a_cap2", caption_pill([("enggak sama ", WHITE), ("kayak", LIME)]), 2.25, 3.8, slide=14)
    # --- B: slide hitam 3.8-6.0 ---
    add("b_bg", slide_bg(True), 3.8, 6.0, slide=0, fade=0.1)
    hl = canvas(); gc.paste_icon(hl, icon_heart(LIME), 360, 520)
    add("b_heart", hl, 3.9, 6.0, slide=22)
    add("b_small", text_layer("orang yang gagal di umur 40", 590, 24, GREY, bold=False), 4.05, 6.0, slide=22)
    add("b_mid", text_layer("bakalan jauh lebih", 640, 46, WHITE), 4.3, 6.0, slide=26)
    add("b_big", text_layer("hurting", 690, 132, LIME), 4.65, 6.0, slide=40)
    add("b_foot", label("DARIPADA YANG GAGAL DI", 870, GREY, size=15), 5.1, 6.0, slide=12)
    # --- C: wajah 6.0-8.0, judul dicoret + chip bertumpuk ---
    add("c_label", label("BELUM PUNYA", 118), 6.05, 8.0, slide=12)
    add("c_title", text_layer("tanggungan", 150, 92, WHITE), 6.1, 8.0, slide=30)
    strike_png = save(strike(0, 0, 400), "strike.png")
    icons = [icon_book(LIME), icon_house(LIME), icon_person(LIME)]
    for i, (t, sub) in enumerate([("Kuliah", "yang masih"), ("SMA", "yang masih"), ("Baru lulus", "bahkan")]):
        add(f"c_chip{i}", chip(t, sub, icons[i], 540 + i * 74), 6.3 + 0.25 * i, 8.0, slide=24)
    add("c_cap", caption_pill([("yang masih ", WHITE), ("kuliah", LIME)]), 6.1, 8.0, slide=14)
    # --- D: slide putih 8.0-10 ---
    add("d_bg", slide_bg(False), 8.0, dur, slide=0, fade=0.1)
    add("d_label", label("KAYAK LU BELUM", 470, INK, size=16), 8.05, dur, slide=12)
    il = canvas(); gc.paste_icon(il, icon_bike(INK), 360, 570)
    add("d_icon", il, 8.1, dur, slide=22)
    add("d_big", text_layer("sewa motor", 620, 84, INK), 8.3, dur, slide=34)
    add("d_pill", pill_black("belum punya tanggungan", 770), 8.7, dur, slide=22)
    add("d_small", text_layer("cicilan", 830, 22, (110, 114, 126), bold=False), 8.9, dur, slide=12)
    add("d_line", line_layer(), 9.0, dur, slide=0)
    for i, (cx, t) in enumerate([(200, "motor"), (360, "rumah"), (520, "mobil")]):
        add(f"d_dot{i}", dot_layer(cx, t), 9.0 + 0.3 * i, dur, slide=14)
    bar = save(bar_png(), "kbar.png"); badge = save(badge_png(), "kbadge.png")

    # --- filter graph ---
    cx = int(round(gx * 1280 - 405 / 2)); cx = max(0, min(1280 - 405, cx))
    z = ("1+0.12*(min(max((t-2.2)/0.3,0),1)-min(max((t-3.6)/0.2,0),1))"
         "+0.05*min(max((t-6)/2,0),1)").replace("t", "(on/30)")
    f = [f"[0:v]crop=405:720:{cx}:0,scale=1440:2560:flags=lanczos,"
         f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.3':d=1:s={W}x{H}:fps={FPS},"
         f"eq=contrast=1.05:saturation=1.03,colorbalance=rm=0.03:bm=-0.03,noise=alls=6:allf=t,format=yuv420p[base]"]
    inputs = ["-ss", str(ss), "-t", str(dur), "-i", src]
    prev, idx = "base", 1
    for l in L:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", l["png"]]
        s, e, fi = l["s"], l["e"], l["fade"]
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={s}:d={fi}:alpha=1,fade=t=out:st={e - fi}:d={fi}:alpha=1[l{idx}]")
        ye = f"{l['slide']}*(1-min(max((t-{s})/0.22,0),1))" if l["slide"] else "0"
        f.append(f"[{prev}][l{idx}]overlay=x=0:y='{ye}':enable='between(t,{s},{e})'[v{idx}]")
        prev = f"v{idx}"; idx += 1
        if l["name"] == "c_title":   # coretan lemon menyapu kata "tanggungan"
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", strike_png]
            f.append(f"[{idx}:v]format=rgba,scale=w='max(2,400*min(max((t-6.6)/0.3,0),1))':h=8:eval=frame[st]")
            f.append(f"[{prev}][st]overlay=x=160:y=208:enable='between(t,6.6,8.0)'[vs]")
            prev = "vs"; idx += 1
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", bar]
    f.append(f"[{prev}][{idx}:v]overlay=x='-{W}+{W}*t/{dur}':y=0[vbar]"); prev = "vbar"; idx += 1
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", badge]
    bs = dur - 2
    f.append(f"[{idx}:v]format=rgba,fade=t=in:st={bs}:d=0.25:alpha=1[bd]")
    f.append(f"[{prev}][bd]overlay=x='{W}*t/{dur}-w-4':y=16:enable='gte(t,{bs})'[vout]")
    fgp = os.path.join(TMP, "graph_kinetic.txt")
    open(fgp, "w").write(";\n".join(f))

    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", src, "-vn",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("{"):]).group(0))
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + [
        "-filter_complex", open(fgp).read(), "-map", "[vout]", "-map", "0:a:0", "-af", af,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", crf, "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), out]
    subprocess.run(cmd, check=True)
    print("Selesai:", out)


if __name__ == "__main__":
    main()
