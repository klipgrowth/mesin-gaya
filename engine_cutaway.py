#!/usr/bin/env python3
"""MESIN CUTAWAY berbasis BRIEF.
Pakai: python3 engine_cutaway.py brief.json out.mp4 [crf] [--dur N] [--tanpa-outro] [--outro-saja] [--tanpa-musik]"""
import os, sys, json, re, subprocess
import numpy as np
from PIL import Image
import gaya_clean as gc
import gaya_cutaway as gx_
import engine_clean as ec
from gaya_clean import W, H, FPS, save, TMP

RED, WHITE, INK = gx_.RED, gx_.WHITE, gx_.INK


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    brief = json.load(open(args[0], encoding="utf-8")); out = args[1]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    crf = args[2] if len(args) > 2 else "23"
    full = brief["klip"]["durasi"]; dur = full
    if "--dur" in sys.argv: dur = min(full, float(sys.argv[sys.argv.index("--dur") + 1]))
    src, ss, gxs = brief["klip"]["src"], brief["klip"]["mulai"], brief["klip"]["geser_x"]
    penutup = None if "--tanpa-outro" in sys.argv else brief.get("penutup")
    theme = dict(bg=gx_.bg(True), num=WHITE, track=(255, 255, 255, 45), fill=RED, bar=RED, badge_fill=RED, badge_text=WHITE,
                 serif=False, line2=WHITE, handle_fill=RED, handle_text=WHITE, cta=WHITE, label=(170, 180, 205))
    if "--outro-saja" in sys.argv:
        ec.render_outro(out, brief["penutup"], theme=theme); print("Selesai (penutup saja):", out); return
    final_out = out
    if penutup: out = os.path.join(TMP, "main_c.mp4")

    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(full), "-i", src, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    allw = ec.load_words(brief["kata_json"], brief["proper"])
    words = ec.snap_starts([dict(w, start=w["start"] - ss, end=w["end"] - ss) for w in allw if w["start"] >= ss - 0.05 and w["start"] < ss + full], audio)
    sty = {k: [x.lower() for x in v] for k, v in brief["kunci"].items()}
    def style(w):
        c = re.sub(r"[.,;:!?]+$", "", w["word"]).lower()
        for k in ("kotak", "coret", "merah"):
            if c in sty.get(k, []): return k
        return "normal"
    groups, cur = [], []
    f50 = gx_.POP_B(66)
    for i, w in enumerate(words):
        if cur and f50.getlength(" ".join(ec.disp(x["word"], brief["proper"]) for x in cur + [w])) > 1240:
            groups.append(cur); cur = []
        cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None; tk = w["word"]
        if (len(cur) >= brief["maks_kata_caption"] or tk[-1] in ".?!" or (tk[-1] in ",;:" and len(cur) >= 2)
                or (nxt and nxt["start"] - w["end"] > 0.35) or nxt is None):
            groups.append(cur); cur = []
    cuts = [(c["s"], c["e"]) for c in brief["cutaway"]]
    L = []
    def add(name, img, s, e, slide=0, fade=0.1):
        e = min(e, dur)
        if s < e - 0.04: L.append(dict(name=name, png=save(img, name + ".png"), s=s, e=e, slide=slide, fade=fade))
    for gi, g in enumerate(groups):
        s0 = g[0]["start"]
        if s0 >= dur: continue
        nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else dur
        e0 = min(max(g[-1]["end"] + 0.12, s0 + 0.4), nxt - 0.02 if nxt - 0.02 > s0 + 0.25 else s0 + 0.25, g[-1]["end"] + 0.5); e0 = max(e0, s0 + 0.25)
        for (cs, ce) in cuts:                       # caption wajah dipotong saat cutaway
            if s0 < ce and e0 > cs:
                if s0 >= cs - 0.05: e0 = s0
                else: e0 = min(e0, cs)
        if e0 - s0 < 0.15: continue
        frames = gx_.caption_frames([(ec.disp(w["word"], brief["proper"]) + ("?" if w["word"].endswith("?") else ""), style(w)) for w in g], sty)
        for k, im in enumerate(frames):
            ks = g[k]["start"]; ke = g[k + 1]["start"] if k + 1 < len(g) else e0
            ke = e0 if k + 1 == len(g) else min(ke, e0)
            add(f"ccap{gi}_{k}", im, ks, ke, 0, 0.04)
    for ci, c in enumerate(brief["cutaway"]):
        if c["s"] >= dur: continue
        s, e, t = c["s"], c["e"], c.get("t", {}); gel = c.get("bg") == "gelap"
        add(f"cu{ci}_bg", gx_.bg(gel), s, e, 0, 0.08)
        if c.get("badge"): add(f"cu{ci}_bd", gx_.badges(c["badge"], gel), s + t.get("badge", 0.08), e, 22, 0.1)
        if c.get("gambar"): add(f"cu{ci}_im", gx_.gambar_img(c["gambar"], maxw=c.get("gambar_maks", [640, 500])[0], maxh=c.get("gambar_maks", [640, 500])[1], merah=c.get("gambar_merah", False)), s + t.get("gambar", 0.2), e, 40, 0.12)
        ln = c.get("baris", [])
        if len(ln) > 0: add(f"cu{ci}_l1", gx_.caption_line(ln[0], 600, WHITE if gel else INK), s + t.get("baris", 0.25), e, 24, 0.1)
        if len(ln) > 1: add(f"cu{ci}_l2", gx_.caption_line(ln[1], 668, RED if gel else gx_.NAVY_TXT), s + t.get("baris", 0.25) + 0.2, e, 24, 0.1)

    cx = int(round(gxs * 1280 - 405 / 2)); cx = max(0, min(1280 - 405, cx))
    terms = [f"{p - 1}*(min(max((t-{zs})/0.4,0),1)-min(max((t-{ze - 0.2})/0.2,0),1))" for (zs, ze, p) in brief["zoom"]]
    z = ("1+" + "+".join(terms)).replace("(t-", "((on/30)-")
    f = [f"[0:v]crop=405:720:{cx}:0,scale=1440:2560:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.3':d=1:s={W}x{H}:fps={FPS},"
         f"eq=contrast=1.06:saturation=0.98:brightness=-0.02,colorbalance=rm=-0.02:bm=0.03,noise=alls=5:allf=t,format=yuv420p[base]"]
    inputs = ["-ss", str(ss), "-t", str(dur), "-i", src]; prev, idx = "base", 1
    for l in L:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", l["png"]]
        s, e, fi = l["s"], l["e"], min(l["fade"], max(0.04, (l["e"] - l["s"]) / 3))
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={s}:d={fi}:alpha=1,fade=t=out:st={e - fi}:d={fi}:alpha=1[l{idx}]")
        ye = f"{l['slide']}*(1-min(max((t-{s})/0.25,0),1))" if l["slide"] else "0"
        f.append(f"[{prev}][l{idx}]overlay=x=0:y='{ye}':enable='between(t,{s},{e})'[v{idx}]"); prev = f"v{idx}"; idx += 1
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", save(gx_.bar_png(), "cbar.png")]
    f.append(f"[{prev}][{idx}:v]overlay=x='-{W}+{W}*t/{dur}':y=0[vbar]"); prev = "vbar"; idx += 1
    if penutup: f.append(f"[{prev}]null[vout]")
    else:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", save(gx_.badge_png(), "cbadge.png")]; bs = dur - 2
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={bs}:d=0.25:alpha=1[bd]")
        f.append(f"[{prev}][bd]overlay=x='{W}*t/{dur}-w-4':y=16:enable='gte(t,{bs})'[vout]")
    fgp = os.path.join(TMP, "graph_cutaway.txt"); open(fgp, "w").write(";\n".join(f))
    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", src, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("{"):]).group(0))
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", open(fgp).read(), "-map", "[vout]", "-map", "0:a:0", "-af", af,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", ("16" if penutup else crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), out], check=True)
    for g in groups:
        if g[0]["start"] < dur: print(f"  {g[0]['start']:5.2f}-{g[-1]['end']:5.2f}  " + " ".join(ec.disp(w['word'], brief['proper']) for w in g))
    if penutup:
        op = os.path.join(TMP, "outro_c.mp4"); ec.render_outro(op, penutup, theme=theme)
        ec.gabung_outro(out, op, dur, penutup.get("durasi", 2.0), final_out, crf); out = final_out
    if brief.get("musik") and "--tanpa-musik" not in sys.argv:
        import musik; musik.terapkan(out, brief["musik"], brief.get("musik_mulai", 0.0)); print("Musik + ducking dipasang:", brief["musik"])
    print("Selesai:", out)


if __name__ == "__main__":
    main()
