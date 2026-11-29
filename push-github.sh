#!/usr/bin/env bash
# Hubungkan folder ini ke GitHub dan dorong semua file.
# Pakai: bash push-github.sh https://github.com/USERNAME/mesin-gaya.git
# Syarat: repo kosong sudah dibuat di github.com (tanpa README). Saat diminta password, tempel PERSONAL ACCESS TOKEN
# (GitHub > Settings > Developer settings > Personal access tokens > izin "repo"), bukan password akun.
# Alternatif: pkg install gh && gh auth login, lalu jalankan skrip ini lagi.
set -e
cd "$(dirname "$0")"
URL="${1:-}"
if [ -z "$URL" ]; then read -r -p "URL repo GitHub (https://github.com/USER/REPO.git): " URL; fi
[ -n "$URL" ] || { echo "URL kosong"; exit 2; }
[ -d .git ] || git init -q
if [ -z "$(git config user.name || true)" ]; then read -r -p "Nama untuk git: " N; git config user.name "$N"; fi
if [ -z "$(git config user.email || true)" ]; then read -r -p "Email untuk git: " E; git config user.email "$E"; fi
git add -A
if ! git diff --cached --quiet; then git commit -q -m "${MSG:-Perbarui mesin gaya}"; fi
git branch -M main
if git remote get-url origin >/dev/null 2>&1; then git remote set-url origin "$URL"; else git remote add origin "$URL"; fi
git push -u origin main
echo "Selesai. Cek: ${URL%.git}"
