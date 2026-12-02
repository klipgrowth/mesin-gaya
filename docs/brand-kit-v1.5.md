# BRAND KIT v1.5: "1% Lebih Baik Setiap Hari"

Satu sistem editing dengan 7 GAYA yang sudah dibangun dan dites (Clean, Kinetic, Editorial, Depth, Midnight, Cutaway, Noir).
Isi campaign mengikuti niche, gaya editing mengikuti pilihan GAYA di BRIEF.
Cara pakai: tempel file ini di awal chat Claude, lalu isi BRIEF di bagian 9.
Menggantikan v1, v1.1, v1.2, v1.3, v1.4. Semua nilai di bawah diambil dari skrip yang sudah dirender dan disetujui.
Baru di v1.5: gaya NOIR (bagian 6D), tema terang/gelap otomatis, penutup dan kartu judul mengikuti warna video.
Pembaruan v1.5 (Des 2026, klip podcast 1-7): kartu judul 2 dtk tanpa suara (pra-gulir) dengan audio tanpa celah, posisi wajah per shot (kf, halus), layout atas-bawah dengan fade dan subtitle di batas tengah (satu atau beberapa entri), penutup Midnight putih, pembersihan sumber (delogo), aturan render tidak paralel (bagian 6D).
Baru di v1.4: gaya MIDNIGHT dan CUTAWAY (bagian 6B dan 6C), musik + ducking sudah jalan (bagian 7), kompatibel ffmpeg 9 / Termux.
Baru di v1.3: mesin berbasis BRIEF JSON untuk keempat gaya (bagian 9B), caption dari transkrip nyata, penutup 2 dtk beranimasi, objek Editorial baru.

---

## 1. PROMPT PEMBUKA (tempel bersama file ini)

Kamu editor video akun "1% Lebih Baik Setiap Hari". Pakai BRAND KIT ini persis, jangan menambah gaya sendiri.
Pilih gaya sesuai baris GAYA di BRIEF. Skrip gaya (gaya_*.py), mesin (engine_*.py) dan aset sudah ada di paket; jangan menulis ulang dari nol.
Untuk video baru: isi brief_<gaya>.json (bagian 9B), jalankan mesinnya, jangan mengubah kode mesin kecuali diminta.
Transkrip kata-per-kata dibuat di Google Colab (Whisper, word_timestamps) dan dikirim balik sebagai JSON/SRT.
Elemen [FFMPEG] dibuat dengan ffmpeg saja, [PY] dengan Python + Pillow, [ASET] butuh file di aset/, [MATTE] butuh model matte.
Kalau ada elemen yang tidak bisa dibuat, bilang dulu, jangan diganti diam-diam.
Selalu render tes 10 detik (resolusi kecil, crf 26) dulu, baru render penuh setelah aku setuju.
Caption dan teks di tes harus dari SRT/BRIEF asli, bukan dummy.

---

## 2. ATURAN UMUM (berlaku di semua gaya)

| Hal | Nilai |
|---|---|
| Ukuran | 720x1280, 30 fps, H.264 yuv420p |
| Klip landscape | crop 405x720 dari 1280x720 (GESER_X = pusat potongan, 0 kiri, 1 kanan), diperbesar ke 1440x2560 lalu zoompan ke 720x1280 |
| Grade | eq contrast 1,05, saturation 1,03; colorbalance rm=0.03 bm=-0.03; noise alls=6 allf=t |
| Area aman | atas 8% (102 px), bawah 20% (di bawah y=1024), kanan 15% (x < 612). Teks penting jangan masuk zona |
| Caption | sepertiga bawah, tinggi 66-72% dari atas (y 845-920), tengah, maks 2 baris, maks 5 kata per tampilan |
| Progress bar | 10 px di tepi atas (+2 px garis tinta di bawahnya untuk gaya berlatar terang), mengisi kiri ke kanan sepanjang video. Warna = aksen gaya |
| Badge "+1%" | pil 96x40 di ujung bar, muncul di 2 detik terakhir |
| Animasi masuk | elemen fade 0,12-0,2 dtk + geser naik 10-40 px selama 0,22-0,3 dtk, bertahap per elemen (selang 0,25-0,4 dtk) |
| Audio | loudnorm dua tahap, target -14 LUFS, puncak maks -1 dB (hasil tes: -14,6 LUFS, puncak -1,2 dB) |
| Hook (0-5 dtk) | 0-2 dtk kalimat pembuka + kata kunci, 2-4 dtk punch-in 110-120%, 4-5 dtk pergantian visual (slide/kartu). Tanpa intro kosong/logo |
| Ritme | tampilan ganti tiap 1,6-3,5 dtk (tergantung gaya), tidak ada tampilan sama lebih dari 5 dtk |
| Teks aksen di atas warna | teks gelap di atas aksen terang (lemon, kuning), putih di atas biru/hijau/navy tua |

### Font (taruh di aset/)
| Peran | Font | Catatan |
|---|---|---|
| Judul, caption, kata kunci | Poppins Bold | ExtraBold tidak tersedia di lingkungan build, Bold dipakai |
| Label kecil, teks pendukung | Poppins Medium | label huruf kapital, spasi huruf 3-5 px |
| Serif miring (penekanan) | Playfair Display Italic (utama) | build memakai Lora Italic sebagai pengganti; ganti file di aset/ dan nama file di skrip bila Playfair tersedia |
| Angka serif tegak (Depth) | Lora, bobot 600 | Playfair Display Regular bila tersedia |

---

## 3. GAYA 1: CLEAN (teks seperlunya, ikon simpel, kartu biru polos)

Palet: kartu biru #2540BE, aksen biru #4B6AF5, serif miring di atas video #96AAFF, putih #FFFFFF, tinta #151515.

- Wajah penuh frame. Caption: Poppins Bold 34 putih dengan bayangan lembut, y atas 852, maks 4 kata. [PY]
- Satu kata per kalimat jadi serif miring (74 px, #96AAFF) tepat di bawah caption. [PY]
- Pil kata kunci: biru #4B6AF5, teks putih Poppins Bold 19 huruf kapital, maks 3 kata, 1 pil per layar. [PY]
- Ikon garis di atas caption (110 px): piala, jam pasir, target, lup. Digambar dari kode, tidak butuh aset. [PY]
- Mini bar isi di bawah caption saat membahas hitungan atau progres (260 x 6 px, mengisi 1,5 dtk). [FFMPEG]
- Kartu biru polos: latar #2540BE dengan gradasi tengah lebih terang, label kecil kiri-kanan di atas, lup, kalimat kecil,
  serif putih besar (150 px) di tengah, 2 pil putih/biru tua di bawah. [PY]
- Susunan tes 10 dtk: hook 0-2,4 (pil + caption + serif) -> punch-in 112% + piala 2,4-3,9 -> kartu biru 3,9-6,4
  -> wajah + target 6,4-8 -> punch-in 110% + jam pasir + mini bar 8-10.
- Ritme: ganti tiap 1,5-3,5 dtk; kartu biru tiap ~6 dtk.

## 4. GAYA 2: EDITORIAL (kartu putih, objek 3D, kata serif miring)

Palet: kartu putih #E7E8ED, kartu gelap #0B1220, aksen lemon #D9F95E, tinta #151515, putih #FFFFFF.

- Kartu putih (latar gradasi halus): barcode kecil di atas tengah (y 120), teks vertikal kecil di tepi kiri/kanan,
  kalimat putus Poppins Medium 30 tinta, serif miring tinta 84 px di bawahnya, objek di tengah, kotak sorot di bawah. [PY]
- Objek 3D: PNG transparan, tinggi maks 340 px, lebar maks 470 px, bayangan elips lembut di bawahnya, tengah di y ~700. [ASET]
- Kotak sorot: lemon #D9F95E, teks tinta Poppins Bold 34 huruf kapital, bayangan tipis, maks 3 kata. [PY]
- Kartu navy "X vs Y": label kecil, ikon silang, "lomba cari" abu-abu, kata besar (150 px #CDD2E1), garis "VS", objek di bawah. [PY + ASET]
- Wajah: caption putih tebal Poppins Bold 32, 2 baris, bayangan; serif miring putih 70 px dengan garis bawah lemon yang menyapu
  (0,35 dtk); kartu notifikasi putih kecil bertumpuk di kiri. [PY]
- Susunan tes 10 dtk: kartu putih 0-2,6 -> wajah punch-in 112% 2,6-4,6 -> kartu navy 4,6-7 -> wajah + notifikasi 7-8,4
  -> kartu putih 8,4-10.
- Objek yang tersedia (aset/objek/, sudah transparan): kaca-pembesar, uang, toko, kardus, jam, buku, bohlam, kunci, target, tangga,
  singapura (foto kartu bulat sudut), balas (panah balik), lonceng, jabat (jabat tangan, pakai plat terang di slide navy), tameng (retak), peta (Indonesia).
  ATURAN: objek harus sesuai apa yang diucapkan di audio. Kalau tidak ada objek yang cocok, minta aset baru, jangan pakai objek lain.
  Objek bisa berganti di dalam satu kartu (daftar "objek" dengan t0/t1). Notifikasi boleh berikon objek kecil (mis. lonceng).
  Objek baru: lewati potong_latar.py (hapus latar putih / kotak-kotak / hijau), lalu cek hasilnya di atas latar abu.

## 5. GAYA 3: DEPTH (teks raksasa di belakang badan)

Palet: hijau tua #183429, krem #F1EBDF, aksen kuning #F1BD13, emas teks belakang #E6C45A, kartu gelap #151515, putih, tinta.

- Urutan lapisan: latar -> elemen di BELAKANG orang -> orang (foreground + matte) -> elemen di DEPAN orang. [MATTE]
- Teks raksasa: Poppins Bold 300-520 px, outline 3 px (alpha 40-47%) atau isi pudar (alpha 20%), digeser pelan ke samping
  (10-14 px/dtk). Kata gelap: GAGAL, UMUR, 40, KULIAH, DUIT (ganti sesuai isi). [PY]
- Angka besar di atas kepala: Lora 160 px, putih di latar gelap, tinta di latar krem. Label kecil kuning/tinta di atasnya. [PY]
- Kartu gelap (rounded 20-22 px, #151515): di belakang kepala, bar isi kuning menyapu (0,5 dtk), tag kuning miring -4 derajat,
  baris dicoret kuning menyapu (0,3 dtk). Kartu sempit (maks ~240 px lebar) bila harus muat di sisi kepala. [PY]
- Chip putih (rounded 14, ikon tinta + titik kuning) di depan orang, kiri, tinggi 50 px. [PY]
- Caption: pil gelap (#0E1411, 89% opak), Poppins Medium 24, kata kunci kuning, y tengah 905. [PY]
- Punch-in kuat 116% di hook, 110% di bagian krem, geser pelan 5-6% di bagian lain.
- Susunan tes 10 dtk: hijau + GAGAL + 19 (0-2,4) -> latar asli + kartu umur (2,4-4,8) -> krem + KULIAH + chip (4,8-7,2)
  -> latar asli + DUIT + kartu tanggungan (7,2-10).
- Matte: model RVM MobileNetV3 (aset/rvm_mobilenetv3_fp32.onnx, 15 MB, https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx),
  downsample 0,4, foreground bersih dari keluaran model (menghilangkan halo warna latar), kurva (a-0,2)/0,62, haluskan antar-frame 25%.
  Kecepatan ~0,5 dtk per frame (video 60 dtk ~15 menit). Di Termux onnxruntime biasanya tidak terpasang: render Depth di lingkungan
  yang punya onnxruntime, atau gunakan --reuse dengan matte yang sudah ada.
- Batas: tepi rambut di latar terang sedikit lembut. Latar gelap atau hijau bersih. Dua pembicara di satu frame ikut terdeteksi.

## 6. GAYA 4: KINETIC (teks bergerak cepat, kartu gelap-terang)

Palet: lemon neon #C8FB3E, hitam #08090E, putih kartu #EFF0F5, tinta #151515, abu #969CAC, putih.

- Judul raksasa Poppins Bold 112 px di atas kepala (y 150), masuk per kata (selang 0,3 dtk, geser naik 34 px). Kata kunci/angka lemon. [PY]
- Label kecil di atasnya: Poppins Medium 17, spasi 5, lemon. [PY]
- Caption: pil gelap (#08090E, 88% opak) Poppins Medium 24, kata kunci lemon, y tengah 905. [PY]
- Slide hitam: ikon hati lemon, teks kecil abu, kalimat putih 46 px, kata besar lemon 132 px, label kaki abu. [PY]
- Slide putih: label tinta, ikon sepeda tinta, kata besar tinta 84 px, pil hitam teks lemon, timeline 3 titik (lemon di dalam cincin tinta). [PY]
- Chip hitam bertumpuk di kiri (ikon lemon + judul putih + sub lemon), muncul bertahap 0,25 dtk. [PY]
- Kata dicoret: garis lemon 8 px menyapu 0,3 dtk. [FFMPEG]
- Susunan tes 10 dtk: wajah + judul 0-3,8 (punch-in 112% mulai 2,2) -> slide hitam 3,8-6 -> wajah + judul dicoret + chip 6-8 -> slide putih 8-10.
- Ritme tercepat: ganti tiap 1,6-2,2 dtk.

## 6B. GAYA 5: MIDNIGHT (layar terbagi: panel navy di atas, wajah di bawah)

Palet: navy #162548 -> #0E1A38 (gradien panel), krem #F4EEE4, tembaga #E8A96A. Font: Lora 600 (serif), Lora Italic 500, DejaVu Sans Mono (label). Tes: klip Singapura.

- Layar terbagi: panel atas y 0-644 gradien navy, garis pemisah y 644, wajah bawah y 645-1280 (crop 816x720 dari 16:9, zoompan 720x635, zoom dasar 1,3, bias y 0,2). [FFMPEG]
- Grade wajah: contrast 1,06, saturation 0,98, brightness -0,02, colorbalance rm -0,02 bm 0,04.
- Caption serif Lora 44 krem di y 190 (panel atas), lebar maks 640, maks 5 kata per caption; kata kunci Lora Italic tembaga. [PY]
- Kartu rounded 26: tunggal 300x336 di x 210; ganda 280x336 di x 68 dan 372; y0 272. Isi: label MONO 14 spasi 4, ikon 104 (aksen tembaga), teks kecil MONO 13, kata besar Lora italic 54 (tembaga bila aksen). [PY]
- Bar progres tembaga 10 px + garis tinta 2 px; badge "+1%" tembaga hanya bila TANPA penutup.
- Penutup khusus: label mono "1% LEBIH BAIK SETIAP HARI" y 520, kolom ketik pil y ~590 (CTA diketik 0,5-1,4 dtk dengan kursor, tombol kirim jadi tembaga + pop), handle serif italic tembaga y ~790. Latar navy penuh (tanpa garis pemisah).
- Brief: `klip`, `kata_json`, `proper`, `maks_kata_caption`, `kata_kunci`, `zoom`, `zoom_dasar`, `panel[{s,e,kartu:[{label,ikon,kecil,besar,aksen,t}]}]`, `penutup`, `musik`, `musik_mulai`. Contoh: briefs/midnight-contoh.json.
- Cocok untuk: penjelasan/berita/analisis yang tenang dan berkelas; wajah tetap terlihat penuh.

## 6C. GAYA 6: CUTAWAY (wajah penuh + potongan layar penuh bertema)

Palet: merah #E8191C, kertas #ECECEE, navy gelap (gradien), navy teks #1C286C, putih. Font: Poppins Bold.

- Wajah layar penuh (crop 405x720 + daftar zoom), grade contrast 1,06, sat 0,98, brightness -0,02, colorbalance rm -0,02 bm 0,03. [FFMPEG]
- Caption Poppins Bold 66, y tengah 730, lebar maks 640, muncul KATA DEMI KATA. Gaya kata: normal putih; `merah` (huruf kapital, merah); `kotak` (teks putih di kotak merah); `coret` (garis merah). Bayangan blur 9 alpha 0,65. [PY]
- Cutaway layar penuh, terang (kertas + vignette) atau gelap (gradien navy): lencana merah r62 berikon di y 330 (selang 230 bila lebih dari satu), pil garis putus-putus merah di bawahnya (Poppins Bold 15), 2 baris Poppins Bold 58 di y 600 dan 668 (baris 1 tinta/putih, baris 2 navy teks atau merah di latar gelap). [PY]
- `gambar` dari aset/objek (dasar 1235, default maks 640x500, `gambar_maks` untuk ubah, `gambar_merah` untuk tint merah).
- Caption wajah disembunyikan selama cutaway; grup caption yang mulai di dalam cutaway dibuang, jadi akhir cutaway harus sedikit SEBELUM kata berikutnya.
- Bar progres merah. Penutup tema: latar navy gelap, angka putih, merah, baris 2 sans putih, handle di pil merah teks putih.
- Brief: `kunci{merah,kotak,coret}`, `cutaway[{s,e,bg,badge[{ikon,pil}],baris[],gambar,gambar_maks,gambar_merah,t}]`. Contoh: briefs/cutaway-contoh.json.
- Referensi aslinya memakai B-roll nyata (foto produk, tangkapan artikel, kreatif iklan). Itu BELUM ada: bila mau, kirim sebagai aset dan tulis di `gambar`; sementara dipakai objek/ikon yang ada.

---

## 6D. GAYA 7: NOIR (editorial podcast minimalis, terang atau gelap)

Dibuat dari video referensi (podcast serif gelap), versi terang untuk video berlatar terang. Palet terang: kartu #F6F6F4, tinta #181818, aksen oranye #FF7A00. Font: Poppins Bold (subtitle, kartu judul, penutup), Lora (label bab, diagram tangga, istilah). Tes: klip podcast TernakKlip.

- Mesin: Python menggambar overlay RGBA per frame dan mengirimnya ke ffmpeg (rawvideo input 1). Dasar video punya dua cabang (wajah crop 405x720 zoompan 720x1280; layar terbagi crop 648x720 -> 720x800), digabung dengan overlay enable between(t,...). [PY] [FFMPEG]
- Tema: `"tema": "auto"` (default) mengukur kecerahan rata-rata klip; "terang" tanpa penggelapan dan tanpa vinyet (grade eq=saturation=1.0), "gelap" memakai grade gelap + vinyet + bayangan bawah. Kartu judul, penutup, teks diagram ikut tema.
- Subtitle: Poppins Bold 29, animasi mesin ketik (`"kata_mode": "mesin-ketik"`, huruf muncul sesuai waktu kata, lebar baris tetap), putih tanpa kontur dengan bayangan lembut (blur 5), di y 904; kata kunci oranye. Mode lain: "baris" (muncul per baris, kontur hitam), "per-kata" (satu kata + pop). Maks ~600 px lebar, teks tetap di atas 85% tinggi layar.
- Label bab + garis progres (terang): di dinding atas y 120/150 (di bawah mengenai mikrofon/baju gelap), teks Lora italic 28, label dan segmen aktif oranye, segmen belum aktif abu.
- Kartu judul (2 dtk): cincin oranye tipis mengembang, label "1% LEBIH BAIK SETIAP HARI", kata judul pop bergantian (Poppins Bold 58), kata aksen oranye, garis oranye menyapu di bawah. [PY]
- Kartu judul di depan klip (pra-gulir): `judul.pra: 2.0` menahan klip selama 2 dtk di depan kartu judul (video dan subtitle mulai di dtk 2, suara pembicara baru masuk di dtk 2; dtk 0-2 senyap). Implementasi: `tpad` klon di video, `adelay` di audio, semua waktu brief (bab, zoom, lebar, kf) bergeser +pra otomatis. WAJIB `aresample=async=1:first_pts=0` setelah `adelay`, bila tidak audio punya celah (hanya 2 paket lalu loncat ke dtk 2) dan pemutar (galeri, TikTok, IG, Facebook) memulai timer dari dtk 2, sehingga kartu judul terlihat "loncat". Cek: `ffprobe -show_entries packet=pts_time` pada audio tidak boleh punya selisih >0,05 dtk. Tanpa `pra`, kartu judul menimpa video yang jalan dan suara pembicara terdengar di bawah kartu. `judul.awal` (mis. 0.3) memajukan animasi supaya kartu tidak kosong di frame 0; `judul.laju` (default 1.0) memperlambat/mempercepat animasi.
- Posisi wajah berganti (kamera pindah): `klip.geser_x_kf: [[detik_klip, geser_x],...]` (nilai = pusat wajah 0..1; langkah per titik), `klip.geser_x_halus: true` menginterpolasi mulus antar titik (untuk pembicara yang bergerak pelan).
- Shot lebar atau split-screen sumber (dua pembicara sekaligus): `lebar:[{s,e,mode:"bagi",a:[x,y],b:[x,y],pw}]`, boleh beberapa entri dengan pengaturan beda (mis. sumber split-screen dan shot lebar). `a` = pusat panel atas (pembicara), `b` = pusat panel bawah (lawan bicara), koordinat piksel sumber 1280x720, `pw` = lebar crop (kecil = lebih dekat, jaga jaket/logo merek pihak ketiga di luar panel bila bisa). Panel atas dan bawah 720x800 saling menimpa 320 px dan dipadukan dengan gradasi alpha (smoothstep, `geq`) memakai gambar asli, TANPA garis pembatas, supaya tidak terlihat ditumpuk. Subtitle di mode ini ada di batas tengah (y 640) dengan teks gelap (tema terang). Atur y panel supaya kepala tidak masuk zona fade (di panel bawah, bagian atas kepala harus di bawah y 800) dan tidak menabrak label bab (di panel atas, ujung kepala di bawah y 190). Mode lama tanpa `mode:"bagi"` (shot lebar melebar di atas dasar putih) tetap ada. Bila sumber sudah split-screen kiri-kanan dan hanya satu pembicara yang bicara, boleh pakai crop wajah biasa (geser_x_kf) alih-alih atas-bawah, sesuai permintaan.
- Pembersihan sumber: teks tertanam dan logo pihak lain dihapus dengan `delogo` sebelum render (mis. x=30,y=30,w=420,h=60 untuk teks kiri atas; x=1062,y=22,w=196,h=52 untuk logo kanan atas); klaim nominal penghasilan di teks tertanam tidak boleh muncul di video maupun caption.
- Render paralel: jangan menjalankan dua render engine sekaligus (berkas sementara dipakai bersama, hasil bisa rusak: durasi video/audio tidak cocok).
- Layar terbagi: video atas y 0-800 dengan fade ke putih (terang) / hitam (gelap), diagram tangga di y 740 (garis, label Lora, keterangan kecil), caption di y 880 (teks gelap pada latar putih).
- Penutup 2 dtk bergaya Midnight (label berspasi, kolom ketik CTA berkursor, tombol kirim jadi oranye, handle Poppins Bold oranye), latar putih (terang) atau hitam (gelap).
- Brief: `klip{src,mulai,durasi,geser_x,geser_x_split}`, `kata_json`, `proper`, `maks_kata_caption`, `kata_kunci`, `kata_mode`, `font_subtitle` ("poppins"), `tebal`, `tema`, `judul{teks[],s,e,aksen[],pra,awal,laju}`, `klip.geser_x_kf`, `klip.geser_x_halus`, `lebar[{s,e,mode,a,b,pw}]`, `bab[{s,e,label,aktif,total}]`, `split[{s,e}]`, `tangga[{s,e,langkah[{label,sub,t}]}]`, `istilah`, `zoom`, `gradasi`, `penutup`, `musik`. Contoh: briefs/noir-contoh.json.
- Cocok untuk: podcast/wawancara/penjelasan konsep; wajah tetap penuh. Untuk campaign yang mewajibkan subtitle tebal berkontras tinggi, cek aturan campaign dulu (subtitle Noir tanpa kontur).
- Belum dibuat: kolom ikon (lingkaran putus-putus/target), coretan istilah di semua kasus.

## 7. PENUTUP (2 detik) dan MUSIK

- Penutup: kartu dengan gaya yang dipilih + "1% Lebih Baik Setiap Hari" + handle akun + 1 baris CTA, bar penuh. Tanpa watermark akun lain.
- Musik latar tenang (-24 LUFS), otomatis turun saat ada suara (sidechaincompress, turun ~10-14 dB), tanpa lirik. File di aset/musik/. Di brief: `"musik": "aset/musik/musik1.mp3"`, `"musik_mulai": detik`. Hasil campuran ~ -14,4 sampai -14,6 LUFS. Matikan dengan `--tanpa-musik`. Bila file tidak ada, dilewati dengan peringatan.
- musik1.mp3 hanya SEMENTARA (sumber ssstik.io, hak cipta belum jelas); ganti dengan musik aman sebelum dipakai untuk posting/campaign.
- Penutup 2 dtk SUDAH jadi dan beranimasi (render_outro di engine_clean.py, tema per gaya): hitung naik 0.0% -> 1% + pop badge "+1%",
  jalur isi, "lebih baik setiap hari", pil handle, CTA diketik dengan kursor. Disambung xfade 0,15 dtk. Tema: Clean biru, Kinetic hitam-lemon,
  Editorial kertas-lemon (serif), Depth hijau-kuning, Midnight navy-tembaga (penutup khusus kolom ketik), Cutaway navy-merah. Badge "+1%" di ujung bar hanya muncul bila TANPA penutup.
- Musik + ducking: SUDAH dites (musik.py, lihat atas).

---

## 8. STATUS DAN BATAS

| Elemen | Status |
|---|---|
| 6 gaya, tes 10 dtk | dites, disetujui (Midnight dan Cutaway: disetujui "oke", penyesuaian menyusul bila perlu) |
| Midnight dan Cutaway, klip Singapura 15,85 dtk render penuh + penutup | dites |
| Mesin BRIEF JSON, klip 15,85 dtk (Singapura) dirender penuh di keenam gaya | dites (Clean disetujui; Kinetic, Editorial, Depth "lumayan, disesuaikan nanti") |
| Caption dari transkrip Whisper (kata-per-kata, disnap ke energi audio) | dites |
| Ikon/objek mengikuti ucapan | dites (Clean/Kinetic: ikon garis dari kode; Editorial: objek 3D; Depth: teks raksasa) |
| Penutup 2 dtk beranimasi | dites di 4 tema |
| Matte orang, loudnorm dua tahap (-14,2 LUFS, puncak -1,3 dB) | dites |
| Musik + ducking | dites (musik sementara) |
| Termux (ffmpeg 9.1): 4 gaya awal lulus uji-mandiri | dites; Midnight dan Cutaway belum diuji di Termux (belum masuk repo) |
| Cutaway: B-roll asli referensi | belum ada; pakai objek/ikon pengganti |
| Timeline otomatis penuh dari BRIEF | belum: elemen (ikon/kartu/waktu) masih ditulis manual di JSON per video |
| Ketajaman | klip 720p diperbesar ~1,8x sedikit lembut; 1080p lebih tajam |
| Catatan kecil Depth | label teks bisa tidak pas dan teks besar bisa menimpa judul; cek di tes 10 dtk |
| Transkrip | periksa nama/kata aneh (mis. "Lala" di luar klip) sebelum render |

Urutan kerja video asli: klip + transkrip + BRIEF -> tulis brief JSON -> tes 10 dtk (--dur 10) -> setuju -> render penuh.

---

## 9. BRIEF CAMPAIGN (isi tiap video baru)

```
GAYA: CLEAN | EDITORIAL | DEPTH | KINETIC | MIDNIGHT | CUTAWAY
FRAME: CROP           (CROP atau BLUR; BLUR dilarang di beberapa campaign, cek aturan campaign)
GESER_X: 0.55         (pusat potongan, 0 = kiri, 1 = kanan; bisa beda tiap KLIP)
SRT: bahan/sub.srt    (caption otomatis)
CAMPAIGN: (aturan khusus campaign, tempel di bawah kit ini)
KLIP: bahan/klip1.mp4, 00:12 sampai 00:48
HOOK: (kalimat pembuka 5-8 kata + 1 kalimat lanjutan yang bikin penasaran)
KATA KUNCI: (3-5 kata: pil/kotak sorot/warna aksen sesuai gaya)
ANGKA: (opsional, mis. "Rp 10 juta", "3x": judul raksasa)
INSERT: (opsional, 1 kalimat per kartu/slide; EDITORIAL: tambah objek, mis. "Konsisten > motivasi | bohlam")
CTA: (1 kalimat penutup)
HANDLE: @akunmu
MUSIK: aset/musik1.mp3
CATATAN: (opsional, mis. "lebih cepat", "tanpa slide")
```

---

## 9B. MESIN DAN BRIEF JSON

Perintah (jalankan di folder paket; tanpa -I karena memuat modul lokal):
```
python3 engine_clean.py     brief.json hasil/out.mp4 [crf] [--dur N] [--tanpa-outro] [--outro-saja]
python3 engine_kinetic.py   brief.json ...
python3 engine_editorial.py brief.json ...
python3 engine_depth.py     brief.json ... [--reuse]   # matte di-cache di tmp/, render pertama ~0,4 dtk/frame
python3 engine_midnight.py  brief.json ...
python3 engine_cutaway.py   brief.json ...
```
`--dur 10` = tes 10 dtk, `--outro-saja` = preview penutup, `--tanpa-musik` = tanpa musik, crf 19 untuk render akhir.

Bagian umum brief: `klip {src, mulai, durasi, geser_x}`, `kata_json` (Whisper), `proper` (nama diri berhuruf kapital),
`maks_kata_caption`, `zoom [[mulai, akhir, skala]...]`, `penutup {durasi, handle, cta}`.
Kata kunci: `kata_kunci_serif` (Clean), `kata_kunci_lemon` (Kinetic), `kata_kunci` (Editorial, Depth).

Elemen per gaya (waktu dalam detik relatif ke awal klip):
- Clean: `pil`, `ikon` (skyline, quote, reply, thumbs_down, broken_link, swap, warning, pin, question, dial, tag, cart), `kartu` (label, kecil, serif, ikon, pil).
- Kinetic: `label`, `judul` (kata, warna, waktu), `coret`, `chip`, `slide` (gelap/terang: ikon, kecil, tengah, besar, pil, kaki).
- Editorial: `kartu` (gelap?, label, kecil, serif, objek atau daftar objek, box, x, besar, vs) dan `wajah` (label, serif + garis bawah, notif [judul, sub, y, waktu, ikon]).
- Midnight: `panel` (s, e, kartu [label, ikon, kecil, besar, aksen]), `zoom_dasar`, `kata_kunci`.
- Cutaway: `kunci` (merah, kotak, coret), `cutaway` (s, e, bg terang/gelap, badge [ikon, pil], baris, gambar, gambar_maks, gambar_merah).
- Depth: `segmen` (bg hijau/krem/asli; raksasa teks+warna+ukuran; label; besar Lora; chip). Teks raksasa otomatis diperkecil agar muat (lebar 780).
Contoh lengkap: brief_singapura.json (Clean), brief_kinetic.json, brief_editorial.json, brief_depth.json; Midnight dan Cutaway: briefs/midnight-contoh.json, briefs/cutaway-contoh.json.

Aturan isi: ikon/objek/teks muncul tepat saat kata terkait diucapkan (cek waktu di keluaran caption); kata kunci maks 8; satu elemen utama per 1,5-3,5 dtk.

---

## 10. KONFIGURASI MESIN

```json
{
  "w": 720, "h": 1280, "fps": 30,
  "crop": {"w": 405, "h": 720, "upscale": [1440, 2560]},
  "grade": {"contrast": 1.05, "saturation": 1.03, "rm": 0.03, "bm": -0.03, "noise": 6},
  "safe": {"top": 0.08, "bottom": 0.20, "right": 0.15},
  "progress_bar": {"height": 10, "underline_px": 2, "badge_last_sec": 2},
  "audio": {"lufs": -14, "true_peak_db": -1.5, "music_lufs": -24, "duck_db": [10, 14], "duck": true},
  "styles": {
    "clean":     {"accent": "#4B6AF5", "card": "#2540BE", "serif": "#96AAFF", "cut_sec": [1.5, 3.5]},
    "editorial": {"accent": "#D9F95E", "paper": "#E7E8ED", "navy": "#0B1220", "ink": "#151515", "cut_sec": [1.4, 2.6]},
    "depth":     {"accent": "#F1BD13", "green": "#183429", "cream": "#F1EBDF", "gold": "#E6C45A", "card": "#151515", "cut_sec": [2.2, 2.8]},
    "kinetic":   {"accent": "#C8FB3E", "black": "#08090E", "paper": "#EFF0F5", "ink": "#151515", "cut_sec": [1.6, 2.2]},
    "midnight":  {"accent": "#E8A96A", "navy_top": "#162548", "navy_bottom": "#0E1A38", "cream": "#F4EEE4", "split_y": 644, "cut_sec": [2.0, 3.0]},
    "cutaway":   {"accent": "#E8191C", "paper": "#ECECEE", "navy_text": "#1C286C", "dark": "navy gradient", "caption_size": 66, "cut_sec": [1.5, 3.0]}
  },
  "fonts": {"headline": "Poppins-Bold.ttf", "label": "Poppins-Medium.ttf", "serif_italic": "Lora-Italic-Variable.ttf", "serif": "Lora-Variable.ttf", "mono": "DejaVuSansMono.ttf", "static": ["Lora-600.ttf", "Lora-Italic-500.ttf"]},
  "matte": {"model": "rvm_mobilenetv3_fp32.onnx", "downsample": 0.4, "curve": [0.2, 0.62], "smooth": 0.25},
  "outro_sec": 2
}
```

---

## 11. PERSIAPAN SEKALI SAJA

- Folder: bahan/ (klip), aset/ (font, objek/, musik, model matte), hasil/, tmp/
- Font: Poppins Bold dan Medium, Lora (atau Playfair Display Italic dan Regular)
- 16 objek transparan sudah tersedia di aset/objek/; tambah lewat potong_latar.py / potong_baru.py (latar putih, abu rata, atau kotak-kotak)
- Logo akun (png transparan) dan handle untuk penutup
- 2-3 musik latar yang aman hak ciptanya
- Pastikan kamu punya izin memakai dan mengedit ulang klip campaign yang diambil
- Perlengkapan: ffmpeg (9.x: tanpa -filter_complex_script), python3, Pillow, numpy; Depth juga onnxruntime (tanpa opencv)

---

## 12. RIWAYAT VERSI

- v1: satu gaya, aksen oranye #FF7A1A.
- v1.1: 4 gaya dari 4 video referensi, aksen per gaya (keputusan: ikut warna referensi).
- v1.2: nilai teruji tiap gaya, pipeline dan matte, objek, status dan batas; oranye tidak dipakai lagi di 4 gaya ini.
  Ubah satu elemen tiap kali, lihat hasilnya, lalu simpan versi baru (v1.3, dst).
- v1.3: mesin berbasis BRIEF JSON untuk 4 gaya, caption dari transkrip Whisper (Colab), ikon/objek sesuai ucapan, penutup 2 dtk beranimasi per gaya,
  6 objek Editorial baru (singapura, balas, lonceng, jabat, tameng, peta), jalur penutup transparan, cache matte Depth, status dan batas diperbarui.
- v1.4: dua gaya baru, MIDNIGHT (layar terbagi navy-tembaga, serif + label mono, kartu rounded, penutup kolom ketik) dan CUTAWAY (wajah penuh,
  caption kata demi kata bergaya merah/kotak/coret, potongan layar penuh terang/gelap dengan lencana + pil + 2 baris); ikon baru dial, tag, cart;
  font Lora statis dan DejaVu Mono; musik + ducking (musik.py) jalan; kompatibel ffmpeg 9 (graf lewat -filter_complex); onnxruntime di Termux via tur-repo, opencv dihapus.
- v1.5: gaya NOIR (podcast minimalis; tema terang/gelap otomatis; subtitle Poppins mesin ketik; kartu judul bergerak; layar terbagi dengan diagram tangga; penutup kolom ketik
  mengikuti warna video), `gaya_noir.py`, `engine_noir.py`, template Noir.
