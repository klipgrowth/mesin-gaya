#!/usr/bin/env python3
"""MESIN EDITORIAL berbasis BRIEF (brand kit v1.2).
Pakai: python3 engine_editorial.py brief_editorial.json out.mp4 [crf] [--dur N] [--tanpa-outro] [--outro-saja]
"""
import os, sys, json, re, subprocess
import numpy as np
from PIL import Image, ImageDraw
import gaya_clean as gc
import gaya_editorial as ge
import engine_clean as ec
from gaya_clean import W, H, FPS, POP_B, canvas, draw_text, with_shadow, save, TMP

LEMON, NAVY, INK, WHITE, GREY = ge.LEMON, ge.NAVY, ge.INK, ge.WHITE, ge.GREY


def fit(txt, size, maxw, font=POP_B):
    while font(size).getlength(txt) > maxw and size > 30: size -= 4
    return size


def caption_img(segs, y=850, size=30):
    L = canvas(); d = ImageDraw.Draw(L); f = POP_B(size)
    tw = sum(f.getlength(t) for t, _ in segs); x = 360 - tw / 2
    for t, c in segs:
        d.text((x, y - size * 0.7), t, font=f, fill=c); x += f.getlength(t)
    return with_shadow(L, blur=9, alpha=0.6)


def caption_layers(groups, kw, proper, cards, dur):
    kwl = [k.lower() for k in kw]; out = []
    for gi, g in enumerate(groups):
        s = g[0]["start"]
        if s >= dur: continue
        nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else dur
        e = min(max(g[-1]["end"] + 0.12, s + 0.4), nxt - 0.02 if nxt - 0.02 > s + 0.25 else s + 0.25, g[-1]["end"] + 0.5)
        e = max(e, s + 0.25)
        for (cs, ce) in cards:
            if s < ce and e > cs:
                if s >= cs - 0.05: e = s
                else: e = min(e, cs)
        if e - s < 0.15: continue
        segs = []
        for w in g:
            t = ec.disp(w["word"], proper) + ("?" if w["word"].endswith("?") else "")
            segs.append((t + " ", LEMON if re.sub(r"[.,;:!?]+$", "", w["word"]).lower() in kwl else WHITE))
        segs[-1] = (segs[-1][0].rstrip(), segs[-1][1])
        out.append(dict(name=f"cap{gi}", img=caption_img(segs), s=s, e=e, slide=12, fade=0.1))
    return out


def kartu_layers(el, i):
    s, e, t = el["s"], el["e"], el.get("t", {})
    dark = el.get("gelap", False); L = []
    def add(n, img, ts, slide=22, fade=0.12, end=None): L.append(dict(name=f"k{i}_{n}", img=img, s=s + ts, e=(s + end if end else e), slide=slide, fade=fade))
    L.append(dict(name=f"k{i}_bg", img=ge.paper_bg(dark), s=s, e=e, slide=0, fade=0.1))
    L.append(dict(name=f"k{i}_mk", img=ge.frame_marks(dark, "1% LEBIH BAIK", el.get("tepi", "CARA LIHAT")), s=s, e=e, slide=0, fade=0.1))
    col = (150, 156, 175) if dark else INK
    if el.get("label"): add("lab", ge.tiny_label(el["label"], 175, col), t.get("label", 0.1), 10)
    if el.get("x"): add("x", ge.x_icon(), t.get("x", 0.2), 16)
    if el.get("kecil"): add("sm", ge.line_text(el["kecil"], 395 if dark else 330, 30, col), t.get("kecil", 0.15), 14)
    if el.get("besar"):
        sz = fit(el["besar"], 150, 600); add("big", ge.line_text(el["besar"], 430, sz, (205, 210, 225), bold=True), t.get("besar", 0.4), 30)
    if el.get("vs"): add("vs", ge.vs_line(), t.get("vs", 0.9), 0)
    if el.get("serif"): add("sf", ge.serif_text(el["serif"], 372, fit(el["serif"], 84, 600, ge.SERIF), INK), t.get("serif", 0.6), 22)
    for oi, o in enumerate(el["objek"] if isinstance(el.get("objek"), list) else [el["objek"]] if el.get("objek") else []):
        sh, ob = ge.object_layers(o["nama"], o["cy"], o.get("maxw", 470), o.get("maxh", 340), o.get("plat", False))
        t0 = o.get("t0", t.get("objek", 0.3)); t1 = o.get("t1")
        add(f"osh{oi}", sh, t0, 0, end=t1); add(f"ob{oi}", ob, t0, 34, end=t1)
    if el.get("box"): add("box", ge.lemon_box(el["box"], el.get("box_y", 930)), t.get("box", 1.0), 18)
    return L


def wajah_layers(el, i, ul):
    s, e, t = el["s"], el["e"], el.get("t", {}); L = []
    def add(n, img, st, slide=20, fade=0.12): L.append(dict(name=f"w{i}_{n}", img=img, s=st, e=e, slide=slide, fade=fade))
    if el.get("label"): add("lab", ge.tiny_label(el["label"], el.get("label_y", 655)), s + t.get("label", 0.1), 10)
    for j, (txt, warna, ts, y, size) in enumerate(el.get("serif", [])):
        c = LEMON if warna == "lemon" else WHITE
        size = fit(txt, size, 620, ge.SERIF)
        add(f"sf{j}", with_shadow(ge.serif_text(txt, y, size, c), 8, 0.55), ts, 20)
        if warna != "lemon" and el.get("garis") and j == 0:
            w = int(ge.SERIF(size).getlength(txt)); ul.append(dict(x=int(360 - w / 2), y=y + 92, w=w, s=ts + 0.35, e=e))
    for j, n in enumerate(el.get("notif", [])):
        title, sub, y, ts = n[:4]
        add(f"n{j}", ge.notif(title, sub, y, icon=(n[4] if len(n) > 4 else None)), ts, 22)
    return L


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    brief = json.load(open(args[0], encoding="utf-8")); out = args[1]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    crf = args[2] if len(args) > 2 else "23"
    dur = brief["klip"]["durasi"]
    if "--dur" in sys.argv: dur = min(dur, float(sys.argv[sys.argv.index("--dur") + 1]))
    src, ss, gx = brief["klip"]["src"], brief["klip"]["mulai"], brief["klip"]["geser_x"]
    penutup = None if "--tanpa-outro" in sys.argv else brief.get("penutup")
    theme = dict(bg=ge.paper_bg(False), num=INK, track=(21, 21, 21, 40), fill=INK, bar=LEMON, badge_fill=LEMON, badge_text=INK,
                 serif=True, line2=INK, handle_fill=NAVY, handle_text=LEMON, cta=INK, label=GREY)
    if "--outro-saja" in sys.argv:
        ec.render_outro(out, brief["penutup"], theme=theme); print("Selesai (penutup saja):", out); return
    final_out = out
    if penutup: out = os.path.join(TMP, "main_e.mp4")

    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(brief["klip"]["durasi"]), "-i", src, "-vn", "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    allw = ec.load_words(brief["kata_json"], brief["proper"])
    words = [dict(w, start=w["start"] - ss, end=w["end"] - ss) for w in allw if w["start"] >= ss - 0.05 and w["start"] < ss + brief["klip"]["durasi"]]
    words = ec.snap_starts(words, audio)
    groups, cur = [], []
    for i, w in enumerate(words):
        if cur and ge.POP_B(30).getlength(" ".join(ec.disp(x["word"], brief["proper"]) for x in cur + [w])) > 520:
            groups.append(cur); cur = []
        cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None; tk = w["word"]
        if (len(cur) >= brief["maks_kata_caption"] or tk[-1] in ".?!" or (tk[-1] in ",;:" and len(cur) >= 2)
                or (nxt and nxt["start"] - w["end"] > 0.35) or nxt is None):
            groups.append(cur); cur = []

    cards = [(e["s"], e["e"]) for e in brief["elemen"] if e["tipe"] == "kartu"]
    L = caption_layers(groups, brief["kata_kunci"], brief["proper"], cards, dur); ul = []
    for i, e in enumerate(brief["elemen"]):
        if e["s"] >= dur: continue
        e = dict(e); e["e"] = min(e["e"], dur)
        L += kartu_layers(e, i) if e["tipe"] == "kartu" else wajah_layers(e, i, ul)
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
    for l in L:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", l["png"]]
        s, e, fi = l["s"], l["e"], min(l["fade"], max(0.05, (l["e"] - l["s"]) / 3))
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={s}:d={fi}:alpha=1,fade=t=out:st={e - fi}:d={fi}:alpha=1[l{idx}]")
        ye = f"{l['slide']}*(1-min(max((t-{s})/0.28,0),1))" if l["slide"] else "0"
        f.append(f"[{prev}][l{idx}]overlay=x=0:y='{ye}':enable='between(t,{s},{e})'[v{idx}]")
        prev = f"v{idx}"; idx += 1
    for k, u in enumerate(ul):
        if u["s"] >= dur: continue
        sp = save(Image.new("RGBA", (u["w"], 7), LEMON + (255,)), f"ul{k}.png")
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", sp]
        f.append(f"[{idx}:v]format=rgba,scale=w='max(2,{u['w']}*min(max((t-{u['s']})/0.35,0),1))':h=7:eval=frame[ul{k}]")
        f.append(f"[{prev}][ul{k}]overlay=x={u['x']}:y={u['y']}:enable='between(t,{u['s']},{min(u['e'], dur)})'[vu{k}]")
        prev = f"vu{k}"; idx += 1
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", save(ge.bar_png(), "ebar2.png")]
    f.append(f"[{prev}][{idx}:v]overlay=x='-{W}+{W}*t/{dur}':y=0[vbar]"); prev = "vbar"; idx += 1
    if penutup:
        f.append(f"[{prev}]null[vout]")
    else:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", save(ge.badge_png(), "ebadge2.png")]
        bs = dur - 2
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={bs}:d=0.25:alpha=1[bd]")
        f.append(f"[{prev}][bd]overlay=x='{W}*t/{dur}-w-4':y=16:enable='gte(t,{bs})'[vout]")
    fgp = os.path.join(TMP, "graph_edt_engine.txt"); open(fgp, "w").write(";\n".join(f))

    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", src, "-vn",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("{"):]).group(0))
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", open(fgp).read(), "-map", "[vout]", "-map", "0:a:0", "-af", af,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", ("16" if penutup else crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), out]
    subprocess.run(cmd, check=True)
    if penutup:
        op = os.path.join(TMP, "outro_e.mp4"); ec.render_outro(op, penutup, theme=theme)
        ec.gabung_outro(out, op, dur, penutup.get("durasi", 2.0), final_out, crf); out = final_out
    if brief.get("musik") and "--tanpa-musik" not in sys.argv and "--outro-saja" not in sys.argv:
        import musik; musik.terapkan(out, brief["musik"], brief.get("musik_mulai", 0.0)); print("Musik + ducking dipasang:", brief["musik"])
    print("Selesai:", out)


if __name__ == "__main__":
    main()
