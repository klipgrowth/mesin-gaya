# Mesin Gaya: "1% Lebih Baik Setiap Hari"

Mesin editing video 9:16 (720x1280, 30 fps) dengan 7 gaya: **Clean**, **Kinetic**, **Editorial**, **Depth**, **Midnight**, **Cutaway**, **Noir**.
Semua berbasis Python + Pillow + ffmpeg. Aturan desain lengkap ada di `docs/brand-kit-v1.5.md`.

## Pasang di Termux
```
pkg install -y git
git clone https://github.com/USERNAME/mesin-gaya.git
cd mesin-gaya
bash install-termux.sh
```
`install-termux.sh` memasang paket, mencoba memasang pustaka Depth, lalu menjalankan **uji mandiri** (`uji-mandiri.py`).
Bila di akhir muncul `SIAP PAKAI`, mesin siap. Uji bisa diulang kapan saja: `python3 uji-mandiri.py` (atau `python3 uji-mandiri.py clean`).

Gaya **Depth** butuh `onnxruntime` (di Termux: `pkg install tur-repo && pkg install python-onnxruntime`; `install-termux.sh` sudah mencobanya). Tanpa itu, uji Depth ditandai DILEWATI dan tiga gaya lain tetap bisa dipakai.

## Alur membuat video
1. Taruh klip di `bahan/` (mis. `bahan/klip1.mp4`).
2. Buat transkrip kata-per-kata (Whisper, mis. di Google Colab) dan simpan sebagai `bahan/kata.json`.
3. Salin brief contoh di `briefs/` jadi `briefs/video1.json`, lalu ubah `klip`, `kata_json`, `penutup` (handle, CTA) dan daftar elemen.
   Isi template ada di `template/` (7 gaya + 7 campaign).
4. Tes 10 detik, lalu render penuh:
```
bash gaya.sh clean briefs/video1.json hasil/tes.mp4 26 --dur 10 --tanpa-outro
bash gaya.sh clean briefs/video1.json hasil/final.mp4 19
```
Gaya: `clean`, `kinetic`, `editorial`, `depth`, `midnight`, `cutaway`, `noir`. Opsi: `--dur N`, `--tanpa-outro`, `--outro-saja`, `--tanpa-musik`, `--reuse` (Depth, memakai ulang matte).

Musik latar (opsional): taruh file di `aset/musik/` dan isi `"musik": "aset/musik/nama.mp3"` di brief. Ducking otomatis (musik turun saat ada suara).
File musik tidak ikut di GitHub (lihat `.gitignore`), begitu juga video di `bahan/` dan hasil di `hasil/`.

## Isi folder
| Berkas | Fungsi |
|---|---|
| `engine_*.py` | mesin tiap gaya, dijalankan dari brief JSON |
| `gaya_*.py`, `icons_clean.py` | elemen visual dan ikon tiap gaya |
| `musik.py` | campur musik + ducking |
| `potong_latar.py` | potong latar objek jadi PNG transparan |
| `aset/` | font, 16 objek transparan, model matte (Depth) |
| `briefs/` | brief contoh per gaya |
| `template/` | template isian brief (biasa dan campaign) |
| `uji-mandiri.py` | pemeriksaan lingkungan + render uji 7 gaya |

## Perbarui ke GitHub
```
bash push-github.sh https://github.com/USERNAME/mesin-gaya.git
```
Saat diminta password, tempel *personal access token* (izin `repo`), bukan password akun.

## Dipakai dari Claude (tanpa unggah ulang)
Repo ini dibaca langsung oleh skill `klip-growth-editor`. Di sesi baru cukup kirim klip + transkrip + nama gaya; Claude mengambil repo ini lewat koneksi GitHub, merender, lalu mengirim hasilnya. Lihat `CLAUDE.md` untuk aturan kerja di repo ini. Setiap push menjalankan uji mandiri otomatis (`.github/workflows/uji.yml`).
