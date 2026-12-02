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
