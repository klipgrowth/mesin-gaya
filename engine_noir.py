#!/usr/bin/env python3
"""MESIN NOIR berbasis BRIEF.
Pakai: python3 engine_noir.py brief.json out.mp4 [crf] [--dur N] [--tanpa-outro] [--outro-saja] [--tanpa-musik]"""
import os, sys, json, re, subprocess, math
import numpy as np
from PIL import Image, ImageDraw
import gaya_clean as gc
import gaya_noir as gn
import engine_clean as ec
from gaya_clean import W, H, FPS, canvas, TMP
from gaya_noir import WHITE, GREY, DIM, rgba

_clip, _out = ec._clip, ec._out
CAP_R, CAP_I, LAB, TITLE = 29, 29, 28, 56   # Poppins: lihat brief ukuran_subtitle


def _back(x, s=1.7):
    x = min(max(x, 0.0), 1.0); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def render_outro(path, cfg, fps=30, terang=False):
    """Penutup 2 dtk: cincin oranye, hitung 0,0% -> 1% (pop), kolom ketik CTA + tombol, handle di pil oranye. Latar mengikuti tema; Poppins."""
    dur = cfg.get("durasi", 2.0); n = int(round(dur * fps)); cta, handle = cfg["cta"], cfg["handle"]
    ACC = (255, 122, 0)
    BG = (246, 246, 244) if terang else (10, 10, 10); INKc = (24, 24, 24) if terang else (244, 244, 242)
    MUTEc = (130, 130, 128) if terang else (150, 150, 148); CARDc = (255, 255, 255) if terang else (26, 26, 26); LINEc = (222, 222, 218) if terang else (52, 52, 52)
    sz = 30
    while gc.POP_M(sz).getlength(cta) > 410 and sz > 24: sz -= 1
    lines = [cta]
    if gc.POP_M(sz).getlength(cta) > 410:   # CTA panjang (campaign): dua baris, kolom ketik ikut tinggi
        ws_ = cta.split(); best = None
        for j in range(1, len(ws_)):
            a_, b_ = " ".join(ws_[:j]), " ".join(ws_[j:]); m_ = max(gc.POP_M(sz).getlength(a_), gc.POP_M(sz).getlength(b_))
            if best is None or m_ < best[0]: best = (m_, [a_, b_])
        lines = best[1]
        while max(gc.POP_M(sz).getlength(l_) for l_ in lines) > 410 and sz > 18: sz -= 1
    FH = 84 if len(lines) == 1 else 124
    fc = gc.POP_M(sz); fl = gc.POP_M(20); fb = gc.POP_B(36); fbig = gc.POP_B(150)
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                             "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(fps), path], stdin=subprocess.PIPE)
    T0, T1 = 0.55, 1.25
    for i in range(n):
        t = i / fps; img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([0, 0, W, 10], fill=ACC + (255,))
        for (r1, t0) in ((520, 0.0), (400, 0.12), (280, 0.24)):
            p = _out((t - t0) / 0.8)
            if p > 0: d.ellipse([360 - r1 * p, 640 - r1 * p, 360 + r1 * p, 640 + r1 * p], outline=ACC + (int(55 * (1 - p * 0.4)),), width=3)
        # hitung 0,0% -> 1%
        c = _clip((t - 0.05) / 0.6); val = c * 1.0; txt = ("1%" if c >= 1 else f"{val:.1f}%".replace(".", ","))
        pop = 1 + (0.14 * math.sin(_clip((t - 0.65) / 0.25) * math.pi) if t > 0.65 else 0)
        la = _clip((t - 0.02) / 0.2)
        big = Image.new("RGBA", (W, 240), (0, 0, 0, 0)); bd = ImageDraw.Draw(big, "RGBA")
        bd.text((W // 2, 120), txt, font=fbig, fill=ACC + (int(255 * la),), anchor="mm")
        bb = big.getbbox()
        if bb:
            big = big.crop(bb); nw, nh = int(big.width * pop), int(big.height * pop); big = big.resize((max(1, nw), max(1, nh)), Image.LANCZOS)
            img.paste(big, (int(360 - nw / 2), int(380 - nh / 2)), big)
        al = _out((t - 0.3) / 0.3); lab = "LEBIH BAIK SETIAP HARI"; x = 360 - (sum(fl.getlength(ch) for ch in lab) + 5 * (len(lab) - 1)) / 2
        for ch in lab: d.text((x, 490), ch, font=fl, fill=MUTEc + (int(255 * al),), anchor="lm"); x += fl.getlength(ch) + 5
        ee = _out((t - 0.35) / 0.3); y0 = 570 + int(26 * (1 - ee))
        d.rounded_rectangle([60, y0, 660, y0 + FH], radius=42, fill=CARDc + (int(245 * ee),), outline=LINEc + (int(255 * ee),), width=2)
        d.ellipse([84, y0 + FH // 2 - 18, 120, y0 + FH // 2 + 18], fill=ACC + (int(255 * ee),))
        tot = sum(len(l_) for l_ in lines); k = int(tot * _clip((t - T0) / (T1 - T0))); lh_ = 40
        ly0 = y0 + FH // 2 - (len(lines) - 1) * lh_ / 2; rest = k; cur = (140, ly0)
        for li, l_ in enumerate(lines):
            kk = max(0, min(len(l_), rest)); rest -= len(l_); yy = ly0 + li * lh_
            if ee > 0.5 and kk > 0: d.text((140, yy), l_[:kk], font=fc, fill=INKc + (255,), anchor="lm")
            if kk > 0 or li == 0: cur = (140 + fc.getlength(l_[:kk]) + 4, yy)
        if ee > 0.5 and (k < tot or int(t * 6) % 2 == 0):
            d.rectangle([cur[0], cur[1] - 16, cur[0] + 2, cur[1] + 16], fill=INKc + (255,))
        done = t >= T1 + 0.05; sc = 1 + (0.18 * math.sin(_clip((t - T1 - 0.05) / 0.3) * math.pi) if done else 0)
        r = 28 * sc; bx, by = 618, y0 + FH // 2
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=((ACC if done else LINEc) + (int(255 * ee),)))
        ac = (255, 255, 255) if done else MUTEc
        d.line([(bx - 9, by), (bx + 9, by)], fill=ac + (255,), width=3); d.line([(bx + 2, by - 8), (bx + 10, by), (bx + 2, by + 8)], fill=ac + (255,), width=3, joint="curve")
        h = _back((t - 1.2) / 0.35)
        if t >= 1.2:
            tw = fb.getlength(handle); pw, ph = tw + 70, 68; s_ = max(0.01, h)
            pill = Image.new("RGBA", (int(pw) + 4, ph + 4), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill, "RGBA")
            pd.rounded_rectangle([2, 2, 2 + pw, 2 + ph], radius=34, fill=ACC + (255,)); pd.text((2 + pw / 2, 2 + ph / 2 + 1), handle, font=fb, fill=(255, 255, 255, 255), anchor="mm")
            pill = pill.resize((max(1, int(pill.width * s_)), max(1, int(pill.height * s_))), Image.LANCZOS)
            img.paste(pill, (int(360 - pill.width / 2), int(790 - pill.height / 2)), pill)
        proc.stdin.write(img.tobytes())
    proc.stdin.close(); proc.wait()


def _is_terang(brief):
    """tema: "terang" | "gelap" | "auto" (default auto: ukur kecerahan rata-rata klip sumber)"""
    tm = brief.get("tema", "auto")
    if tm != "auto": return tm == "terang"
    k = brief["klip"]; ss = k.get("mulai", 0)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", k["src"], "-t", "6", "-vf", "fps=2,scale=64:36,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return bool(r) and sum(r) / len(r) > 110


def _outro_terang(brief):
    """penutup.tema "terang"/"gelap" menimpa tema klip (mis. klip terang, penutup hitam)."""
    tm = (brief.get("penutup") or {}).get("tema")
    return (tm == "terang") if tm in ("terang", "gelap") else _is_terang(brief)


def draw_judul(img, u, judul, terang, rem=9.0):
    """Kartu judul bergerak: cincin oranye mengembang, kata muncul bergantian (pop), kata aksen oranye, garis sapuan."""
    ACC = (255, 122, 0); BG = (246, 246, 244) if terang else (10, 10, 10); INKc = (24, 24, 24) if terang else (244, 244, 242)
    u0 = u; u = u * float(judul.get("laju", 1.0)) + float(judul.get("awal", 0.0))   # animasi sudah berjalan sejak bingkai pertama (kartu tidak kosong di detik 0)
    drift = int(10 * _clip(u0 / float(judul.get("e", 2.0))))   # gerak naik pelan sampai kartu selesai, supaya tidak terasa diam
    card = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(card, "RGBA")
    for k, (cx_, cy_, r1, t0) in enumerate(((360, 640, 520, 0.0), (360, 640, 400, 0.15), (360, 640, 280, 0.3))):
        p = _out((u - t0) / 0.9)
        p = p + 0.012 * math.sin(u0 * 3.0 + k) if p >= 0.999 else p   # cincin bernapas
        if p > 0: d.ellipse([cx_ - r1 * p, cy_ - r1 * p, cx_ + r1 * p, cy_ + r1 * p], outline=ACC + (int(55 * (1 - p * 0.4)),), width=3)
    f = gc.POP_B(58); fl = gc.POP_M(20); aksen = [x.lower() for x in judul.get("aksen", [])]
    la = _out(u / 0.3); lab = "1% LEBIH BAIK SETIAP HARI"; x = 70
    ly = 590 - (len(judul["teks"]) - 1) * 40 - 52   # label tepat di atas baris pertama (2 baris: y 498)
    d.rectangle([70, ly - 28, 70 + 46 * _out(u / 0.4), ly - 24], fill=ACC + (255,))
    for c in lab: d.text((x, ly), c, font=fl, fill=ACC + (int(255 * la),), anchor="lm"); x += fl.getlength(c) + 3
    y = 590 - (len(judul["teks"]) - 1) * 40; wi = 0; last_w = 0
    for ln in judul["teks"]:
        ws = ln.split(); sp = f.getlength(" "); x = 70
        for w in ws:
            p = _back((u - 0.15 - wi * 0.11) / 0.35); al = _clip((u - 0.15 - wi * 0.11) / 0.18)
            if al > 0:
                col = ACC if re.sub(r"[.,!?]", "", w.lower()) in aksen else INKc
                d.text((x, y + 36 * (1 - p)), w, font=f, fill=col + (int(255 * al),), anchor="lm")
            x += f.getlength(w) + sp; wi += 1
        last_w = x - sp - 70; y += 84
    p = _out((u - 0.15 - wi * 0.11 - 0.1) / 0.45)
    if p > 0: d.rounded_rectangle([70, y - 36, 70 + last_w * p, y - 28], radius=4, fill=ACC + (255,))
    img.paste(card.convert("RGBA"), (0, 0))


def headline_geom(hl):
    """Ukuran headline: lebar 640 (x 40..680), sudut membulat; bawah di y_bawah (default 1024 = batas area aman bawah)."""
    fs = int(hl.get("ukuran", 40)); f = gc.POP_B(fs); lh = int(fs * 1.2); n = len(hl["teks"])
    th = 30 if hl.get("tag") else 0
    pa = int(hl.get("pad_atas", 24)); bh = pa + n * lh + (8 + th if th else 4) + 14
    if hl.get("mentok"):   # pita penuh mentok bawah layar; bagian atas diberi gradasi (lihat draw_headline)
        bh += int(hl.get("pad_bawah", 40)); return f, fs, lh, th, 0, H - bh, W, H
    y1 = int(hl.get("y_bawah", 1024)); y0 = y1 - bh
    return f, fs, lh, th, 40, y0, 680, y1


def draw_headline(img, u, hl, terang):
    """Headline campaign: persegi bersudut bulat di bawah, teks kapital Poppins Bold, aksen oranye, tag "- NAMA -" oranye di bawah tengah.
    hl = {s, e, teks[], aksen[], tag, ukuran, y_bawah}. Muncul cepat (fade + geser naik)."""
    ACC = (255, 122, 0); BG = (246, 246, 244) if terang else (10, 10, 10); INKc = (24, 24, 24) if terang else (244, 244, 242)
    if hl.get("warna") == "hitam": BG, INKc = (0, 0, 0), (255, 255, 255)   # pita hitam, teks putih + aksen oranye
    elif hl.get("warna") == "putih": BG, INKc = (246, 246, 244), (24, 24, 24)
    f, fs, lh, th, x0, y0, x1, y1 = headline_geom(hl); aksen = [x.lower() for x in hl.get("aksen", [])]
    dur = hl["e"] - hl["s"]; a_in = _out(u / 0.18); a_out = 1 - _clip((u - (dur - 0.2)) / 0.2); a = a_in * a_out
    dy = int(16 * (1 - a_in)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    if hl.get("mentok"):
        G = int(hl.get("gradasi", 180)); dy = 0
        op = float(hl.get("opasitas", 1.0))   # 1.0 = putih penuh, video tidak tembus di bawah
        d.rectangle([x0, y0, x1, y1], fill=BG + (int(255 * op * a),))
        for r in range(G):
            v = (r + 1) / G; v = v * v * v * (v * (6 * v - 15) + 10)   # smootherstep: ujung atas sangat landai, menyatu dengan video
            d.line([(0, y0 - G + r), (W, y0 - G + r)], fill=BG + (int(255 * op * a * v),))
    else:
        d.rounded_rectangle([x0, y0 + dy, x1, y1 + dy], radius=int(hl.get("radius", 16)), fill=BG + (int(242 * a),))
    y = y0 + dy + int(hl.get("pad_atas", 24)) + fs // 2; wi = 0; sp = f.getlength(" ")
    for ln in hl["teks"]:
        x = 360 - f.getlength(ln) / 2
        for w in ln.split():
            al = _clip((u - 0.05 - wi * 0.03) / 0.15) * a_out
            if al > 0:
                col = ACC if re.sub(r"[.,!?]", "", w.lower()) in aksen else INKc
                d.text((x, y), w, font=f, fill=col + (int(255 * al),), anchor="lm")
            x += f.getlength(w) + sp; wi += 1
        y += lh
    tag = hl.get("tag")
    if tag:
        ft = gc.POP_B(22); txt = "- " + tag.upper() + " -"; tw = sum(ft.getlength(c) for c in txt) + 3 * (len(txt) - 1)
        at = _clip((u - 0.2) / 0.2) * a_out; x = 360 - tw / 2; ty = y1 + dy - 14 - th / 2 - (int(hl.get("pad_bawah", 40)) if hl.get("mentok") else 0)
        for c in txt: d.text((x, ty), c, font=ft, fill=ACC + (int(255 * at),), anchor="lm"); x += ft.getlength(c) + 3
    img.alpha_composite(lay)


def make_groups(words, kw, maxw_words, proper, maxpx=600):
    kwl = [k.lower() for k in kw]; groups, cur = [], []
    def width(ws): return gn.measure([(ec.disp(x["word"], proper), re.sub(r"[.,;:!?]+$", "", x["word"]).lower() in kwl) for x in ws], CAP_R, CAP_I)
    for i, w in enumerate(words):
        if cur and width(cur + [w]) > maxpx: groups.append(cur); cur = []
        cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None; tk = w["word"]
        if (len(cur) >= maxw_words or tk[-1] in ".?!" or (tk[-1] in ",;:" and len(cur) >= 3) or (nxt and nxt["start"] - w["end"] > 0.35) or nxt is None):
            groups.append(cur); cur = []
    return groups, kwl


def draw_tangga(d, spec, t, y_ground, ls=3, fg=WHITE, sub=GREY, dim=DIM):
    steps = spec["langkah"]; n = len(steps); x0, x1 = 80, 640; sw = (x1 - x0) / n; dy = 22
    ys = [y_ground - i * dy for i in range(n)]
    for i, s in enumerate(steps):
        a = _out((t - spec["s"] - s.get("t", 0.0)) / 0.35)
        if a <= 0: continue
        xa = x0 + i * sw; xb = xa + sw * _out((t - spec["s"] - s.get("t", 0.0)) / 0.3); y = ys[i]
        d.line([(xa, y), (xb, y)], fill=rgba(fg, a), width=ls)
        if i > 0: d.line([(xa, ys[i - 1]), (xa, y)], fill=rgba(fg, a), width=2)
        d.text(((xa + xa + sw) / 2, y - 20 + int(8 * (1 - a))), s["label"], font=gn.SI(22, 600), fill=rgba(fg, a), anchor="mm")
        if s.get("sub"): d.text(((xa + xa + sw) / 2, y + 24), s["sub"], font=gn.SI(19), fill=rgba(sub, a * 0.9), anchor="mm")
    if n and t >= spec["s"]:
        a0 = _out((t - spec["s"]) / 0.3)
        d.line([(x0, ys[0]), (x0, ys[0] + 14)], fill=rgba(dim, a0), width=2)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    brief = json.load(open(args[0], encoding="utf-8")); out = args[1]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    crf = args[2] if len(args) > 2 else "23"
    full = brief["klip"]["durasi"]; dur = full
    if "--dur" in sys.argv: dur = min(full, float(sys.argv[sys.argv.index("--dur") + 1]))
    src, ss, gx = brief["klip"]["src"], brief["klip"]["mulai"], brief["klip"]["geser_x"]
    penutup = None if "--tanpa-outro" in sys.argv else brief.get("penutup")
    P = float((brief.get("judul") or {}).get("pra", 0.0))   # jeda awal: kartu judul tampil dulu, klip ditahan di bingkai pertama
    if "--outro-saja" in sys.argv:
        render_outro(out, brief["penutup"], terang=_outro_terang(brief)); print("Selesai (penutup saja):", out); return
    final_out = out
    if penutup: out = os.path.join(TMP, "main_n.mp4")

    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(full), "-i", src, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    allw = ec.load_words(brief["kata_json"], brief["proper"])
    words = ec.snap_starts([dict(w, start=w["start"] - ss, end=w["end"] - ss) for w in allw if w["start"] >= ss - 0.05 and w["start"] < ss + full], audio)
    gn.CAPW = int(brief.get("tebal", 500)); gn.CAPFACE = (gc.POP_B if brief.get("font_subtitle") == "poppins" else None)
    groups, kwl = make_groups(words, brief["kata_kunci"], brief["maks_kata_caption"], brief["proper"])
    gdata = []
    for gi, g in enumerate(groups):
        s = g[0]["start"]; nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else dur
        e = min(g[-1]["end"] + 0.35, nxt - 0.02) if nxt - g[-1]["end"] > 0.02 else g[-1]["end"]
        e = max(e, s + 0.3)
        toks = [(ec.disp(w["word"], brief["proper"]) + ("?" if w["word"].endswith("?") else ""), re.sub(r"[.,;:!?]+$", "", w["word"]).lower() in kwl) for w in g]
        gdata.append(dict(s=s, e=e, toks=toks, starts=[w["start"] for w in g]))

    judul = brief.get("judul"); bab = brief.get("bab", []); split = brief.get("split", []); tangga = brief.get("tangga", []); istilah = brief.get("istilah", [])
    cx = int(round(gx * 1280 - 405 / 2)); cx = max(0, min(1280 - 405, cx))
    SW = int(brief["klip"].get("lebar_split", 648)); SH = int(round(SW / 0.9))
    cx2 = int(round(brief["klip"].get("geser_x_split", gx) * 1280 - SW / 2)); cx2 = max(0, min(1280 - SW, cx2))
    kf = brief["klip"].get("geser_x_kf")   # [[detik_klip, geser_x], ...]: posisi wajah berganti saat kamera pindah ke pembicara lain
    if kf:
        kf = sorted(kf); cxs = [max(0, min(1280 - 405, int(round(x * 1280 - 405 / 2)))) for _, x in kf]
        CXE = str(cxs[-1])
        halus = bool(brief["klip"].get("geser_x_halus"))   # true: pindah posisi mulus (interpolasi linear) antar titik, bukan loncat
        for i in range(len(kf) - 2, -1, -1):
            T0, T1 = round(kf[i][0] + P, 3), round(kf[i + 1][0] + P, 3)
            seg = f"({cxs[i]}+({cxs[i + 1] - cxs[i]})*(t-{T0})/{max(T1 - T0, 0.001)})" if halus else str(cxs[i])
            CXE = f"if(lt(t,{T1}),{seg},{CXE})"
    else: CXE = str(cx)
    wide = brief.get("lebar", [])   # [{s,e,x,w}]: shot lebar sumber (dua pembicara sekaligus) ditampilkan melebar di atas, dasar putih/hitam
    for wd in wide:
        wd["W"] = int(wd.get("w", 930)); wd["X"] = max(0, min(1280 - wd["W"], int(wd.get("x", 200)))); wd["H"] = int(round(720 * W / wd["W"] / 2)) * 2; wd["Y"] = int(wd.get("y", 260))
        if wd.get("mode") == "bagi":   # dua panel atas-bawah, satu pembicara per panel (a = pusat panel atas, b = pusat panel bawah, piksel sumber 1280x720)
            wd["PW"] = int(wd.get("pw", 576)); wd["PH"] = int(round(wd["PW"] * 800 / 720))
            for k_ in ("a", "b"):
                cxp, cyp = wd[k_]; wd[k_ + "x"] = max(0, min(1280 - wd["PW"], int(cxp - wd["PW"] / 2))); wd[k_ + "y"] = max(0, min(720 - wd["PH"], int(cyp - wd["PH"] / 2)))
    wide_en = "+".join(f"between(t,{x['s'] + P},{x['e'] + P})" for x in wide) or "0"
    TZ = f"((on/30)-{P})"; terms = []; yterms = []
    for zz in brief.get("zoom", []):   # [mulai, akhir, persen] (punch-in halus) atau [mulai, akhir, persen, bias_y, 1] (potong keras per shot; bias_y 0 atas..1 bawah)
        zs, ze, pz = zz[:3]
        if len(zz) >= 5 and zz[4]:
            w_ = f"between({TZ},{zs},{ze - 0.001})"; terms.append(f"{pz - 1}*{w_}")
            if len(zz) >= 4: yterms.append(f"{zz[3] - 0.3}*{w_}")
        else: terms.append(f"{pz - 1}*(min(max(({TZ}-{zs})/0.4,0),1)-min(max(({TZ}-{ze - 0.2})/0.2,0),1))")
    z = "1.0" + ("+" + "+".join(terms) if terms else "")
    ybias = "0.3" + ("+" + "+".join(yterms) if yterms else "")
    terang = _is_terang(brief); gn.CAPW = int(brief.get("tebal", 500)); gn.CAPFACE = (gc.POP_B if brief.get("font_subtitle") == "poppins" else None)
    grade = brief.get("gradasi", "eq=saturation=1.0" if terang else "eq=contrast=1.08:saturation=0.55:brightness=-0.16,curves=all='0/0 0.35/0.12 0.7/0.36 1/0.66',vignette=angle=PI/4.5")
    INK = (24, 24, 24); GREY_L = (120, 120, 118)
    ACC_KW = tuple(brief.get("warna_kunci", (255, 226, 40))); ACC_KW_S = (232, 100, 0); ACC = (255, 122, 0) if terang else (255, 160, 20)
    LABY, BARY = (120, 150) if terang else (gn.LAB_Y, gn.BAR_Y)
    enable = "+".join(f"between(t,{x['s'] + P},{x['e'] + P})" for x in split) or "0"
    bagi_l = [x for x in wide if x.get("mode") == "bagi"]
    nvc = len(bagi_l) if bagi_l else (1 if wide else 0)
    nsplit = 2 + nvc; vc_ = "".join(f"[vc{i}]" for i in range(nvc))
    head = (f"[0:v]tpad=start_duration={P}:start_mode=clone,split={nsplit}[va][vb]{vc_};" if P > 0 else f"[0:v]split={nsplit}[va][vb]{vc_};")
    pieces = [head,
              f"[va]crop=405:720:x='{CXE}':y=0,scale=1440:2560:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*({ybias})':d=1:s={W}x{H}:fps={FPS},{grade},format=yuv420p[face];",
              f"[vb]crop={SW}:{SH}:{cx2}:0,scale={W}:{gn.SPLIT_H}:flags=lanczos,{grade},pad={W}:{H}:0:0:black,fps={FPS},format=yuv420p[spl];",
              f"[face][spl]overlay=0:0:enable='{enable}'[base0];"]
    if bagi_l:
        prev = "base0"
        for i_, w0 in enumerate(bagi_l):
            en_ = f"between(t,{w0['s'] + P},{w0['e'] + P})"; nxt = "base" if i_ == len(bagi_l) - 1 else f"bb{i_}"
            pieces += [f"[vc{i_}]split=2[vp{i_}][vq{i_}];[vp{i_}]crop={w0['PW']}:{w0['PH']}:{w0['ax']}:{w0['ay']},scale={W}:800:flags=lanczos,{grade},pad={W}:{H}:0:0:{'white' if terang else 'black'}[tp{i_}];",
                       f"[vq{i_}]crop={w0['PW']}:{w0['PH']}:{w0['bx']}:{w0['by']},scale={W}:800:flags=lanczos,{grade},format=yuva420p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*pow(clip(Y/320,0,1),2)*(3-2*clip(Y/320,0,1))'[bt{i_}];",
                       f"[tp{i_}][bt{i_}]overlay=0:480:format=auto,fps={FPS},format=yuv420p[wid{i_}];",
                       f"[{prev}][wid{i_}]overlay=0:0:enable='{en_}'[{nxt}];"]
            prev = nxt
    elif wide:
        w0 = wide[0]
        pieces += [f"[vc0]crop={w0['W']}:720:{w0['X']}:0,scale={W}:{w0['H']}:flags=lanczos,{grade},pad={W}:{H}:0:{w0['Y']}:color={'white' if terang else 'black'},fps={FPS},format=yuv420p[wid];",
                   f"[base0][wid]overlay=0:0:enable='{wide_en}'[base];"]
    else: pieces.append("[base0]null[base];")
    pieces.append("[base][1:v]overlay=0:0:format=auto,format=yuv420p[vout]")
    fg = "".join(pieces)
    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", src, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("{"):]).group(0))
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", src,
                             "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-filter_complex", fg, "-map", "[vout]", "-map", "0:a:0", "-af", af + (f",adelay={int(P * 1000)}:all=1,aresample=async=1:first_pts=0" if P > 0 else ""),
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", ("16" if penutup else crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
                             "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur + P), out], stdin=subprocess.PIPE)
    shade_face = None if terang else gn.vgrad(640, 1180, 0.0, 0.62)
    shade_split = gn.vgrad(470, 780, 0.0, 1.0, (255, 255, 255) if terang else (0, 0, 0))
    if wide:
        wc = (255, 255, 255) if terang else (0, 0, 0); y_ = wide[0]["Y"]; h_ = wide[0]["H"]
        shade_wide = gn.vgrad(y_ + h_ - 190, y_ + h_ + 6, 0.0, 1.0, wc); shade_wide.alpha_composite(gn.vgrad(y_ - 2, y_ + 120, 1.0, 0.0, wc))
    else: shade_wide = None
    n = int(round((dur + P) * FPS))
    for fi in range(n):
        t_real = fi / FPS; t = t_real - P; img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        in_wide = any(x["s"] <= t < x["e"] for x in wide); in_bagi = any(x["s"] <= t < x["e"] and x.get("mode") == "bagi" for x in wide); in_split = any(x["s"] <= t < x["e"] for x in split) or (in_wide and not in_bagi)
        sh = (shade_wide if in_wide else shade_split) if in_split else shade_face
        if sh is not None: img.alpha_composite(sh)
        for hl in brief.get("headline", []):   # headline di bawah subtitle dan label
            if hl["s"] <= t < hl["e"]: draw_headline(img, t - hl["s"], hl, terang)
        d = ImageDraw.Draw(img, "RGBA")
        cap_y = 640 if in_bagi else (gn.SPLIT_CAP_Y if in_split else gn.CAP_Y)   # mode bagi: subtitle tepat di batas dua panel
        for hl in brief.get("headline", []):
            if hl["s"] <= t < hl["e"]: cap_y = min(cap_y, headline_geom(hl)[5] - (int(hl.get("jarak_sub", 55)) if hl.get("mentok") else 62))
        per_kata = brief.get("kata_mode", "baris") == "per-kata"
        for g in gdata:
            if g["s"] - 0.04 <= t < g["e"]:
                if per_kata:
                    st = g["starts"]; i = max([k for k in range(len(st)) if st[k] - 0.02 <= t] or [0])
                    word, kw_ = g["toks"][i]; age = t - st[i]
                    if brief.get("kapital"): word = word.upper()
                    sc = 0.55 + 0.45 * _out(age / 0.1) + (0.12 * math.sin(min(age / 0.2, 1.0) * math.pi))
                    dark = terang and (in_split or in_bagi)
                    col = (ACC_KW_S if dark else ACC_KW) if kw_ else (INK if dark else WHITE)
                    size = int(brief.get("ukuran_kata", 58)); f = gn.CAPFACE(size) if gn.CAPFACE else gn.SR(size, gn.CAPW)
                    while f.getlength(word) > int(brief.get("lebar_kata", 560)) and size > 30:   # kata panjang: kecilkan agar tidak terpotong tepi layar
                        size -= 2; f = gn.CAPFACE(size) if gn.CAPFACE else gn.SR(size, gn.CAPW)
                    lay = Image.new("RGBA", (W, 160), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay, "RGBA")
                    if dark: ld.text((W // 2, 80), word, font=f, fill=col + (255,), anchor="mm")
                    elif brief.get("kontur", True): ld.text((W // 2, 80), word, font=f, fill=col + (255,), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, 240))
                    else:   # tanpa kontur: bayangan lembut saja
                        from PIL import ImageFilter
                        shl = Image.new("RGBA", (W, 160), (0, 0, 0, 0)); ImageDraw.Draw(shl).text((W // 2, 83), word, font=f, fill=(0, 0, 0, 255), anchor="mm")
                        shl = shl.filter(ImageFilter.GaussianBlur(6)); shl.putalpha(shl.getchannel("A").point(lambda v: min(255, int(v * 1.6))))
                        shl.alpha_composite(lay); lay = shl; ld = ImageDraw.Draw(lay, "RGBA")
                        ld.text((W // 2, 80), word, font=f, fill=col + (255,), anchor="mm")
                    bb = lay.getbbox()
                    if bb:
                        lay = lay.crop(bb); nw, nh = max(1, int(lay.width * sc)), max(1, int(lay.height * sc))
                        lay = lay.resize((nw, nh), Image.LANCZOS)
                        img.alpha_composite(lay, (int(360 - nw / 2), int(cap_y - nh / 2)))
                    break
                if brief.get("kata_mode") == "mesin-ketik":
                    from PIL import ImageFilter
                    dark = terang and (in_split or in_bagi); st = g["starts"]; toks = g["toks"]
                    fnt = gn.CAPFACE(CAP_R) if gn.CAPFACE else gn.SR(CAP_R, gn.CAPW)
                    sp = fnt.getlength(" "); total = sum(fnt.getlength(w) for w, _ in toks) + sp * (len(toks) - 1)
                    x = 360 - total / 2; lay = Image.new("RGBA", (W, 120), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay, "RGBA"); sh = Image.new("RGBA", (W, 120), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh, "RGBA")
                    for i, (w, kw_) in enumerate(toks):
                        dur_i = min(0.24, (st[i + 1] - st[i]) * 0.85) if i + 1 < len(st) else 0.24
                        n = int(len(w) * min(1.0, max(0.0, (t - st[i]) / max(dur_i, 0.05))) + 0.0001)
                        if t >= st[i] and n == 0: n = 1
                        col = (ACC if kw_ else (INK if dark else WHITE)) + (255,)
                        if n > 0:
                            ld.text((x, 60), w[:n], font=fnt, fill=col, anchor="lm")
                            if not dark: sd.text((x, 62), w[:n], font=fnt, fill=(0, 0, 0, 255), anchor="lm")
                        x += fnt.getlength(w) + sp
                    if not dark:
                        sh = sh.filter(ImageFilter.GaussianBlur(5)); a_ = sh.getchannel("A").point(lambda v: min(255, int(v * 2.2))); sh.putalpha(a_)
                        img.alpha_composite(sh, (0, int(cap_y - 60)))
                    img.alpha_composite(lay, (0, int(cap_y - 60)))
                    break
                a = _out((t - g["s"] + 0.04) / 0.14)
                dark = terang and (in_split or in_bagi); c_on, c_off = (INK, GREY_L) if dark else (WHITE, GREY if not terang else (205, 205, 203))
                gn.draw_words(d, 360, cap_y + int(6 * (1 - a)), g["toks"], CAP_R, CAP_I,
                              lambda i, g=g, a=a: rgba((ACC if (gn.CAPFACE and g["toks"][i][1]) else c_on) if t >= g["starts"][i] - 0.02 else (ACC if (gn.CAPFACE and g["toks"][i][1]) else c_off), a * (1.0 if t >= g["starts"][i] - 0.02 else (0.62 if not terang or dark else 1.0))),
                              sombra=terang and not dark)
                break
        if not in_split:
            for b in bab:
                if b["s"] <= t < b["e"]:
                    a = _out((t - b["s"]) / 0.3) * (1 - _clip((t - (b["e"] - 0.2)) / 0.2)); k = b["total"]; segw, gap = 104, 10
                    x0 = 360 - (k * segw + (k - 1) * gap) / 2
                    if brief.get("bab_gaya") in ("pil", "pil-putih"):   # label campaign: pil oranye bersudut bulat, teks on-accent, tanpa garis progres
                        fl_ = gn.SI(LAB - 2, 600); tw_ = fl_.getlength(b["label"]); yy = LABY + 8 + int(8 * (1 - a))
                        d.rounded_rectangle([360 - tw_ / 2 - 20, yy - 24, 360 + tw_ / 2 + 20, yy + 24], radius=24, fill=rgba((255, 255, 255) if brief["bab_gaya"] == "pil-putih" else ACC, a))
                        d.text((360, yy), b["label"], font=fl_, fill=rgba(ACC if brief["bab_gaya"] == "pil-putih" else (24, 24, 24), a), anchor="mm"); continue
                    gn.sh_text(d, (360, LABY + int(8 * (1 - a))), b["label"], gn.SI(LAB, 600), rgba(ACC, a), "mm", False)
                    for i in range(k):
                        xa = x0 + i * (segw + gap)
                        if i < b["aktif"]:
                            f = 1.0 if i < b["aktif"] - 1 else _out((t - b["s"]) / 0.4)
                            d.line([(xa, BARY), (xa + segw * f, BARY)], fill=rgba(ACC, a), width=4)
                        else: d.line([(xa, BARY), (xa + segw, BARY)], fill=rgba((170, 170, 168) if terang else DIM, a * (0.8 if terang else 1)), width=2)
            for it in istilah:
                if it["s"] <= t < it["e"]:
                    a = _out((t - it["s"]) / 0.3) * (1 - _clip((t - (it["e"] - 0.2)) / 0.2)); y = LABY
                    coret = it.get("coret_t") is not None and t >= it["coret_t"]
                    d.text((360, y), it["teks"], font=gn.SI(LAB, 600), fill=rgba(GREY if coret else WHITE, a * (0.6 if coret else 1)), anchor="mm")
                    if coret:
                        w = gn.SI(LAB, 600).getlength(it["teks"]) * _out((t - it["coret_t"]) / 0.25); d.line([(360 - w / 2, y), (360 + w / 2, y)], fill=rgba(WHITE, a), width=2)
                    if it.get("gloss"): d.text((360, y + 34), it["gloss"], font=gn.SI(20), fill=rgba(GREY, a), anchor="mm")
        else:
            for tg in tangga:
                if tg["s"] <= t < tg["e"]: draw_tangga(d, dict(tg), t, 740, 3, *((INK, GREY_L, (150, 150, 150)) if terang else (WHITE, GREY, DIM)))
        if judul and judul["s"] <= t_real < judul["e"]:
            draw_judul(img, t_real - judul["s"], judul, terang)
        proc.stdin.write(img.tobytes())
    proc.stdin.close(); proc.wait()
    if proc.returncode: raise SystemExit("ffmpeg gagal")
    for g in groups:
        if g[0]["start"] < dur: print(f"  {g[0]['start']:5.2f}-{g[-1]['end']:5.2f}  " + " ".join(ec.disp(w['word'], brief['proper']) for w in g))
    if penutup:
        op = os.path.join(TMP, "outro_n.mp4"); render_outro(op, penutup, terang=_outro_terang(brief))
        ec.gabung_outro(out, op, dur + P, penutup.get("durasi", 2.0), final_out, crf); out = final_out
    if brief.get("musik") and "--tanpa-musik" not in sys.argv:
        import musik; musik.terapkan(out, brief["musik"], brief.get("musik_mulai", 0.0)); print("Musik + ducking dipasang:", brief["musik"])
    print("Selesai:", out)


if __name__ == "__main__":
    main()
