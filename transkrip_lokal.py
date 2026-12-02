#!/usr/bin/env python3
"""Transkrip lokal (tanpa Colab): video/audio -> kata.json + sub.srt, format sama dengan notebook Colab.
Pakai:  python transkrip_lokal.py <video> [awalan_keluaran] [--model small|medium|large-v3] [--bahasa id]
Contoh: python transkrip_lokal.py "bahan\\klip1.mp4" bahan\\klip1
        -> bahan\\klip1-kata.json dan bahan\\klip1-sub.srt
Pasang sekali:  pip install faster-whisper
Model diunduh otomatis saat pertama dipakai. Tanpa GPU NVIDIA berjalan di CPU (lebih lambat)."""
import argparse, json, os, sys

def bersihkan(kata):
    """Kata dari Whisper -> list {start,end,word}: spasi dibuang, waktu naik monoton, end >= start."""
    out, prev_end = [], 0.0
    for w in kata:
        teks = (w["word"] or "").strip()
        if not teks: continue
        s = max(float(w["start"]), 0.0); e = max(float(w["end"]), s)
        out.append({"start": round(s, 2), "end": round(e, 2), "word": teks}); prev_end = e
    return out

def fmt(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def kelompok(kata, maks=5, jeda=0.6):
    """Maks 5 kata per tampilan; potong juga di akhir kalimat atau jeda panjang."""
    grup, cur = [], []
    for i, w in enumerate(kata):
        if cur and (len(cur) >= maks or w["start"] - cur[-1]["end"] > jeda): grup.append(cur); cur = []
        cur.append(w)
        if w["word"][-1:] in ".?!": grup.append(cur); cur = []
    if cur: grup.append(cur)
    return grup

def srt(kata):
    baris = []
    for i, g in enumerate(kelompok(kata), 1):
        kal = " ".join(w["word"] for w in g)
        if len(kal) > 34 and len(g) >= 4:   # dua baris bila panjang
            k = len(g) // 2 + len(g) % 2; kal = " ".join(w["word"] for w in g[:k]) + "\n" + " ".join(w["word"] for w in g[k:])
        baris.append(f"{i}\n{fmt(g[0]['start'])} --> {fmt(g[-1]['end'])}\n{kal}\n")
    return "\n".join(baris)

def tulis(kata, awalan):
    with open(awalan + "-kata.json", "w", encoding="utf-8") as f: json.dump(kata, f, ensure_ascii=False)
    with open(awalan + "-sub.srt", "w", encoding="utf-8") as f: f.write(srt(kata))

def periksa(kata, durasi=None):
    m = []
    if not kata: return ["kata.json kosong: tidak ada ucapan terdeteksi"]
    if any(b["start"] < a["start"] for a, b in zip(kata, kata[1:])): m.append("waktu tidak naik monoton")
    if durasi and durasi - kata[-1]["end"] > 3: m.append(f"transkrip berakhir {kata[-1]['end']:.1f} dtk, video {durasi:.1f} dtk")
    return m

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("awalan", nargs="?")
    ap.add_argument("--model", default="medium"); ap.add_argument("--bahasa", default="id")
    a = ap.parse_args()
    if not os.path.exists(a.video): print("Berkas tidak ditemukan:", a.video); sys.exit(1)
    awalan = a.awalan or os.path.splitext(a.video)[0]
    try: from faster_whisper import WhisperModel
    except ImportError: print("Pasang dulu:  pip install faster-whisper"); sys.exit(1)
    print(f"Memuat model {a.model} (pertama kali mengunduh)...", flush=True)
    model = WhisperModel(a.model, device="auto", compute_type="int8")   # int8 aman di CPU; GPU otomatis dipakai bila ada
    print("Mentranskrip...", flush=True)
    # Audio didekode dengan ffmpeg, bukan PyAV bawaan faster-whisper (versi PyAV baru menolak argumen
    # metadata_errors: "TypeError: open() got an unexpected keyword argument").
    import subprocess, numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.float32)
    segs, info = model.transcribe(audio, language=a.bahasa, word_timestamps=True, beam_size=5,
                                  condition_on_previous_text=False)
    mentah = [{"start": w.start, "end": w.end, "word": w.word} for s in segs for w in (s.words or [])]
    kata = bersihkan(mentah); tulis(kata, awalan)
    for m in periksa(kata, info.duration): print("PERIKSA:", m)
    print(f"Selesai: {len(kata)} kata, durasi {info.duration:.1f} dtk\n  {awalan}-kata.json\n  {awalan}-sub.srt")

if __name__ == "__main__": main()
