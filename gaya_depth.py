#!/usr/bin/env python3
"""GAYA DEPTH (brand kit v1.1): teks raksasa di belakang badan.
Langkah: (1) render basis (crop+zoom+grade), (2) matte orang per frame dengan RVM (onnxruntime),
(3) susun: latar -> elemen di belakang orang -> orang (basis+matte) -> elemen di depan.
Pakai: python3 gaya_depth.py bahan/test.mp4 MULAI DURASI GESER_X out.mp4 [crf] [--reuse]
Perlu: aset/rvm_mobilenetv3_fp32.onnx, onnxruntime, Pillow, ffmpeg.
"""
import os, sys, json, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import gaya_clean as gc
from gaya_clean import W, H, FPS, POP_B, POP_M, canvas, text_w, draw_text, with_shadow, save, TMP, ASET

GREEN = (24, 52, 41)        # #183429
CREAM = (241, 235, 223)     # #F1EBDF
YELLOW = (241, 189, 19)     # #F1BD13
CARD = (21, 21, 21)         # #151515
INK = (21, 21, 21)
WHITE = (255, 255, 255)
GOLD = (230, 196, 90)


def LORA(s):
    if os.path.exists(os.path.join(ASET, "Lora-600.ttf")): return ImageFont.truetype(os.path.join(ASET, "Lora-600.ttf"), s)   # statis
    f = ImageFont.truetype(os.path.join(ASET, "Lora-Variable.ttf"), s)
    try: f.set_variation_by_axes([600])
    except Exception: pass
    return f


def solid_bg(color, dark=True):
    base = Image.new("RGBA", (W, H), color + (255,))
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([-150, 150, W + 150, 1150], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(190))
    tint = tuple(min(255, int(c * (1.28 if dark else 1.03))) for c in color) + (255,)
    return Image.composite(Image.new("RGBA", (W, H), tint), base, v)


def giant_text(txt, y, size, color, alpha=110, outline=True, width=1500):
    """teks raksasa (outline tipis atau isi pudar) pada kanvas lebar; digeser pelan lewat overlay"""
    f = POP_B(size)
    tw = f.getlength(txt)
    m_fill = Image.new("L", (width, H), 0); ImageDraw.Draw(m_fill).text((width / 2 - tw / 2, y), txt, font=f, fill=255)
    if outline:
        m_str = Image.new("L", (width, H), 0)
        ImageDraw.Draw(m_str).text((width / 2 - tw / 2, y), txt, font=f, fill=255, stroke_width=3, stroke_fill=255)
        mask = np.clip(np.array(m_str, np.int16) - np.array(m_fill, np.int16), 0, 255).astype(np.uint8)
        mask = Image.fromarray(mask)
    else:
        mask = m_fill
    mask = mask.point(lambda v: int(v * alpha / 255))
    L = Image.new("RGBA", (width, H), color + (0,)); L.putalpha(mask)
    return L


def pill_caption(segs, cy=905, size=24):
    L = canvas(); d = ImageDraw.Draw(L)
    f = POP_M(size); tw = sum(f.getlength(t) for t, _ in segs); h = size + 26
    x0 = 360 - tw / 2 - 22
    d.rounded_rectangle([x0, cy - h / 2, x0 + tw + 44, cy + h / 2], radius=h / 2, fill=(14, 20, 17, 228))
    x = 360 - tw / 2
    for t, c in segs:
        d.text((x, cy - size * 0.68), t, font=f, fill=c); x += f.getlength(t)
    return L


def small_label(txt, y, color=YELLOW, size=17, cx=360):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, cx, y, txt, POP_M(size), color, spacing=5)
    return L


def big_number(txt, y, color, size=170):
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, 360, y, txt, LORA(size), color)
    return with_shadow(L, blur=10, alpha=0.35) if color == WHITE else L


def tag(txt, x, y, rot=-4):
    t = Image.new("RGBA", (260, 44), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    f = POP_B(15); w = text_w(txt, f, 2) + 28
    d.rounded_rectangle([0, 4, w, 36], radius=5, fill=YELLOW)
    draw_text(d, 14 + (w - 28) / 2, 10, txt, f, INK, spacing=2)
    t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    L = canvas(); L.alpha_composite(t, (x, y)); return L


def card_umur():
    L = canvas(); d = ImageDraw.Draw(L)
    d.rounded_rectangle([60, 135, 560, 400], radius=22, fill=CARD + (245,), outline=(60, 70, 64), width=1)
    d.text((88, 168), "UMUR 40", font=POP_B(25), fill=WHITE)
    d.rounded_rectangle([88, 212, 532, 250], radius=19, fill=(48, 54, 50))
    d.text((88, 282), "UMUR 19", font=POP_B(25), fill=WHITE)
    d.rounded_rectangle([88, 326, 532, 364], radius=19, fill=(48, 54, 50))
    return with_shadow(L, blur=16, alpha=0.35)


def grow_png(w, h, color):
    im = Image.new("RGBA", (w, h), color + (255,)); d = ImageDraw.Draw(im)
    return im


def bar_label(txt, w=444, h=38):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, fill=YELLOW)
    d.text((w / 2, h / 2 + 1), txt, font=POP_B(14), fill=INK, anchor="mm")
    return im


def chip_white(txt, cy, x0=24):
    L = canvas(); d = ImageDraw.Draw(L)
    f = POP_B(19); w = f.getlength(txt) + 76; h = 50
    d.rounded_rectangle([x0, cy - h / 2, x0 + w, cy + h / 2], radius=14, fill=WHITE + (250,))
    d.rounded_rectangle([x0 + 12, cy - 13, x0 + 38, cy + 13], radius=8, fill=INK)
    d.ellipse([x0 + 19, cy - 6, x0 + 31, cy + 6], fill=YELLOW)
    d.text((x0 + 48, cy - 14), txt, font=f, fill=INK)
    return with_shadow(L, blur=12, alpha=0.28)


def card_tanggungan():
    L = canvas(); d = ImageDraw.Draw(L)
    d.rounded_rectangle([24, 140, 266, 420], radius=20, fill=CARD + (245,))
    d.text((46, 164), "TANGGUNGAN", font=POP_B(25), fill=WHITE)
    rows = ["Sewa motor", "Cicilan motor", "Cicilan rumah"]
    for i, r in enumerate(rows):
        y = 226 + i * 56
        d.text((46, y), r, font=POP_M(20), fill=(235, 235, 235) if i < 2 else (140, 146, 142))
    for i in range(2):
        y = 226 + i * 56
        d.rounded_rectangle([196, y + 2, 252, y + 26], radius=12, fill=YELLOW)
        d.text((224, y + 14), "BELUM", font=POP_B(11), fill=INK, anchor="mm")
    return with_shadow(L, blur=16, alpha=0.35)


def bar_png():
    im = Image.new("RGBA", (W, 12), YELLOW + (255,)); ImageDraw.Draw(im).rectangle([0, 10, W, 12], fill=INK + (255,)); return im


def badge_png():
    L = Image.new("RGBA", (96, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([0, 0, 95, 39], radius=20, fill=YELLOW); d.text((48, 21), "+1%", font=POP_B(22), fill=INK, anchor="mm")
    return L


def sh(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def make_base(src, ss, dur, gx, path, crf="12"):
    cx = int(round(gx * 1280 - 405 / 2)); cx = max(0, min(1280 - 405, cx))
    T = "(on/30)"
    z = (f"if(lt({T},2.4),1+0.16*min(max(({T}-0.15)/0.4,0),1),"
         f"if(lt({T},4.8),1+0.05*min(max(({T}-2.4)/2.4,0),1),"
         f"if(lt({T},7.2),1+0.10*min(max(({T}-4.8)/0.3,0),1),1+0.06*min(max(({T}-7.2)/2.8,0),1))))")
    vf = (f"crop=405:720:{cx}:0,scale=1440:2560:flags=lanczos,"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.3':d=1:s={W}x{H}:fps={FPS},"
          f"eq=contrast=1.05:saturation=1.03,colorbalance=rm=0.03:bm=-0.03,noise=alls=6:allf=t,format=yuv420p")
    sh(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", src, "-an", "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", crf, "-r", str(FPS), path])


def make_matte(base_path, matte_path, fgr_path):
    """matte orang per frame dengan RVM (onnxruntime). Tanpa opencv: frame dibaca lewat ffmpeg."""
    import onnxruntime as ort
    sess = ort.InferenceSession(os.path.join(ASET, "rvm_mobilenetv3_fp32.onnx"), providers=["CPUExecutionProvider"])
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base_path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "ffv1", matte_path], stdin=subprocess.PIPE)
    fproc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "ffv1", "-pix_fmt", "bgr0", fgr_path], stdin=subprocess.PIPE)
    st = [np.zeros((1, 1, 1, 1), np.float32) for _ in range(4)]
    ratio = np.array([0.4], np.float32)
    n = 0; prev = None; fsz = W * H * 3
    while True:
        buf = rd.stdout.read(fsz)
        if len(buf) < fsz: break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        x = (fr.astype(np.float32) / 255).transpose(2, 0, 1)[None]
        out = sess.run(None, dict(src=x, r1i=st[0], r2i=st[1], r3i=st[2], r4i=st[3], downsample_ratio=ratio))
        st = list(out[2:6])
        pha = out[1][0, 0]
        fgr = np.clip(out[0][0].transpose(1, 2, 0), 0, 1)
        fproc.stdin.write((fgr * 255).astype(np.uint8).tobytes())
        pha = np.clip((pha - 0.2) / 0.62, 0, 1)             # tegaskan tepi, buang bayangan samar
        if prev is not None: pha = 0.75 * pha + 0.25 * prev  # haluskan antar-frame
        prev = pha
        proc.stdin.write((pha * 255).astype(np.uint8).tobytes()); n += 1
        if n % 30 == 0: print(f"  matte {n} frame", flush=True)
    proc.stdin.close(); proc.wait(); fproc.stdin.close(); fproc.wait(); rd.stdout.close(); rd.wait()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    reuse = "--reuse" in sys.argv
    src, ss, dur, gx, out = args[0], float(args[1]), float(args[2]), float(args[3]), args[4]
    crf = args[5] if len(args) > 5 else "23"
    base = os.path.join(TMP, "depth_base.mp4"); matte = os.path.join(TMP, "depth_matte.mkv"); fgrp = os.path.join(TMP, "depth_fgr.mkv")
    if not (reuse and os.path.exists(base)):
        print("1/3 render basis..."); make_base(src, ss, dur, gx, base)
    if not (reuse and os.path.exists(matte) and os.path.exists(fgrp)):
        print("2/3 hitung matte orang..."); make_matte(base, matte, fgrp)
    print("3/3 susun...")

    E = []   # (grp, name, png, s, e, slide, xexpr, kind, extra)
    def add(grp, name, img, s, e, slide=0, xexpr="0", fade=0.14):
        E.append(dict(grp=grp, name=name, png=save(img, name + ".png"), s=s, e=min(e, dur), slide=slide, x=xexpr, fade=fade, kind="layer"))
    def grow(grp, name, img, x, y, s, t0, dt, wfull, h, e):
        E.append(dict(grp=grp, name=name, png=save(img, name + ".png"), s=s, e=min(e, dur), kind="grow", gx=x, gy=y, t0=t0, dt=dt, wfull=wfull, h=h))
    drift = lambda s, v=14: f"-{(1500 - W) // 2}-{v}*(t-{s})"

    # ===== A 0-2.4: hijau tua, GAGAL di belakang, "19" di atas kepala =====
    add("bg", "a_bg", solid_bg(GREEN), 0.0, 2.4, fade=0.01)
    add("behind", "a_t1", giant_text("GAGAL", 190, 330, WHITE, 120), 0.0, 2.4, xexpr=drift(0), fade=0.2)
    add("behind", "a_t2", giant_text("UMUR", 700, 300, YELLOW, 55, outline=False), 0.0, 2.4, xexpr=drift(0, -10), fade=0.2)
    add("front", "a_lab", small_label("GAGAL DI UMUR", 112), 0.1, 2.4, slide=10)
    add("front", "a_num", big_number("19", 104, WHITE, 160), 0.35, 2.4, slide=34)
    add("front", "a_cap", pill_caption([("gagal di ", WHITE), ("umur 19", YELLOW)]), 0.3, 2.4, slide=14)
    # ===== B 2.4-4.8: latar asli, kartu gelap DI BELAKANG kepala =====
    add("behind", "b_t", giant_text("40", 240, 520, GOLD, 105), 2.4, 4.8, xexpr=drift(2.4, 8), fade=0.18)
    add("behind", "b_card", card_umur(), 2.55, 4.8, slide=26)
    add("behind", "b_tag", tag("KALAU GAGAL", 52, 112), 2.7, 4.8, slide=12)
    fill = save(grow_png(444, 38, YELLOW), "b_fill1.png")
    grow("behind", "b_g1", Image.open(fill), 88, 212, 3.0, 3.0, 0.5, 444, 38, 4.8)
    grow("behind", "b_g2", Image.open(save(grow_png(120, 38, WHITE), "b_fill2.png")), 88, 326, 3.0, 3.7, 0.4, 120, 38, 4.8)
    add("behind", "b_lab", bar_label("JAUH LEBIH HURTING"), 3.55, 4.8, slide=0)
    E[-1]["x"] = "0"; E[-1]["xy"] = (88, 212)
    add("front", "b_cap", pill_caption([("umur ", WHITE), ("40", YELLOW), (" ini", WHITE)]), 2.55, 4.8, slide=14)
    # ===== C 4.8-7.2: krem, KULIAH di belakang, "19" ink =====
    add("bg", "c_bg", solid_bg(CREAM, dark=False), 4.8, 7.2, fade=0.1)
    add("behind", "c_t", giant_text("KULIAH", 330, 300, INK, 55), 4.8, 7.2, xexpr=drift(4.8, 12), fade=0.2)
    add("front", "c_lab", small_label("SEDANGKAN UMUR", 112, INK), 4.9, 7.2, slide=10)
    add("front", "c_num", big_number("19", 104, INK, 160), 5.0, 7.2, slide=34)
    for i, t in enumerate(["Masih kuliah", "Masih SMA", "Baru lulus"]):
        add("front", f"c_chip{i}", chip_white(t, 520 + i * 62), 5.3 + 0.28 * i, 7.2, slide=22)
    add("front", "c_cap", pill_caption([("yang masih ", WHITE), ("kuliah", YELLOW)]), 4.95, 7.2, slide=14)
    # ===== D 7.2-10: latar asli, DUIT di belakang, kartu TANGGUNGAN dicoret =====
    add("behind", "d_t", giant_text("DUIT", 300, 400, GOLD, 105), 7.2, dur, xexpr=drift(7.2, 10), fade=0.18)
    add("behind", "d_card", card_tanggungan(), 7.3, dur, slide=26)
    grow("behind", "d_s1", Image.new("RGBA", (112, 4), YELLOW + (255,)), 46, 242, 7.3, 8.1, 0.3, 112, 4, dur)
    grow("behind", "d_s2", Image.new("RGBA", (130, 4), YELLOW + (255,)), 46, 298, 7.3, 8.5, 0.3, 130, 4, dur)
    add("front", "d_lab", small_label("BELUM PUNYA", 112), 7.3, dur, slide=10)
    add("front", "d_cap", pill_caption([("sewa motor, ", WHITE), ("belum", YELLOW)]), 7.35, dur, slide=14)
    bar = save(bar_png(), "dbar.png"); badge = save(badge_png(), "dbadge.png")

    # ===== filter graph =====
    inputs = ["-i", base, "-i", fgrp, "-i", matte]
    f = ["[0:v]format=yuv420p[base]", "[1:v]format=rgba[pb]", "[2:v]format=gray[mm]", "[pb][mm]alphamerge[person]"]
    idx = 3; prev = "base"; cnt = [0]
    def nid(): cnt[0] += 1; return cnt[0]
    def put(e):
        nonlocal idx, prev
        inputs.extend(["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", e["png"]])
        s, en = e["s"], e["e"]
        if e["kind"] == "layer":
            fi = min(e["fade"], (en - s) / 3)
            f.append(f"[{idx}:v]format=rgba,fade=t=in:st={s}:d={fi}:alpha=1,fade=t=out:st={en - fi}:d={fi}:alpha=1[l{idx}]")
            if "xy" in e:
                f.append(f"[{prev}][l{idx}]overlay=x={e['xy'][0]}:y={e['xy'][1]}:enable='between(t,{s},{en})'[v{idx}]")
            else:
                ye = f"{e['slide']}*(1-min(max((t-{s})/0.28,0),1))" if e["slide"] else "0"
                f.append(f"[{prev}][l{idx}]overlay=x='{e['x']}':y='{ye}':enable='between(t,{s},{en})'[v{idx}]")
        else:
            f.append(f"[{idx}:v]format=rgba,scale=w='max(2,{e['wfull']}*min(max((t-{e['t0']})/{e['dt']},0),1))':h={e['h']}:eval=frame[l{idx}]")
            f.append(f"[{prev}][l{idx}]overlay=x={e['gx']}:y={e['gy']}:enable='between(t,{e['t0']},{en})'[v{idx}]")
        prev = f"v{idx}"; idx += 1
    for e in E:
        if e["grp"] == "bg": put(e)
    for e in E:
        if e["grp"] == "behind": put(e)
    f.append(f"[{prev}][person]overlay=x=0:y=0[vp]"); prev = "vp"
    for e in E:
        if e["grp"] == "front": put(e)
    inputs.extend(["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", bar])
    f.append(f"[{prev}][{idx}:v]overlay=x='-{W}+{W}*t/{dur}':y=0[vbar]"); prev = "vbar"; idx += 1
    inputs.extend(["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", badge])
    bs = dur - 2
    f.append(f"[{idx}:v]format=rgba,fade=t=in:st={bs}:d=0.25:alpha=1[bd]")
    f.append(f"[{prev}][bd]overlay=x='{W}*t/{dur}-w-4':y=16:enable='gte(t,{bs})',format=yuv420p[vout]")
    fgp = os.path.join(TMP, "graph_depth.txt"); open(fgp, "w").write(";\n".join(f))

    inputs += ["-ss", str(ss), "-t", str(dur), "-i", src]
    aidx = idx + 1
    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", src, "-vn",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("{"):]).group(0))
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + [
        "-filter_complex", open(fgp).read(), "-map", "[vout]", "-map", f"{aidx}:a:0", "-af", af,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", crf, "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), out]
    sh(cmd)
    print("Selesai:", out)


if __name__ == "__main__":
    main()
