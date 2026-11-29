#!/usr/bin/env python3
"""MESIN MIDNIGHT berbasis BRIEF.
Pakai: python3 engine_midnight.py brief.json out.mp4 [crf] [--dur N] [--tanpa-outro] [--outro-saja] [--tanpa-musik]"""
import os, sys, json, re, subprocess, math
import numpy as np
from PIL import Image, ImageDraw
import gaya_clean as gc
import gaya_midnight as gm
import engine_clean as ec
from gaya_clean import W, H, FPS, canvas, save, TMP

COPPER, CREAM, MUTE, CARD, CARD_LINE, INK = gm.COPPER, gm.CREAM, gm.MUTE, gm.CARD, gm.CARD_LINE, gm.INK
_clip, _out, _back = ec._clip, ec._out, ec._back


def render_outro(path, cfg, fps=30):
    dur = cfg.get("durasi", 2.0); n = int(round(dur * fps)); cta, handle = cfg["cta"], cfg["handle"]
    base = gm.bg(divider=False, full=True)
    sz = 30
    while gm.SERIF_I(sz).getlength(cta) > 430 and sz > 18: sz -= 1
    fc = gm.SERIF_I(sz); fh = gm.SERIF_I(44); fl = gm.MONO(15)
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                             "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(fps), path], stdin=subprocess.PIPE)
    T0, T1 = 0.5, 1.4
    for i in range(n):
        t = i / fps; img = base.copy(); d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, 10], fill=COPPER)
        a = _out((t - 0.05) / 0.3)
        lab = canvas(); ld = ImageDraw.Draw(lab); gm.text_c(ld, 360, 520, "1% LEBIH BAIK SETIAP HARI", fl, MUTE + (int(255 * a),), spacing=5); img.alpha_composite(lab)
        e = _out((t - 0.1) / 0.35); dy = int(26 * (1 - e)); y0 = 590 + dy
        pill = canvas(); pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle([60, y0, 660, y0 + 84], radius=42, fill=CARD + (int(245 * e),), outline=CARD_LINE + (int(255 * e),), width=2)
        pd.ellipse([84, y0 + 24, 120, y0 + 60], fill=(38, 52, 96, int(255 * e)))
        k = int(len(cta) * _clip((t - T0) / (T1 - T0)))
        if e > 0.5 and k > 0:
            pd.text((140, y0 + 42), cta[:k], font=fc, fill=CREAM, anchor="lm")
        if e > 0.5 and (k < len(cta) or int(t * 6) % 2 == 0):
            cxp = 140 + fc.getlength(cta[:k]) + 4; pd.rectangle([cxp, y0 + 26, cxp + 2, y0 + 58], fill=CREAM)
        done = t >= T1 + 0.05; sc = 1 + (0.18 * math.sin(_clip((t - T1 - 0.05) / 0.3) * math.pi) if done else 0)
        r = 28 * sc; bx, by = 618, y0 + 42
        pd.ellipse([bx - r, by - r, bx + r, by + r], fill=(COPPER if done else (38, 52, 96)) + (int(255 * e),))
        ac = INK if done else MUTE
        pd.line([(bx - 9, by), (bx + 9, by)], fill=ac, width=3); pd.line([(bx + 2, by - 8), (bx + 10, by), (bx + 2, by + 8)], fill=ac, width=3, joint="curve")
        img.alpha_composite(pill)
        h_e = _out((t - 1.45) / 0.35)
        if h_e > 0:
            hl = canvas(); hd = ImageDraw.Draw(hl); hd.text((360, 790 + int(26 * (1 - h_e))), handle, font=fh, fill=COPPER + (int(255 * h_e),), anchor="mm"); img.alpha_composite(hl)
        proc.stdin.write(img.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    brief = json.load(open(args[0], encoding="utf-8")); out = args[1]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    crf = args[2] if len(args) > 2 else "23"
    full = brief["klip"]["durasi"]; dur = full
    if "--dur" in sys.argv: dur = min(full, float(sys.argv[sys.argv.index("--dur") + 1]))
    src, ss, gx = brief["klip"]["src"], brief["klip"]["mulai"], brief["klip"]["geser_x"]
    penutup = None if "--tanpa-outro" in sys.argv else brief.get("penutup")
    if "--outro-saja" in sys.argv:
        render_outro(out, brief["penutup"]); print("Selesai (penutup saja):", out); return
    final_out = out
    if penutup: out = os.path.join(TMP, "main_m.mp4")

    # --- caption ---
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(full), "-i", src, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    allw = ec.load_words(brief["kata_json"], brief["proper"])
    words = ec.snap_starts([dict(w, start=w["start"] - ss, end=w["end"] - ss) for w in allw if w["start"] >= ss - 0.05 and w["start"] < ss + full], audio)
    kwl = [k.lower() for k in brief["kata_kunci"]]
    groups, cur = [], []
    for i, w in enumerate(words):
        if cur and gm.SERIF_R(44).getlength(" ".join(ec.disp(x["word"], brief["proper"]) for x in cur + [w])) > 600:
            groups.append(cur); cur = []
        cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None; tk = w["word"]
        if (len(cur) >= brief["maks_kata_caption"] or tk[-1] in ".?!" or (tk[-1] in ",;:" and len(cur) >= 2)
                or (nxt and nxt["start"] - w["end"] > 0.35) or nxt is None):
            groups.append(cur); cur = []
    L = []
    def add(name, img, s, e, slide=0, fade=0.1):
        e = min(e, dur)
        if s < e - 0.05: L.append(dict(name=name, png=save(img, name + ".png"), s=s, e=e, slide=slide, fade=fade))
    for gi, g in enumerate(groups):
        s = g[0]["start"]
        if s >= dur: continue
        nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else dur
        e = min(max(g[-1]["end"] + 0.12, s + 0.4), nxt - 0.02 if nxt - 0.02 > s + 0.25 else s + 0.25, g[-1]["end"] + 0.5); e = max(e, s + 0.25)
        segs = []
        for w in g:
            t = ec.disp(w["word"], brief["proper"]) + ("?" if w["word"].endswith("?") else "")
            segs.append((t + " ", re.sub(r"[.,;:!?]+$", "", w["word"]).lower() in kwl))
        segs[-1] = (segs[-1][0].rstrip(), segs[-1][1])
        add(f"mcap{gi}", gm.caption_img(segs), s, e, 10, 0.08)
    for pi, p in enumerate(brief["panel"]):
        if p["s"] >= dur: continue
        ks = p["kartu"]; n = len(ks)
        for ki, k in enumerate(ks):
            w, x0 = (300, 210) if n == 1 else (280, 68 + ki * 304)
            add(f"mp{pi}_{ki}", gm.card_img(k, x0, 272, w), p["s"] + k.get("t", 0.0), p["e"], 26, 0.14)

    # --- grafik ---
    cx = int(round(gx * 1280 - 816 / 2)); cx = max(0, min(1280 - 816, cx))
    terms = [f"{pz - 1}*(min(max((t-{zs})/0.4,0),1)-min(max((t-{ze - 0.2})/0.2,0),1))" for (zs, ze, pz) in brief["zoom"]]
    z = (str(brief.get("zoom_dasar", 1.0)) + "+" + "+".join(terms)).replace("(t-", "((on/30)-")
    f = [f"[1:v]crop=816:720:{cx}:0,scale=1440:1270:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.2':d=1:s={W}x{gm.PERSON_H}:fps={FPS},"
         f"eq=contrast=1.06:saturation=0.98:brightness=-0.02,colorbalance=rm=-0.02:bm=0.04,noise=alls=5:allf=t,format=yuv420p[pv]",
         f"[0:v][pv]overlay=0:{gm.PERSON_Y}[base]"]
    inputs = ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", save(gm.bg(), "mbg.png"), "-ss", str(ss), "-t", str(dur), "-i", src]
    prev, idx = "base", 2
    for l in L:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", l["png"]]
        s, e, fi = l["s"], l["e"], min(l["fade"], max(0.05, (l["e"] - l["s"]) / 3))
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={s}:d={fi}:alpha=1,fade=t=out:st={e - fi}:d={fi}:alpha=1[l{idx}]")
        ye = f"{l['slide']}*(1-min(max((t-{s})/0.28,0),1))" if l["slide"] else "0"
        f.append(f"[{prev}][l{idx}]overlay=x=0:y='{ye}':enable='between(t,{s},{e})'[v{idx}]"); prev = f"v{idx}"; idx += 1
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", save(gm.bar_png(), "mbar.png")]
    f.append(f"[{prev}][{idx}:v]overlay=x='-{W}+{W}*t/{dur}':y=0[vbar]"); prev = "vbar"; idx += 1
    if penutup: f.append(f"[{prev}]null[vout]")
    else:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", save(gm.badge_png(), "mbadge.png")]; bs = dur - 2
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={bs}:d=0.25:alpha=1[bd]")
        f.append(f"[{prev}][bd]overlay=x='{W}*t/{dur}-w-4':y=16:enable='gte(t,{bs})'[vout]")
    fgp = os.path.join(TMP, "graph_midnight.txt"); open(fgp, "w").write(";\n".join(f))
    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", src, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("{"):]).group(0))
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", open(fgp).read(), "-map", "[vout]", "-map", "1:a:0", "-af", af,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", ("16" if penutup else crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), out], check=True)
    for g in groups:
        if g[0]["start"] < dur: print(f"  {g[0]['start']:5.2f}-{g[-1]['end']:5.2f}  " + " ".join(ec.disp(w['word'], brief['proper']) for w in g))
    if penutup:
        op = os.path.join(TMP, "outro_m.mp4"); render_outro(op, penutup)
        ec.gabung_outro(out, op, dur, penutup.get("durasi", 2.0), final_out, crf); out = final_out
    if brief.get("musik") and "--tanpa-musik" not in sys.argv:
        import musik; musik.terapkan(out, brief["musik"], brief.get("musik_mulai", 0.0)); print("Musik + ducking dipasang:", brief["musik"])
    print("Selesai:", out)


if __name__ == "__main__":
    main()
