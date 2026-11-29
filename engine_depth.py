#!/usr/bin/env python3
"""MESIN DEPTH berbasis BRIEF (brand kit v1.2). Matte orang RVM di-cache di tmp/ (pakai --reuse).
Pakai: python3 engine_depth.py brief_depth.json out.mp4 [crf] [--dur N] [--tanpa-outro] [--outro-saja] [--reuse]
"""
import os, sys, json, re, subprocess
import numpy as np
from PIL import Image, ImageDraw
import gaya_clean as gc
import gaya_depth as gd
import engine_clean as ec
import engine_kinetic as ek
from gaya_clean import W, H, FPS, canvas, draw_text, with_shadow, save, TMP

GREEN, CREAM, YELLOW, INK, WHITE, GOLD = gd.GREEN, gd.CREAM, gd.YELLOW, gd.INK, gd.WHITE, gd.GOLD
COL = dict(putih=WHITE, kuning=YELLOW, ink=INK, emas=GOLD, krem=CREAM)
ek.LIME = YELLOW; ek.gk_caption = lambda segs: gd.pill_caption(segs)


def fit(txt, size, maxw, font):
    while font(size).getlength(txt) > maxw and size > 40: size -= 6
    return size


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    brief = json.load(open(args[0], encoding="utf-8")); out = args[1]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    crf = args[2] if len(args) > 2 else "23"; reuse = "--reuse" in sys.argv
    full = brief["klip"]["durasi"]; dur = full
    if "--dur" in sys.argv: dur = min(full, float(sys.argv[sys.argv.index("--dur") + 1]))
    src, ss, gx = brief["klip"]["src"], brief["klip"]["mulai"], brief["klip"]["geser_x"]
    penutup = None if "--tanpa-outro" in sys.argv else brief.get("penutup")
    theme = dict(bg=gd.solid_bg(GREEN), num=CREAM, track=(255, 255, 255, 50), fill=YELLOW, bar=YELLOW, badge_fill=YELLOW, badge_text=INK,
                 serif=True, line2=CREAM, handle_fill=YELLOW, handle_text=INK, cta=CREAM, label=GOLD)
    if "--outro-saja" in sys.argv:
        ec.render_outro(out, brief["penutup"], theme=theme); print("Selesai (penutup saja):", out); return
    final_out = out
    if penutup: out = os.path.join(TMP, "main_d.mp4")

    # --- basis + matte (dibuat untuk durasi penuh, di-cache) ---
    base = os.path.join(TMP, "dp_base.mp4"); matte = os.path.join(TMP, "dp_matte.mkv"); fgrp = os.path.join(TMP, "dp_fgr.mkv")
    cx = int(round(gx * 1280 - 405 / 2)); cx = max(0, min(1280 - 405, cx))
    terms = [f"{p - 1}*(min(max((t-{zs})/0.4,0),1)-min(max((t-{ze - 0.2})/0.2,0),1))" for (zs, ze, p) in brief["zoom"]]
    z = ("1+" + "+".join(terms)).replace("(t-", "((on/30)-")
    if not (reuse and os.path.exists(base)):
        print("1/3 basis...", flush=True)
        vf = (f"crop=405:720:{cx}:0,scale=1440:2560:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.3':d=1:s={W}x{H}:fps={FPS},"
              f"eq=contrast=1.05:saturation=1.03,colorbalance=rm=0.03:bm=-0.03,noise=alls=6:allf=t,format=yuv420p")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", str(full), "-i", src, "-an", "-vf", vf,
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-r", str(FPS), base], check=True)
    if not (reuse and os.path.exists(matte) and os.path.exists(fgrp)):
        try:
            import onnxruntime  # noqa
        except ImportError as e:
            sys.exit("Depth butuh onnxruntime (%s). Termux: pkg install tur-repo && pkg install python-onnxruntime, atau render Depth di komputer." % e)
        print("2/3 matte orang...", flush=True); gd.make_matte(base, matte, fgrp)
    print("3/3 susun...", flush=True)

    # --- caption nyata ---
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(full), "-i", src, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    allw = ec.load_words(brief["kata_json"], brief["proper"])
    words = [dict(w, start=w["start"] - ss, end=w["end"] - ss) for w in allw if w["start"] >= ss - 0.05 and w["start"] < ss + full]
    words = ec.snap_starts(words, audio)
    groups, cur = [], []
    for i, w in enumerate(words):
        if cur and gc.POP_M(24).getlength(" ".join(ec.disp(x["word"], brief["proper"]) for x in cur + [w])) > 500:
            groups.append(cur); cur = []
        cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None; t = w["word"]
        if (len(cur) >= brief["maks_kata_caption"] or t[-1] in ".?!" or (t[-1] in ",;:" and len(cur) >= 2)
                or (nxt and nxt["start"] - w["end"] > 0.35) or nxt is None):
            groups.append(cur); cur = []

    E = []
    def add(grp, name, img, s, e, slide=0, x="0", fade=0.14):
        e = min(e, dur)
        if s < e - 0.05: E.append(dict(grp=grp, name=name, png=save(img, name + ".png"), s=s, e=e, slide=slide, x=x, fade=fade))
    drift = lambda s, v: f"-{(1500 - W) // 2}-{v}*(t-{s})"
    for c in ek.caption_layers(groups, brief["kata_kunci"], brief["proper"], [], dur):
        add("front", c["name"], c["img"], c["s"], c["e"], 12, fade=0.1)
    for i, sg in enumerate(brief["segmen"]):
        s, e = sg["s"], sg["e"]
        if s >= dur: continue
        if sg["bg"] == "hijau": add("bg", f"s{i}_bg", gd.solid_bg(GREEN), s, e, fade=0.1)
        elif sg["bg"] == "krem": add("bg", f"s{i}_bg", gd.solid_bg(CREAM, dark=False), s, e, fade=0.1)
        for j, g in enumerate(sg.get("raksasa", [])):
            add("behind", f"s{i}_g{j}", gd.giant_text(g["teks"], g["y"], fit(g["teks"], g["size"], g.get("lebar", 780), gd.POP_B), COL[g["warna"]], g.get("alpha", 110), g.get("outline", True)),
                s + g.get("t", 0), e, x=drift(s + g.get("t", 0), g.get("v", 12)), fade=0.18)
        if sg.get("label"): add("front", f"s{i}_lab", gd.small_label(sg["label"], 100, COL[sg.get("label_warna", "kuning")]), s + 0.1, e, 10)
        for j, b in enumerate(sg.get("besar", [])):
            size = fit(b["teks"], b.get("size", 130), 640, gd.LORA)
            add("front", f"s{i}_b{j}", gd.big_number(b["teks"], b.get("y", 135), COL[b["warna"]], size), s + b["t"], e, 34)
        for j, c in enumerate(sg.get("chip", [])):
            add("front", f"s{i}_c{j}", gd.chip_white(c[0], c[1]), s + c[2], e, 22)
        if sg.get("tag"): add("front", f"s{i}_tag", gd.tag(sg["tag"], 52, 112 + 110), s + 0.4, e, 12)
    bar = save(gd.bar_png(), "dbar2.png"); badge = save(gd.badge_png(), "dbadge2.png")

    inputs = ["-i", base, "-i", fgrp, "-i", matte]
    f = ["[0:v]format=yuv420p[base]", "[1:v]format=rgba[pb]", "[2:v]format=gray[mm]", "[pb][mm]alphamerge[person]"]
    idx = 3; prev = "base"
    def put(e):
        nonlocal idx, prev
        inputs.extend(["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", e["png"]])
        s, en = e["s"], e["e"]; fi = min(e["fade"], (en - s) / 3)
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={s}:d={fi}:alpha=1,fade=t=out:st={en - fi}:d={fi}:alpha=1[l{idx}]")
        ye = f"{e['slide']}*(1-min(max((t-{s})/0.28,0),1))" if e["slide"] else "0"
        f.append(f"[{prev}][l{idx}]overlay=x='{e['x']}':y='{ye}':enable='between(t,{s},{en})'[v{idx}]")
        prev = f"v{idx}"; idx += 1
    for grp in ("bg", "behind"):
        for e in E:
            if e["grp"] == grp: put(e)
    f.append(f"[{prev}][person]overlay=x=0:y=0:shortest=1[vp]"); prev = "vp"
    for e in E:
        if e["grp"] == "front": put(e)
    inputs.extend(["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", bar])
    f.append(f"[{prev}][{idx}:v]overlay=x='-{W}+{W}*t/{dur}':y=0[vbar]"); prev = "vbar"; idx += 1
    if penutup:
        f.append(f"[{prev}]format=yuv420p[vout]")
    else:
        inputs.extend(["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", badge])
        bs = dur - 2
        f.append(f"[{idx}:v]format=rgba,fade=t=in:st={bs}:d=0.25:alpha=1[bd]"); idx += 1
        f.append(f"[{prev}][bd]overlay=x='{W}*t/{dur}-w-4':y=16:enable='gte(t,{bs})',format=yuv420p[vout]")
    fgp = os.path.join(TMP, "graph_dp_engine.txt"); open(fgp, "w").write(";\n".join(f))
    inputs += ["-ss", str(ss), "-t", str(dur), "-i", src]
    aidx = idx if penutup else idx
    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", src, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\}", m[m.rfind("{"):]).group(0))
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", open(fgp).read(), "-map", "[vout]", "-map", f"{aidx}:a:0", "-af", af,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", ("16" if penutup else crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), out]
    subprocess.run(cmd, check=True)
    if penutup:
        op = os.path.join(TMP, "outro_d.mp4"); ec.render_outro(op, penutup, theme=theme)
        ec.gabung_outro(out, op, dur, penutup.get("durasi", 2.0), final_out, crf); out = final_out
    if brief.get("musik") and "--tanpa-musik" not in sys.argv and "--outro-saja" not in sys.argv:
        import musik; musik.terapkan(out, brief["musik"], brief.get("musik_mulai", 0.0)); print("Musik + ducking dipasang:", brief["musik"])
    print("Selesai:", out)


if __name__ == "__main__":
    main()
