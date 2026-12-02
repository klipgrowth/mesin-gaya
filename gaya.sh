#!/usr/bin/env bash
# Peluncur: bash gaya.sh <clean|kinetic|editorial|depth|midnight|cutaway|noir> brief.json hasil/out.mp4 [crf] [opsi...]
# Opsi: --dur N (tes N detik) | --tanpa-outro | --outro-saja | --tanpa-musik | --reuse (Depth)
# Contoh tes : bash gaya.sh clean briefs/clean-contoh.json hasil/tes.mp4 26 --dur 10 --tanpa-outro
# Contoh final: bash gaya.sh clean briefs/clean-contoh.json hasil/final.mp4 19
set -e
cd "$(dirname "$0")"
G="${1:?gaya: clean | kinetic | editorial | depth | midnight | cutaway | noir}"; shift
case "$G" in clean|kinetic|editorial|depth|midnight|cutaway|noir) ;; *) echo "Gaya tidak dikenal: $G"; exit 2;; esac
[ -f "${1:-}" ] || { echo "File brief tidak ditemukan: ${1:-}"; exit 2; }
exec python3 "engine_$G.py" "$@"
