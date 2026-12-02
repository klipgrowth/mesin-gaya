# Kunci brief Noir

Brief JSON satu per klip. Salin dari `briefs/noir-contoh.json`, lalu isi:

| Kunci | Isi |
|---|---|
| `klip` | `src`, `mulai`, `durasi`, `geser_x`, `geser_x_split`, `geser_x_kf`, `geser_x_halus` |
| `kata_json`, `kata_kunci`, `proper` | Transkrip kata-per-kata dari Colab; kata yang diwarnai aksen; nama yang ejaannya dijaga |
| `kata_mode`, `font_subtitle`, `tebal`, `maks_kata_caption` | `"mesin-ketik"`, `"poppins"`, tebal huruf, maksimal kata per tampilan |
| `tema`, `tampilan`, `gradasi` | `tema` terang/gelap/auto; `tampilan` gelap/asli/terang menang atas `tema`; `gradasi` string filter ffmpeg untuk menimpa |
| `logo` | `src`, `crop`, `w`, `x`, `y`, `radius`, `di_kartu` (false = tidak di kartu judul) |
| `judul` | `teks[]`, `s`, `e`, `aksen[]`, `pra`, `awal`, `laju`, `latar` ("putih"), `cincin` ("putih") |
| `bab` | `[{s, e, label, aktif, total}]` |
| `lebar`, `split`, `tangga`, `istilah` | Shot lebar atas-bawah, layar terbagi, diagram tangga, istilah |
| `zoom` | `[[mulai, akhir, persen], ...]` |
| `penutup` | `durasi`, `handle`, `cta` |
| `musik`, `musik_mulai` | Berkas musik (kosong = tanpa musik) dan detik mulai |

Perintah: `python3 engine_noir.py brief.json hasil/out.mp4 [crf] [--dur N] [--tanpa-outro] [--outro-saja] [--tanpa-musik]` (PowerShell tidak punya `bash gaya.sh`, pakai perintah python).

## Kunci tambahan (campaign UGC, mis. Growlab Beyond The Podcast)

| Kunci | Isi |
|---|---|
| `headline` | `[{s, e, teks[], aksen[], tag, ukuran, warna, mentok, pad_bawah, pad_atas, gradasi, opasitas, jarak_sub, radius, y_bawah}]`. Kotak headline di atas klip yang berjalan (tanpa kartu senyap). `mentok: true` = pita penuh di bawah layar dengan gradasi smootherstep setinggi `gradasi` px di atasnya; `opasitas` 0..1; `warna` "hitam" (teks putih) atau "putih" (teks tinta); `tag` = nama pembicara, tampil "- NAMA -" oranye di bawah tengah. Tanpa `mentok`: persegi bersudut `radius` dengan tepi bawah di `y_bawah` (default 1024). Subtitle otomatis naik ke atas headline (`jarak_sub`). |
| `bab_gaya` | `"pil"` (pil oranye, teks tinta) atau `"pil-putih"` (pil putih, teks oranye) untuk label branding campaign; tanpa garis progres. |
| `kapital`, `kontur`, `warna_kunci`, `lebar_kata` | Subtitle per kata: huruf kapital; `kontur: false` = tanpa kontur hitam (bayangan lembut); warna kata kunci `[r,g,b]` (oranye `[255,122,0]`); kata yang lebih lebar dari `lebar_kata` px (default 560) otomatis mengecil. |
| `zoom` potong keras | `[mulai, akhir, persen, bias_y, 1]`: zoom langsung (tanpa ramp) per shot, `bias_y` 0 atas..1 bawah untuk menaikkan wajah yang terlalu rendah. Rentang tidak boleh tumpang tindih. |
| `klip.geser_x_kf` + `geser_x_halus` | Untuk mengikuti pembicara yang bergerak tetapi tetap potong keras di pergantian shot, pasang dua titik berjarak 0,01 dtk di tiap pergantian. |
| `penutup.tema` | `"terang"` / `"gelap"` menimpa tema klip untuk penutup. CTA panjang otomatis dua baris di kolom ketik. `penutup.durasi` 4 dtk untuk CTA wajib "4 detik terakhir". |

Klip sumber vertikal (1080x1920) dari platform campaign: potong dulu area videonya ke kanvas 1280x720 yang dibaca mesin, mis. area 4:5 `crop=1080:1350:0:150,scale=576:720,pad=1280:720:352:0`; geser_x lalu dibatasi 0,433..0,567 tanpa zoom.
Contoh: `briefs/noir-campaign-contoh.json`.
