#!/usr/bin/env python3
"""Menyambung kartu judul (video tanpa suara, mis. dari Remotion) ke depan klip hasil mesin gaya.
Audio 0..durasi kartu diisi senyap KONTINU (bukan celah), sehingga timer pemutar (galeri, TikTok, IG, Facebook)
mulai dari detik 0 dan tidak loncat ke detik kartu selesai.
Pakai: python3 sambung_kartu.py kartu.mp4 klip.mp4 hasil.mp4 [crf]
Catatan: render klip Noir TANPA kunci "judul" di brief (tanpa kartu bawaan), lalu sambung dengan kartu ini."""
import json, subprocess, sys

def probe(p, sel):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", "stream=sample_rate,duration",
                        "-of", "json", p], capture_output=True, text=True)
    s = (json.loads(r.stdout).get("streams") or [{}])[0]
    return s

def main():
    if len(sys.argv) < 4: print(__doc__); sys.exit(1)
    kartu, klip, out = sys.argv[1:4]; crf = sys.argv[4] if len(sys.argv) > 4 else "19"
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", kartu],
                             capture_output=True, text=True).stdout.strip())
    a = probe(klip, "a:0")
    if not a.get("sample_rate"): print("Klip tidak punya audio."); sys.exit(1)
    sr = int(a["sample_rate"])
    fc = (f"[0:v]fps=30,scale=720:1280,setsar=1,format=yuv420p[a];[1:v]fps=30,scale=720:1280,setsar=1,format=yuv420p[b];"
          f"[a][b]concat=n=2:v=1:a=0[v];"
          f"[2:a]aformat=sample_rates={sr}:channel_layouts=stereo[s];[1:a]aformat=sample_rates={sr}:channel_layouts=stereo[m];"
          f"[s][m]concat=n=2:v=0:a=1[ao];[ao]aresample=async=1:first_pts=0[aout]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", kartu, "-i", klip, "-f", "lavfi", "-t", f"{d:.3f}",
           "-i", f"anullsrc=r={sr}:cl=stereo", "-filter_complex", fc, "-map", "[v]", "-map", "[aout]",
           "-c:v", "libx264", "-crf", crf, "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr); sys.exit(1)
    # periksa celah audio: selisih pts paket tidak boleh > 0,05 dtk
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "packet=pts_time", "-of", "csv=p=0", out],
                       capture_output=True, text=True).stdout.split()
    t = [float(x.strip(",")) for x in p if x.strip(",")]; gap = max((b - a for a, b in zip(t, t[1:])), default=0)
    print(f"selesai: {out} | audio pts pertama {t[0]:.3f}, selisih maks {gap:.3f} dtk", "OK" if gap <= 0.05 else "ADA CELAH")
    sys.exit(0 if gap <= 0.05 else 1)
main()
