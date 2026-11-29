#!/usr/bin/env python3
"""MESIN CLEAN berbasis BRIEF (brand kit v1.2). Caption tersinkron kata, elemen dari brief JSON.
Pakai: python3 engine_clean.py brief.json out.mp4 [crf] [--dur DETIK]
"""
import os, sys, json, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import gaya_clean as gc
from gaya_clean import (W, H, FPS, ACCENT, ACCENT_LIGHT, BLUE_CARD, WHITE, INK, POP_B, POP_M, SERIF,
                        canvas, text_w, draw_text, with_shadow, save, TMP)


import icons_clean as ic


# ---------------- kata dan caption ----------------
def load_words(path, proper):
    raw = json.load(open(path, encoding="utf-8"))
    merged = []
    for w in raw:
        t = w["word"].strip()
        if t.startswith("-") and merged:                    # "quote" + "-unquote" -> "quote-unquote"
            merged[-1]["word"] += t; merged[-1]["end"] = w["end"]
        else:
            merged.append(dict(w, word=t))
    return merged


def snap_starts(words, audio, sr=16000):
    """Whisper kadang memajukan awal kata setelah jeda. Majukan ke frame pertama yang bersuara."""
    win = int(0.02 * sr); n = len(audio) // win
    rms = np.array([np.sqrt((audio[i * win:(i + 1) * win] ** 2).mean()) for i in range(n)])
    thr = max(rms.max() * 0.04, 0.004)
    out = []
    for w in words:
        s, e = w["start"], w["end"]
        i0, i1 = int(s / 0.02), int(e / 0.02)
        seg = rms[i0:i1] > thr
        if len(seg) and not seg[:7].any() and seg.any():     # 0,14 dtk pertama hening -> geser awal
            s = (i0 + int(np.argmax(seg))) * 0.02
        out.append(dict(w, start=min(s, e - 0.08)))
    return out


def disp(word, proper):
    t = re.sub(r"[.,;:!?]+$", "", word)
    for p in proper:
        if t.lower() == p.lower(): return p
    return t.lower()


def line_width(ws, kwl, proper, size=34):
    """lebar baris 1 (kata kunci serif tidak dihitung karena tampil di baris 2)"""
    txt = [disp(w["word"], proper) + ("?" if w["word"].endswith("?") else "") for w in ws]
    if re.sub(r"[.,;:!?]+$", "", ws[-1]["word"]).lower() in kwl: txt = txt[:-1]
    return POP_B(size).getlength(" ".join(txt))


def make_groups(words, kw, maxw, proper, max_px=500):
    kwl = [k.lower() for k in kw]
    groups, cur = [], []
    for i, w in enumerate(words):
        if cur and line_width(cur + [w], kwl, proper) > max_px:   # jaga caption di dalam area aman
            groups.append(cur); cur = []
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        t = w["word"]
        stop = (len(cur) >= maxw or t[-1] in ".?!" or (t[-1] in ",;:" and len(cur) >= 2)
                or (nxt and nxt["start"] - w["end"] > 0.35) or nxt is None
                or re.sub(r"[.,;:!?]+$", "", t).lower() in kwl)
        if stop:
            groups.append(cur); cur = []
    return groups


def fit_serif(txt, size, maxw=560):
    while SERIF(size).getlength(txt) > maxw and size > 40: size -= 4
    return size


def caption_layers(groups, kw, proper, cards, dur):
    kwl = [k.lower() for k in kw]
    layers = []
    for gi, g in enumerate(groups):
        s = g[0]["start"]
        nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else dur
        e = min(max(g[-1]["end"] + 0.12, s + 0.4), nxt - 0.02 if nxt - 0.02 > s + 0.25 else s + 0.25, g[-1]["end"] + 0.5)
        e = max(e, s + 0.25)
        if s >= dur: continue
        last = re.sub(r"[.,;:!?]+$", "", g[-1]["word"]).lower()
        is_key = last in kwl
        words_txt = [disp(w["word"], proper) + ("?" if w["word"].endswith("?") else "") for w in g]
        for (cs, ce) in cards:                                 # kartu menutup layar penuh: jangan ada caption di bawahnya
            if s < ce and e > cs:
                if s >= cs - 0.05: e = s
                else: e = min(e, cs)
        if e - s < 0.15: continue
        line1 = " ".join(words_txt[:-1]) if is_key else " ".join(words_txt)
        if line1:
            L = canvas(); d = ImageDraw.Draw(L)
            draw_text(d, 360, 852, line1, POP_B(34), WHITE)
            layers.append(dict(name=f"cap{gi}", img=with_shadow(L), s=s, e=e, slide=12, fade=0.1))
        if is_key:
            key_start = max(g[-1]["start"], s); key_start = min(key_start, e - 0.2)
            sz = fit_serif(words_txt[-1], 74)
            L = canvas(); d = ImageDraw.Draw(L)
            draw_text(d, 360, 895 if line1 else 860, words_txt[-1], SERIF(sz), ACCENT_LIGHT)
            layers.append(dict(name=f"ser{gi}", img=with_shadow(L, blur=8, alpha=0.5), s=key_start, e=e, slide=18, fade=0.12))
    return layers


# ---------------- elemen brief ----------------
def make_card(el):
    base = Image.new("RGBA", (W, H), BLUE_CARD + (255,))
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([-80, 280, W + 80, 1100], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    base = Image.composite(Image.new("RGBA", (W, H), (110, 140, 255, 255)), base, glow)
    d = ImageDraw.Draw(base)
    draw_text(d, 70, 150, "1% LEBIH BAIK", POP_M(17), WHITE, spacing=4, anchor_x="l")
    draw_text(d, 600, 150, el["label"], POP_M(17), WHITE, spacing=4, anchor_x="r")
    gc.paste_icon(base, ic.ALL[el.get('ikon', 'reply')](100, (150, 170, 255)), 360, 470)
    draw_text(d, 360, 560, el["kecil"], POP_M(32), WHITE)
    return base


def card_word(el):
    sz = fit_serif(el["serif"], 150, 600)
    L = canvas(); d = ImageDraw.Draw(L)
    draw_text(d, 360, 600 + (150 - sz) * 0.35, el["serif"], SERIF(sz), WHITE)
    return L


def card_pill(txt, tone, cy):
    L = canvas(); d = ImageDraw.Draw(L)
    f = POP_B(26); tw = f.getlength(txt); w = tw + 60; h = 58; x0 = 360 - w / 2
    dark = tone == "gelap"
    d.rounded_rectangle([x0, cy - h / 2, x0 + w, cy + h / 2], radius=10, fill=(13, 24, 90) if dark else WHITE)
    d.text((x0 + 30, cy - 17), txt, font=f, fill=WHITE if dark else INK)
    return with_shadow(L, blur=10, alpha=0.25)


def icon_layer(name, cy=790):
    L = canvas(); gc.paste_icon(L, ic.ALL[name](110, ACCENT), 360, cy)
    return with_shadow(L, blur=8, alpha=0.45)



# ---------------- PENUTUP 2 detik beranimasi (MG) ----------------
import math
def _clip(x): return max(0.0, min(1.0, x))
def _out(x): return 1 - (1 - _clip(x)) ** 3
def _back(x):
    x = _clip(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def _blit(img, layer, alpha=1.0, dy=0):
    if alpha <= 0: return
    if alpha < 1:
        layer = layer.copy(); layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
    img.alpha_composite(layer, (0, int(dy)))


def _text_layer(txt, cy, font, color=WHITE, cx=360):
    L = canvas(); d = ImageDraw.Draw(L); d.text((cx, cy), txt, font=font, fill=color, anchor="mm"); return L


THEME_CLEAN = dict(bg=None, num=WHITE, track=(255, 255, 255, 70), fill=WHITE, bar=WHITE, badge_fill=WHITE, badge_text=INK,
                   serif=True, line2=WHITE, handle_fill=WHITE, handle_text=INK, cta=WHITE, label=WHITE)


def render_outro(path, cfg, fps=30, theme=None):
    th = dict(THEME_CLEAN); th.update(theme or {})
    dur = cfg.get("durasi", 2.0); n = int(round(dur * fps))
    handle, cta = cfg["handle"], cfg["cta"]
    if th["bg"] is not None:
        bg = th["bg"].copy()
    else:
        bg = Image.new("RGBA", (W, H), BLUE_CARD + (255,))
        glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([-80, 280, W + 80, 1100], fill=70)
        bg = Image.composite(Image.new("RGBA", (W, H), (110, 140, 255, 255)), bg, glow.filter(ImageFilter.GaussianBlur(160)))
    d0 = ImageDraw.Draw(bg)
    draw_text(d0, 70, 150, "1% LEBIH BAIK", POP_M(17), th["label"], spacing=4, anchor_x="l")
    draw_text(d0, 600, 150, "SETIAP HARI", POP_M(17), th["label"], spacing=4, anchor_x="r")
    sz = 26
    while POP_M(sz).getlength(cta) > 480 and sz > 18: sz -= 1
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                             "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(fps), path], stdin=subprocess.PIPE)
    l2 = SERIF(64) if th["serif"] else POP_B(46); hf = POP_B(30)
    for i in range(n):
        t = i / fps
        img = bg.copy(); d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, 10], fill=th["bar"])
        v = _out((t - 0.1) / 0.9)
        txt = "1%" if t >= 1.0 else f"{v:.1f}%"
        bump = 1 + 0.12 * math.sin(_clip((t - 1.0) / 0.25) * math.pi) if t >= 1.0 else 1.0
        _blit(img, _text_layer(txt, 430, POP_B(int(230 * bump)), th["num"]), alpha=_clip(t / 0.12))
        p = _out((t - 0.15) / 0.85)
        tl = canvas(); ImageDraw.Draw(tl).rounded_rectangle([130, 590, 590, 604], radius=7, fill=th["track"])
        img.alpha_composite(tl)                                           # jalur transparan sungguhan
        if p > 0.01: d.rounded_rectangle([130, 590, 130 + 460 * p, 604], radius=7, fill=th["fill"])
        if t >= 1.0:
            sc = _back((t - 1.0) / 0.3); bw, bh = int(124 * sc), int(54 * sc)
            if bw > 4:
                bl = Image.new("RGBA", (124, 54), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
                bd.rounded_rectangle([0, 0, 123, 53], radius=27, fill=th["badge_fill"]); bd.text((62, 28), "+1%", font=POP_B(28), fill=th["badge_text"], anchor="mm")
                bl = bl.resize((bw, bh), Image.LANCZOS); img.alpha_composite(bl, (540 - bw // 2, 340 - bh // 2))
        e = _out((t - 0.9) / 0.4); _blit(img, _text_layer("lebih baik setiap hari", 690, l2, th["line2"]), alpha=e, dy=26 * (1 - e))
        e = _out((t - 1.15) / 0.35)
        hl = canvas(); hd = ImageDraw.Draw(hl); hw = hf.getlength(handle) + 70
        hd.rounded_rectangle([360 - hw / 2, 770, 360 + hw / 2, 832], radius=31, fill=th["handle_fill"])
        hd.text((360, 801), handle, font=hf, fill=th["handle_text"], anchor="mm")
        _blit(img, hl, alpha=e, dy=34 * (1 - e))
        k = int(len(cta) * _clip((t - 1.35) / 0.55))
        if k > 0:
            shown = cta[:k]; f2 = POP_M(sz); full_w = f2.getlength(cta)
            cl = canvas(); cd = ImageDraw.Draw(cl); cd.text((360 - full_w / 2, 868), shown, font=f2, fill=th["cta"])
            if k < len(cta) or int(t * 6) % 2 == 0:
                cx_ = 360 - full_w / 2 + f2.getlength(shown) + 4; cd.rectangle([cx_, 868, cx_ + 3, 868 + sz + 6], fill=th["cta"])
            _blit(img, cl)
        proc.stdin.write(img.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()


def gabung_outro(main_path, outro_path, main_dur, outro_dur, out, crf, xf=0.15):
    total = main_dur + outro_dur - xf
    fg = (f"[0:v][1:v]xfade=transition=fade:duration={xf}:offset={main_dur - xf},format=yuv420p[v];"
          f"[0:a]apad=whole_dur={total}[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", main_path, "-i", outro_path, "-filter_complex", fg, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", crf, "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "160k", "-t", str(total), out], check=True)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    brief = json.load(open(args[0], encoding="utf-8")); out = args[1]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    crf = args[2] if len(args) > 2 else "23"
    dur = brief["klip"]["durasi"]
    if "--dur" in sys.argv: dur = min(dur, float(sys.argv[sys.argv.index("--dur") + 1]))
    src, ss, gx = brief["klip"]["src"], brief["klip"]["mulai"], brief["klip"]["geser_x"]
    penutup = None if "--tanpa-outro" in sys.argv else brief.get("penutup")
    if "--outro-saja" in sys.argv:
        render_outro(out, brief["penutup"]); print("Selesai (penutup saja):", out); return
    final_out = out
    if penutup: out = os.path.join(TMP, "main.mp4")

    # audio klip untuk sinkron kata
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(brief["klip"]["durasi"]), "-i", src, "-vn", "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    allw = load_words(brief["kata_json"], brief["proper"])
    words = [dict(w, start=w["start"] - ss, end=w["end"] - ss) for w in allw if w["start"] >= ss - 0.05 and w["start"] < ss + brief["klip"]["durasi"]]
    words = snap_starts(words, audio)
    groups = make_groups(words, brief["kata_kunci_serif"], brief["maks_kata_caption"], brief["proper"])

    L = []
    cards = [(e["s"], e["e"]) for e in brief["elemen"] if e["tipe"] == "kartu"]
    for c in caption_layers(groups, brief["kata_kunci_serif"], brief["proper"], cards, dur): L.append(c)
    for i, e in enumerate(brief["elemen"]):
        if e["s"] >= dur: continue
        s, en = e["s"], min(e["e"], dur)
        if e["tipe"] == "pil":
            L.append(dict(name=f"pil{i}", img=gc.keyword_pill_layer(e["teks"], 780), s=s, e=en, slide=14, fade=0.14))
        elif e["tipe"] == "ikon":
            L.append(dict(name=f"ikon{i}", img=icon_layer(e["nama"]), s=s + 0.05, e=en, slide=14, fade=0.14))
        elif e["tipe"] == "kartu":
            L.append(dict(name=f"kartu{i}", img=make_card(e), s=s, e=en, slide=0, fade=0.2))
            L.append(dict(name=f"kata{i}", img=card_word(e), s=s + 0.5, e=en, slide=18, fade=0.2))
            for j, (t, tone, ts) in enumerate(e["pil"]):
                if ts < dur: L.append(dict(name=f"kp{i}_{j}", img=card_pill(t, tone, 880 + j * 75), s=ts, e=en, slide=14, fade=0.2))
    for l in L: l["png"] = save(l["img"], l["name"] + ".png")

    # zoom
    terms = []
    for (zs, ze, p) in brief["zoom"]:
        terms.append(f"{p - 1}*(min(max((t-{zs})/0.4,0),1)-min(max((t-{ze - 0.2})/0.2,0),1))")
    z = ("1+" + "+".join(terms)).replace("(t-", "((on/30)-")
    cx = int(round(gx * 1280 - 405 / 2)); cx = max(0, min(1280 - 405, cx))
    f = [f"[0:v]crop=405:720:{cx}:0,scale=1440:2560:flags=lanczos,"
         f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.3':d=1:s={W}x{H}:fps={FPS},"
         f"eq=contrast=1.05:saturation=1.03,colorbalance=rm=0.03:bm=-0.03,noise=alls=6:allf=t,format=yuv420p[base]",
         f"color=c=0x4B6AF5:s={W}x10:r={FPS}:d={dur}[barsrc]"]
    inputs = ["-ss", str(ss), "-t", str(dur), "-i", src]
    prev, idx = "base", 1
    for l in L:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", l["png"]]
        s, e, fi = l["s"], min(l["e"], dur), min(l["fade"], max(0.05, (min(l["e"], dur) - l["s"]) / 3))
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={s}:d={fi}:alpha=1,fade=t=out:st={e - fi}:d={fi}:alpha=1[l{idx}]")
        ye = f"{l['slide']}*(1-min(max((t-{s})/0.28,0),1))" if l["slide"] else "0"
        f.append(f"[{prev}][l{idx}]overlay=x=0:y='{ye}':enable='between(t,{s},{e})'[v{idx}]")
        prev = f"v{idx}"; idx += 1
    f.append(f"[{prev}][barsrc]overlay=x='-{W}+{W}*t/{dur}':y=0[vbar]"); prev = "vbar"
    if penutup:
        f.append(f"[{prev}]null[vout]")                 # badge "+1%" tampil di penutup, bukan di klip
    else:
        badge = save(gc.badge(), "ebadge.png")
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", badge]
        bs = dur - 2
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={bs}:d=0.25:alpha=1[bd]")
        f.append(f"[{prev}][bd]overlay=x='{W}*t/{dur}-w-4':y=16:enable='gte(t,{bs})'[vout]")
    fgp = os.path.join(TMP, "graph_engine.txt"); open(fgp, "w").write(";\n".join(f))

    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", src, "-vn",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("{"):]).group(0))
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", open(fgp).read(), "-map", "[vout]", "-map", "0:a:0", "-af", af,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", ("16" if penutup else crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), out]
    subprocess.run(cmd, check=True)
    # ringkasan caption untuk dicek
    for g in groups:
        if g[0]["start"] < dur: print(f"  {g[0]['start']:5.2f}-{g[-1]['end']:5.2f}  " + " ".join(disp(w['word'], brief['proper']) for w in g))
    if penutup:
        op = os.path.join(TMP, "outro.mp4"); render_outro(op, penutup)
        gabung_outro(out, op, dur, penutup.get("durasi", 2.0), final_out, crf); out = final_out
    if brief.get("musik") and "--tanpa-musik" not in sys.argv and "--outro-saja" not in sys.argv:
        import musik; musik.terapkan(out, brief["musik"], brief.get("musik_mulai", 0.0)); print("Musik + ducking dipasang:", brief["musik"])
    print("Selesai:", out)


if __name__ == "__main__":
    main()
