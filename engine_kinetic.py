#!/usr/bin/env python3
"""MESIN KINETIC berbasis BRIEF (brand kit v1.2).
Pakai: python3 engine_kinetic.py brief_kinetic.json out.mp4 [crf] [--dur DETIK] [--tanpa-outro] [--outro-saja]
"""
import os, sys, json, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import gaya_clean as gc
import gaya_kinetic as gk
import engine_clean as ec
import icons_clean as ic
from gaya_clean import W, H, FPS, POP_B, POP_M, canvas, text_w, draw_text, with_shadow, save, TMP

LIME, BLACK, PAPER, INK, WHITE, GREY = gk.LIME, gk.BLACK, gk.PAPER, gk.INK, gk.WHITE, gk.GREY


def icon_img(name, size, dark=True):
    """ikon: putih + sorot lemon di latar gelap; tinta + abu di latar terang"""
    im = ic.ALL[name](size, LIME if dark else GREY)
    if not dark:
        a = np.array(im); m = (a[..., 0] > 235) & (a[..., 1] > 235) & (a[..., 2] > 235) & (a[..., 3] > 0)
        a[m, 0], a[m, 1], a[m, 2] = INK; im = Image.fromarray(a)
    return im


def fit(txt, size, maxw, font=POP_B):
    while font(size).getlength(txt) > maxw and size > 36: size -= 4
    return size


def word_layer(txt, y, size, color, shadow=True):
    L = canvas(); d = ImageDraw.Draw(L)
    size = fit(txt, size, 600); draw_text(d, 360, y, txt, POP_B(size), color)
    return with_shadow(L, blur=12, alpha=0.5) if shadow else L


def caption_layers(groups, kw, proper, slides, dur):
    kwl = [k.lower() for k in kw]; out = []
    for gi, g in enumerate(groups):
        s = g[0]["start"]
        if s >= dur: continue
        nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else dur
        e = min(max(g[-1]["end"] + 0.12, s + 0.4), nxt - 0.02 if nxt - 0.02 > s + 0.25 else s + 0.25, g[-1]["end"] + 0.5)
        e = max(e, s + 0.25)
        for (cs, ce) in slides:
            if s < ce and e > cs:
                if s >= cs - 0.05: e = s
                else: e = min(e, cs)
        if e - s < 0.15: continue
        segs = []
        for w in g:
            t = ec.disp(w["word"], proper) + ("?" if w["word"].endswith("?") else "")
            segs.append((t + " ", LIME if re.sub(r"[.,;:!?]+$", "", w["word"]).lower() in kwl else WHITE))
        segs[-1] = (segs[-1][0].rstrip(), segs[-1][1])
        out.append(dict(name=f"cap{gi}", img=gk_caption(segs), s=s, e=e, slide=12, fade=0.1))
    return out


def gk_caption(segs, cy=905, size=24):
    L = canvas(); d = ImageDraw.Draw(L)
    f = POP_M(size); tw = sum(f.getlength(t) for t, _ in segs); h = size + 26
    x0 = 360 - tw / 2 - 22
    d.rounded_rectangle([x0, cy - h / 2, x0 + tw + 44, cy + h / 2], radius=h / 2, fill=BLACK + (225,))
    x = 360 - tw / 2
    for t, c in segs:
        d.text((x, cy - size * 0.68), t, font=f, fill=c); x += f.getlength(t)
    return L


def slide_layers(el, i):
    dark = el.get("gelap", True)
    s, e = el["s"], el["e"]; t = el["t"]
    base = gk.slide_bg(dark)
    L = [dict(name=f"sl{i}_bg", img=base, s=s, e=e, slide=0, fade=0.1)]
    ink = WHITE if dark else INK; sub = GREY if dark else (110, 114, 126); hi = LIME if dark else INK
    if el.get("label"):
        L.append(dict(name=f"sl{i}_lab", img=gk.label(el["label"], 470, ink if not dark else GREY, size=16), s=s + t.get("label", 0.05), e=e, slide=12, fade=0.1))
    ic_y = 520 if dark else 570
    il = canvas(); gc.paste_icon(il, icon_img(el["ikon"], 100, dark), 360, ic_y)
    L.append(dict(name=f"sl{i}_ic", img=il, s=s + t.get("ikon", 0.1), e=e, slide=22, fade=0.1))
    y = 590
    if el.get("kecil"):
        L.append(dict(name=f"sl{i}_sm", img=gk.text_layer(el["kecil"], y, 24, sub, bold=False), s=s + t.get("kecil", 0.2), e=e, slide=22, fade=0.1)); y = 640
    if el.get("tengah"):
        L.append(dict(name=f"sl{i}_md", img=gk.text_layer(el["tengah"], y, 46, ink), s=s + t.get("tengah", 0.4), e=e, slide=26, fade=0.1)); y = 690
    for j, line in enumerate(el.get("besar", [])):
        sz = fit(line, el.get("besar_size", 120), 600)
        L.append(dict(name=f"sl{i}_bg{j}", img=gk.text_layer(line, y + j * (sz + 6) - (0 if dark else 70), sz, hi),
                      s=s + t.get("besar", 0.6) + 0.18 * j, e=e, slide=40, fade=0.1))
    if el.get("pil"):
        L.append(dict(name=f"sl{i}_pil", img=gk.pill_black(el["pil"], el.get("pil_y", 780)), s=s + t.get("pil", 1.0), e=e, slide=22, fade=0.1))
    if el.get("kaki"):
        L.append(dict(name=f"sl{i}_ft", img=gk.label(el["kaki"], 870, GREY, size=15), s=s + t.get("kaki", 1.2), e=e, slide=12, fade=0.1))
    return L


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    brief = json.load(open(args[0], encoding="utf-8")); out = args[1]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    crf = args[2] if len(args) > 2 else "23"
    dur = brief["klip"]["durasi"]
    if "--dur" in sys.argv: dur = min(dur, float(sys.argv[sys.argv.index("--dur") + 1]))
    src, ss, gx = brief["klip"]["src"], brief["klip"]["mulai"], brief["klip"]["geser_x"]
    penutup = None if "--tanpa-outro" in sys.argv else brief.get("penutup")
    theme = dict(bg=gk.slide_bg(True), num=LIME, track=(255, 255, 255, 50), fill=LIME, bar=LIME, badge_fill=LIME, badge_text=INK,
                 serif=False, line2=WHITE, handle_fill=LIME, handle_text=INK, cta=WHITE, label=LIME)
    if "--outro-saja" in sys.argv:
        ec.render_outro(out, brief["penutup"], theme=theme); print("Selesai (penutup saja):", out); return
    final_out = out
    if penutup: out = os.path.join(TMP, "main_k.mp4")

    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(brief["klip"]["durasi"]), "-i", src, "-vn", "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    allw = ec.load_words(brief["kata_json"], brief["proper"])
    words = [dict(w, start=w["start"] - ss, end=w["end"] - ss) for w in allw if w["start"] >= ss - 0.05 and w["start"] < ss + brief["klip"]["durasi"]]
    words = ec.snap_starts(words, audio)
    # lebar pil: teks maks 500 px pada Poppins Medium 24
    groups, cur = [], []
    kwl = []
    for i, w in enumerate(words):
        if cur and POP_M(24).getlength(" ".join(ec.disp(x["word"], brief["proper"]) for x in cur + [w])) > 500:
            groups.append(cur); cur = []
        cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None; t = w["word"]
        if (len(cur) >= brief["maks_kata_caption"] or t[-1] in ".?!" or (t[-1] in ",;:" and len(cur) >= 2)
                or (nxt and nxt["start"] - w["end"] > 0.35) or nxt is None):
            groups.append(cur); cur = []

    L = []; slides = [(e["s"], e["e"]) for e in brief["elemen"] if e["tipe"] == "slide"]
    L += caption_layers(groups, brief["kata_kunci_lemon"], brief["proper"], slides, dur)
    strikes = []
    for i, e in enumerate(brief["elemen"]):
        if e["s"] >= dur: continue
        s, en = e["s"], min(e["e"], dur)
        tp = e["tipe"]
        if tp == "label":
            L.append(dict(name=f"lb{i}", img=gk.label(e["teks"], e.get("y", 108), LIME if e.get("warna", "lemon") == "lemon" else WHITE), s=s, e=en, slide=12, fade=0.1))
        elif tp == "judul":
            for j, (txt, warna, ts) in enumerate(e["kata"]):
                if ts < dur:
                    L.append(dict(name=f"jd{i}_{j}", img=word_layer(txt, e["y"] + j * e.get("jarak", 100), e.get("size", 92), LIME if warna == "lemon" else WHITE),
                                  s=ts, e=en, slide=34, fade=0.12))
        elif tp == "coret":
            if e["s"] < dur: strikes.append(dict(x=e["x"], y=e["y"], w=e["w"], s=e["s"], dt=e.get("dt", 0.3), e=en))
        elif tp == "chip":
            L.append(dict(name=f"ch{i}", img=gk.chip(e["teks"], e["sub"], icon_img(e["ikon"], 40), e["y"]), s=s, e=en, slide=24, fade=0.12))
        elif tp == "slide":
            L += slide_layers(e, i)
    for l in L:
        l["e"] = min(l["e"], dur)
        if l["s"] >= l["e"] - 0.05: l["skip"] = True
    L = [l for l in L if not l.get("skip")]
    for l in L: l["png"] = save(l["img"], l["name"] + ".png")

    terms = [f"{p - 1}*(min(max((t-{zs})/0.4,0),1)-min(max((t-{ze - 0.2})/0.2,0),1))" for (zs, ze, p) in brief["zoom"]]
    z = ("1+" + "+".join(terms)).replace("(t-", "((on/30)-")
    cx = int(round(gx * 1280 - 405 / 2)); cx = max(0, min(1280 - 405, cx))
    f = [f"[0:v]crop=405:720:{cx}:0,scale=1440:2560:flags=lanczos,"
         f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.3':d=1:s={W}x{H}:fps={FPS},"
         f"eq=contrast=1.05:saturation=1.03,colorbalance=rm=0.03:bm=-0.03,noise=alls=6:allf=t,format=yuv420p[base]"]
    inputs = ["-ss", str(ss), "-t", str(dur), "-i", src]
    prev, idx = "base", 1
    # urutan: elemen wajah dulu, slide (latar penuh) di atasnya, lalu caption tidak boleh menimpa slide (sudah dipotong)
    for l in L:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", l["png"]]
        s, e, fi = l["s"], l["e"], min(l["fade"], max(0.05, (l["e"] - l["s"]) / 3))
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={s}:d={fi}:alpha=1,fade=t=out:st={e - fi}:d={fi}:alpha=1[l{idx}]")
        ye = f"{l['slide']}*(1-min(max((t-{s})/0.25,0),1))" if l["slide"] else "0"
        f.append(f"[{prev}][l{idx}]overlay=x=0:y='{ye}':enable='between(t,{s},{e})'[v{idx}]")
        prev = f"v{idx}"; idx += 1
    for k, st in enumerate(strikes):
        sp = save(Image.new("RGBA", (int(st["w"]), 8), LIME + (255,)), f"coret{k}.png")
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", sp]
        f.append(f"[{idx}:v]format=rgba,scale=w='max(2,{st['w']}*min(max((t-{st['s']})/{st['dt']},0),1))':h=8:eval=frame[st{k}]")
        f.append(f"[{prev}][st{k}]overlay=x={st['x']}:y={st['y']}:enable='between(t,{st['s']},{st['e']})'[vs{k}]")
        prev = f"vs{k}"; idx += 1
    bar = save(gk.bar_png(), "kbar2.png")
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", bar]
    f.append(f"[{prev}][{idx}:v]overlay=x='-{W}+{W}*t/{dur}':y=0[vbar]"); prev = "vbar"; idx += 1
    if penutup:
        f.append(f"[{prev}]null[vout]")
    else:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", save(gk.badge_png(), "kbadge2.png")]
        bs = dur - 2
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={bs}:d=0.25:alpha=1[bd]")
        f.append(f"[{prev}][bd]overlay=x='{W}*t/{dur}-w-4':y=16:enable='gte(t,{bs})'[vout]")
    fgp = os.path.join(TMP, "graph_kin_engine.txt"); open(fgp, "w").write(";\n".join(f))

    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", src, "-vn",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("{"):]).group(0))
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", open(fgp).read(), "-map", "[vout]", "-map", "0:a:0", "-af", af,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", ("16" if penutup else crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), out]
    subprocess.run(cmd, check=True)
    for g in groups:
        if g[0]["start"] < dur: print(f"  {g[0]['start']:5.2f}-{g[-1]['end']:5.2f}  " + " ".join(ec.disp(w['word'], brief['proper']) for w in g))
    if penutup:
        op = os.path.join(TMP, "outro_k.mp4"); ec.render_outro(op, penutup, theme=theme)
        ec.gabung_outro(out, op, dur, penutup.get("durasi", 2.0), final_out, crf); out = final_out
    if brief.get("musik") and "--tanpa-musik" not in sys.argv and "--outro-saja" not in sys.argv:
        import musik; musik.terapkan(out, brief["musik"], brief.get("musik_mulai", 0.0)); print("Musik + ducking dipasang:", brief["musik"])
    print("Selesai:", out)


if __name__ == "__main__":
    main()
