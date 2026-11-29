# Aturan kerja Claude di repo ini (mesin-gaya, akun @klip.growth)

Repo ini adalah mesin render video. Aturan desain ada di `docs/brand-kit-v1.4.md` dan di skill `klip-growth-editor`; jika berbeda, kit di repo ini yang menang.

## Memulai sesi
1. Ambil repo ini lewat koneksi GitHub (add_repo, lalu clone sesuai petunjuknya) bila belum ada di sesi.
2. Jalankan `python3 uji-mandiri.py clean` untuk memastikan ffmpeg dan font berfungsi; Depth butuh onnxruntime (opsional).
3. Klip, kata.json, dan aset baru dari user ditaruh di `bahan/` dan `aset/` (tidak di-commit bila besar; lihat .gitignore).

## Membuat video
Ikuti alur skill: brief JSON di `briefs/` -> tes 10 dtk (`bash gaya.sh <gaya> briefs/x.json hasil/tes.mp4 26 --dur 10`) -> setuju user -> render penuh crf 19. Kirim hasil ke user dengan file-send; jangan commit video/hasil.

## Mengubah repo
- Jangan commit, push, atau ubah kit/template sebelum user meminta.
- Perubahan kode: kerjakan di branch `perubahan/<ringkas>`, jalankan `python3 uji-mandiri.py`, baru buka PR atau merge sesuai perintah user.
- Gaya baru: tambahkan `gaya_<nama>.py`, `engine_<nama>.py`, `briefs/<nama>-contoh.json`, template (gaya dan campaign), daftar di `gaya.sh` dan `uji-mandiri.py`, bagian di kit (versi naik), README.
- Jangan commit file musik berhak cipta tidak jelas, token, atau klip mentah.
