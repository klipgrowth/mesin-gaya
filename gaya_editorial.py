#!/usr/bin/env python3
"""GAYA EDITORIAL (brand kit v1.1). Memakai helper dari gaya_clean.py dan objek di aset/objek/.
Pakai: python3 gaya_editorial.py bahan/test.mp4 MULAI DURASI GESER_X out.mp4 [crf]
"""
import os, sys, json, re, random, subprocess
from PIL import Image, ImageDraw, ImageFilter
import gaya_clean as gc
from gaya_clean import W, H, FPS, POP_B, POP_M, SERIF, canvas, text_w, draw_text, with_shadow, save, TMP

PAPER = (231, 232, 237)    # #E7E8ED
NAVY = (11, 18, 32)        # #0B1220
LEMON = (217, 249, 94)     # #D9F95E
INK = (21, 21, 21)
WHITE = (255, 255, 255)
GREY = (120, 124, 136)
OBJ = os.path.join(gc.ASET, "objek")


def paper_bg(dark=False):
    base = Image.new("RGBA", (W, H), (NAVY if dark else PAPER) + (255,))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([-120, 300, W + 120, 1000], fill=70 if dark else 110)
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    tint = Image.new("RGBA", (W, H), (30, 42, 70, 255) if dark else (250, 250, 252, 255))
    return Image.composite(tint, base, glow)


def frame_marks(dark=False, left="1% LEBIH BAIK", right="CARA LIHAT"):
    """barcode kecil di atas tengah + teks vertikal di tepi"""
    L = canvas(); d = ImageDraw.Draw(L)
    col = (150, 156, 175) if dark else INK
    rnd = random.Random(7); x = 330
    while x < 390:
        wbar = rnd.choice([1, 1, 2, 3]); d.rectangle([x, 120, x + wbar, 136], fill=col); x += wbar + rnd.choice([2, 3, 4])
    for txt, px, rot in [(left, 34, 90), (right, 680, 270)]:
        t = Image.new("RGBA", (260, 30), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
        draw_text(td, 130, 4, txt, POP_M(13), col, spacing=4)
        t = t.rotate(rot, expand=True)
        L.alpha_composite(t, (px - t.width // 2, 640 - t.height // 2))
    return L


def object_layers(name, cy, maxw=470, maxh=400, plat=False):
    im = Image.open(os.path.join(OBJ, f"obj-{name}.png")).convert("RGBA")
    s = min(maxw / im.width, maxh / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    sh = canvas(); sd = ImageDraw.Draw(sh)
    sw = im.width * 0.62
    flat = name in ("bohlam", "tameng", "singapura", "balas", "lonceng", "jabat", "peta")
    if not flat: sd.ellipse([360 - sw / 2, cy + im.height / 2 - 6, 360 + sw / 2, cy + im.height / 2 + 22], fill=(0, 0, 0, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    ob = canvas()
    if plat:
        pw, ph = im.width + 50, im.height + 50
        pl = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); ImageDraw.Draw(pl).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=22, fill=PAPER + (255,))
        ob.alpha_composite(pl, (int(360 - pw / 2), int(cy - ph / 2)))
    ob.alpha_composite(im, (int(360 - im.width / 2), int(cy - im.height / 2)))
    if name in ("singapura", "peta", "balas", "lonceng", "jabat") or plat: ob = with_shadow(ob, blur=14, alpha=0.28)
    return sh, ob


def line_text(txt, y, size=30, color=INK, bold=False):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, 360, y, txt, POP_B(size) if bold else POP_M(size), color)
    return L


def serif_text(txt, y, size=84, color=INK):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, 360, y, txt, SERIF(size), color)
    return L


def lemon_box(txt, cy, size=34):
    L = canvas(); d = ImageDraw.Draw(L)
    f = POP_B(size); tw = f.getlength(txt)
    d.rounded_rectangle([360 - tw / 2 - 20, cy - size * 0.95, 360 + tw / 2 + 20, cy + size * 0.95], radius=5, fill=LEMON)
    d.text((360 - tw / 2, cy - size * 0.78), txt, font=f, fill=INK)
    return with_shadow(L, blur=8, alpha=0.18)


def white_caption(lines, y=840, size=32):
    L = canvas(); d = ImageDraw.Draw(L)
    for i, t in enumerate(lines):
        draw_text(d, 360, y + i * (size + 12), t, POP_B(size), WHITE)
    return with_shadow(L, blur=9, alpha=0.6)


def tiny_label(txt, y, color=WHITE, size=15):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, 360, y, txt, POP_M(size), color, spacing=5)
    return with_shadow(L, blur=6, alpha=0.5)


def underline_png(w):
    return Image.new("RGBA", (w, 7), LEMON + (255,))


def notif(title, sub, cy, x0=40, icon=None):
    L = canvas(); d = ImageDraw.Draw(L)
    ft, fs = POP_B(21), POP_M(14)
    w = max(ft.getlength(title), fs.getlength(sub)) + 96; h = 72
    d.rounded_rectangle([x0, cy - h / 2, x0 + w, cy + h / 2], radius=16, fill=WHITE + (245,))
    if icon:
        d.rounded_rectangle([x0 + 16, cy - 20, x0 + 56, cy + 20], radius=10, fill=LEMON)
        ic = Image.open(os.path.join(OBJ, f"obj-{icon}.png")).convert("RGBA"); ic.thumbnail((32, 32), Image.LANCZOS)
        L.alpha_composite(ic, (x0 + 36 - ic.width // 2, cy - ic.height // 2))
    else:
        d.rounded_rectangle([x0 + 16, cy - 18, x0 + 52, cy + 18], radius=9, fill=INK)
        d.ellipse([x0 + 27, cy - 7, x0 + 41, cy + 7], fill=LEMON)
    d.text((x0 + 70, cy - 25), title, font=ft, fill=INK)
    d.text((x0 + 70, cy + 4), sub, font=fs, fill=GREY)
    return with_shadow(L, blur=12, alpha=0.3)


def x_icon():
    L = canvas(); d = ImageDraw.Draw(L)
    d.ellipse([336, 306, 384, 354], outline=(150, 156, 175), width=3)
    d.line([349, 319, 371, 341], fill=(150, 156, 175), width=3); d.line([371, 319, 349, 341], fill=(150, 156, 175), width=3)
    return L


def vs_line():
    L = canvas(); d = ImageDraw.Draw(L)
    d.line([70, 700, 650, 700], fill=(60, 70, 95), width=2)
    d.rounded_rectangle([336, 686, 384, 714], radius=14, fill=NAVY, outline=(90, 100, 130), width=2)
    d.text((360, 701), "VS", font=POP_B(13), fill=(190, 196, 215), anchor="mm")
    return L


def bar_png():
    im = Image.new("RGBA", (W, 12), LEMON + (255,)); ImageDraw.Draw(im).rectangle([0, 10, W, 12], fill=INK + (255,)); return im


def badge_png():
    L = Image.new("RGBA", (96, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([0, 0, 95, 39], radius=20, fill=LEMON); d.text((48, 21), "+1%", font=POP_B(22), fill=INK, anchor="mm")
    return L


def main():
    src, ss, dur, gx, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    crf = sys.argv[6] if len(sys.argv) > 6 else "23"
    L = []

    def add(name, img, s, e, slide=24, fade=0.14):
        L.append(dict(name=name, png=save(img, name + ".png"), s=s, e=min(e, dur), slide=slide, fade=fade))

    # --- A: kartu putih 0-2.6 (hook) ---
    add("a_bg", paper_bg(), 0.0, 2.6, slide=0, fade=0.01)
    add("a_marks", frame_marks(), 0.0, 2.6, slide=0, fade=0.01)
    add("a_l1", line_text("ini gimana caranya kita bisa", 330), 0.15, 2.6, slide=14)
    add("a_serif", serif_text("ngelihat", 372), 0.75, 2.6, slide=22)
    sh, ob = object_layers("kaca-pembesar", 705, 470, 340)
    add("a_objsh", sh, 0.3, 2.6, slide=0); add("a_obj", ob, 0.3, 2.6, slide=34)
    add("a_box", lemon_box("MENDAPATKAN UANG.", 930), 1.1, 2.6, slide=18)
    # --- B: wajah 2.6-4.6 ---
    add("b_label", tiny_label("LU GAK AKAN PERNAH", 655), 2.75, 4.6, slide=10)
    add("b_serif", with_shadow(serif_text("mendapatkan uang", 680, 70, WHITE), 8, 0.55), 2.85, 4.6, slide=20)
    ul = Image.new("RGBA", (400, 7), LEMON + (255,)); ul_png = save(ul, "ul.png")
    add("b_cap", white_caption(["kalau lu lihat dunia ini", "sebagai tempat orang"]), 2.7, 4.6, slide=14)
    # --- C: slide navy X vs Y 4.6-7.0 ---
    add("c_bg", paper_bg(True), 4.6, 7.0, slide=0, fade=0.1)
    add("c_marks", frame_marks(True, "1% LEBIH BAIK", "DUA CARA"), 4.6, 7.0, slide=0, fade=0.1)
    add("c_label", tiny_label("DUA CARA LIHAT DUNIA", 175, (150, 156, 175)), 4.7, 7.0, slide=10)
    add("c_x", x_icon(), 4.75, 7.0, slide=16)
    add("c_s", line_text("lomba cari", 395, 30, (150, 156, 175)), 4.9, 7.0, slide=16)
    add("c_big", line_text("UANG", 430, 150, (205, 210, 225), bold=True), 5.1, 7.0, slide=30)
    add("c_vs", vs_line(), 5.5, 7.0, slide=0)
    sh2, ob2 = object_layers("bohlam", 900, 330, 330)
    add("c_obj", ob2, 5.7, 7.0, slide=28)
    # --- D: wajah + notifikasi 7.0-8.4 ---
    add("d_label", tiny_label("ADA ORANG YANG", 520), 7.05, 8.4, slide=10)
    add("d_n1", notif("Gak punya waktu", "kerjaan numpuk", 590), 7.15, 8.4, slide=22)
    add("d_n2", notif("Waktunya habis", "sekarang", 678), 7.45, 8.4, slide=22)
    add("d_cap", white_caption(["tapi lu cuma punya", "24 jam sehari"]), 7.1, 8.4, slide=14)
    # --- E: kartu putih 8.4-10 ---
    add("e_bg", paper_bg(), 8.4, dur, slide=0, fade=0.1)
    add("e_marks", frame_marks(False, "1% LEBIH BAIK", "MULAI USAHA"), 8.4, dur, slide=0, fade=0.1)
    add("e_l1", line_text("ada ibu yang gak tau", 330), 8.5, dur, slide=14)
    add("e_serif", serif_text("memulai usaha", 372), 8.85, dur, slide=22)
    sh3, ob3 = object_layers("toko", 705, 500, 300)
    add("e_objsh", sh3, 8.7, dur, slide=0); add("e_obj", ob3, 8.7, dur, slide=30)
    add("e_box", lemon_box("BINGUNG.", 930), 9.2, dur, slide=18)
    bar = save(bar_png(), "ebar.png"); badge = save(badge_png(), "ebadge.png")

    # --- filter graph ---
    cx = int(round(gx * 1280 - 405 / 2)); cx = max(0, min(1280 - 405, cx))
    z = ("1+0.12*(min(max((t-2.7)/0.3,0),1)-min(max((t-4.5)/0.1,0),1))"
         "+0.05*min(max((t-7)/1.4,0),1)").replace("t", "(on/30)")
    f = [f"[0:v]crop=405:720:{cx}:0,scale=1440:2560:flags=lanczos,"
         f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.3':d=1:s={W}x{H}:fps={FPS},"
         f"eq=contrast=1.05:saturation=1.03,colorbalance=rm=0.03:bm=-0.03,noise=alls=6:allf=t,format=yuv420p[base]"]
    inputs = ["-ss", str(ss), "-t", str(dur), "-i", src]
    prev, idx = "base", 1
    for l in L:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", l["png"]]
        s, e, fi = l["s"], l["e"], l["fade"]
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={s}:d={fi}:alpha=1,fade=t=out:st={e - fi}:d={fi}:alpha=1[l{idx}]")
        ye = f"{l['slide']}*(1-min(max((t-{s})/0.28,0),1))" if l["slide"] else "0"
        f.append(f"[{prev}][l{idx}]overlay=x=0:y='{ye}':enable='between(t,{s},{e})'[v{idx}]")
        prev = f"v{idx}"; idx += 1
        if l["name"] == "b_serif":   # garis bawah lemon menyapu
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", ul_png]
            f.append(f"[{idx}:v]format=rgba,scale=w='max(2,400*min(max((t-3.2)/0.35,0),1))':h=7:eval=frame[ul]")
            f.append(f"[{prev}][ul]overlay=x=160:y=772:enable='between(t,3.2,4.6)'[vu]")
            prev = "vu"; idx += 1
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", bar]
    f.append(f"[{prev}][{idx}:v]overlay=x='-{W}+{W}*t/{dur}':y=0[vbar]"); prev = "vbar"; idx += 1
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", badge]
    bs = dur - 2
    f.append(f"[{idx}:v]format=rgba,fade=t=in:st={bs}:d=0.25:alpha=1[bd]")
    f.append(f"[{prev}][bd]overlay=x='{W}*t/{dur}-w-4':y=16:enable='gte(t,{bs})'[vout]")
    fgp = os.path.join(TMP, "graph_editorial.txt"); open(fgp, "w").write(";\n".join(f))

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
