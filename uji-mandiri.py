#!/usr/bin/env python3
"""Uji mandiri mesin gaya. Membuat video sintetis lalu merender 7 gaya (5 dtk + penutup) dan mengecek hasilnya.
Pakai: python3 uji-mandiri.py [clean kinetic editorial depth midnight cutaway noir musik]   (tanpa argumen = semua)"""
import os, sys, json, shutil, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
os.makedirs("tmp", exist_ok=True); os.makedirs("hasil", exist_ok=True); os.makedirs("tests", exist_ok=True)
rows = []
def cat(nama, status, info=""): rows.append((nama, status, info)); print(f"  [{status}] {nama} {info}", flush=True)
def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, **kw)

print("== Pemeriksaan lingkungan ==")
v = sys.version_info; cat("python", "OK" if v >= (3, 8) else "GAGAL", f"{v.major}.{v.minor}")
for mod in ("numpy", "PIL"):
    try: __import__(mod); cat(f"modul {mod}", "OK")
    except ImportError: cat(f"modul {mod}", "GAGAL", "pasang: pkg install python-numpy python-pillow")
depth_ok = True
for mod in ("onnxruntime",):
    try: __import__(mod); cat(f"modul {mod} (Depth)", "OK")
    except ImportError: depth_ok = False; cat(f"modul {mod} (Depth)", "DILEWATI", "hanya perlu untuk gaya Depth")
if not shutil.which("ffmpeg"): cat("ffmpeg", "GAGAL", "pasang: pkg install ffmpeg"); sys.exit(1)
enc = run(["ffmpeg", "-hide_banner", "-encoders"]).stdout; flt = run(["ffmpeg", "-hide_banner", "-filters"]).stdout
cat("encoder libx264", "OK" if "libx264" in enc else "GAGAL"); cat("encoder aac", "OK" if " aac " in enc else "GAGAL")
need = ["zoompan", "loudnorm", "sidechaincompress", "xfade", "alphamerge", "colorbalance", "noise", "overlay", "scale", "fade", "apad", "amix", "afade"]
miss = [f for f in need if f" {f} " not in flt]
cat("filter ffmpeg", "OK" if not miss else "GAGAL", ("kurang: " + ", ".join(miss)) if miss else f"{len(need)} filter ada")
aset = ["Poppins-Bold.ttf", "Poppins-Medium.ttf", "Lora-Italic-500.ttf", "Lora-600.ttf", "DejaVuSansMono.ttf"]
lost = [a for a in aset if not os.path.exists("aset/" + a)]
nobj = len([f for f in os.listdir("aset/objek") if f.endswith(".png")]) if os.path.isdir("aset/objek") else 0
cat("font dan objek", "OK" if not lost and nobj >= 16 else "GAGAL", f"{nobj} objek" + (f", font hilang: {lost}" if lost else ""))
if any(r[1] == "GAGAL" for r in rows): print("\nAda pemeriksaan GAGAL, perbaiki dulu."); sys.exit(1)

want = [a for a in sys.argv[1:]] or ["clean", "kinetic", "editorial", "depth", "midnight", "cutaway", "noir", "musik"]
print("\n== Video sintetis ==")
if not os.path.exists("tests/sintetis.mp4"):
    r = run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30:duration=24",
             "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=44100:duration=24",
             "-af", "volume='0.3+0.2*sin(2*PI*t)':eval=frame", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "tests/sintetis.mp4"])
    if r.returncode: print(r.stderr); sys.exit(1)
cat("video sintetis", "OK", "24 dtk 1280x720")

def probe(p):
    r = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height", "-show_entries", "format=duration", "-of", "json", p])
    j = json.loads(r.stdout); vs = [s for s in j["streams"] if s["codec_type"] == "video"]; au = [s for s in j["streams"] if s["codec_type"] == "audio"]
    return float(j["format"]["duration"]), vs[0]["width"], vs[0]["height"], bool(au)

print("\n== Render 7 gaya (5 dtk + penutup 2 dtk) ==")
for g in ("clean", "kinetic", "editorial", "depth", "midnight", "cutaway", "noir"):
    if g not in want: continue
    if g == "depth" and not depth_ok: cat("gaya depth", "DILEWATI", "onnxruntime tidak ada"); continue
    src = {"clean": "briefs/clean-contoh.json"}.get(g, f"briefs/{g}-contoh.json")
    b = json.load(open(src, encoding="utf-8"))
    b["klip"]["src"] = "tests/sintetis.mp4"; b["klip"]["durasi"] = 5.0; b["musik"] = ""
    tb = f"tmp/uji-{g}.json"; json.dump(b, open(tb, "w", encoding="utf-8"), ensure_ascii=False)
    out = f"hasil/uji-{g}.mp4"; t0 = time.time()
    r = run([sys.executable, f"engine_{g}.py", tb, out, "26", "--dur", "5"])
    if r.returncode or not os.path.exists(out):
        err = (r.stderr or r.stdout); err = err.split("Traceback")[0].strip() or err[-400:]
        cat(f"gaya {g}", "GAGAL", err[:600].replace("\n", " | ")); continue
    d, w, h, au = probe(out)
    pra = float((b.get("judul") or {}).get("pra", 0.0))   # kartu judul pra-gulir menambah durasi
    ok = (w, h) == (720, 1280) and au and 6.5 + pra <= d <= 7.3 + pra
    cat(f"gaya {g}", "OK" if ok else "GAGAL", f"{w}x{h}, {d:.1f} dtk, audio={'ya' if au else 'tidak'}, {time.time() - t0:.0f} dtk render")

if "musik" in want and os.path.exists("hasil/uji-clean.mp4"):
    print("\n== Musik + ducking ==")
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=330:sample_rate=44100:duration=20", "tests/nada.wav"])
    import musik
    try:
        musik.terapkan("hasil/uji-clean.mp4", "tests/nada.wav", 0.0, "hasil/uji-musik.mp4")
        d, w, h, au = probe("hasil/uji-musik.mp4"); cat("musik + ducking", "OK" if au and (w, h) == (720, 1280) else "GAGAL", f"{d:.1f} dtk")
    except Exception as e: cat("musik + ducking", "GAGAL", str(e)[-300:])

print("\n== Ringkasan ==")
for n, s, i in rows: print(f"  {s:9s} {n}")
bad = [r for r in rows if r[1] == "GAGAL"]
print("\nSIAP PAKAI" if not bad else f"\n{len(bad)} GAGAL: kirim keluaran ini ke Claude")
sys.exit(1 if bad else 0)
