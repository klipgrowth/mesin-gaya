#!/usr/bin/env python3
"""Mixer musik latar + ducking (sidechaincompress). Dipakai otomatis oleh engine_* bila brief punya "musik".
Pakai langsung: python3 musik.py video.mp4 aset/musik/musik1.mp3 [mulai_detik] [out.mp4]
Musik: dinormalkan -24 LUFS (suara -14 LUFS), turun otomatis saat ada suara, fade-in 0,6 dtk, fade-out 1,2 dtk."""
import os, sys, subprocess, shutil, tempfile

def terapkan(video, musik, mulai=0.0, out=None, lufs=-24, ducking_db=8):
    if not os.path.exists(musik):
        print("PERINGATAN: file musik tidak ada, dilewati:", musik); return video
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                               capture_output=True, text=True, check=True).stdout)
    tmp = out or tempfile.mktemp(suffix=".mp4", dir=os.path.dirname(os.path.abspath(video)))
    fc = (f"[0:a]asplit=2[v1][v2];"
          f"[1:a]atrim=0:{dur},asetpts=PTS-STARTPTS,loudnorm=I={lufs}:TP=-3:LRA=7,"
          f"afade=t=in:st=0:d=0.6,afade=t=out:st={dur - 1.2}:d=1.2,aformat=sample_rates=44100:channel_layouts=stereo[m];"
          f"[v2]aformat=channel_layouts=stereo[sc];"
          f"[m][sc]sidechaincompress=threshold=0.03:ratio=2.5:attack=15:release=450:makeup=1[md2];"
          f"[v1]aformat=channel_layouts=stereo[vo];[vo][md2]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-13.4:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-ss", str(mulai), "-i", musik, "-filter_complex", fc,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), tmp], check=True)
    if out is None: shutil.move(tmp, video)
    return out or video

if __name__ == "__main__":
    v, m = sys.argv[1], sys.argv[2]
    terapkan(v, m, float(sys.argv[3]) if len(sys.argv) > 3 else 0.0, sys.argv[4] if len(sys.argv) > 4 else None)
    print("Selesai musik")
