Noir adalah gaya editorial podcast minimalis akun @klip.growth: wajah penuh, subtitle mesin ketik, kartu judul bergerak, dan penutup berkolom ketik. Semua nilai di sini diambil dari render yang sudah disetujui dan dari `engine_noir.py`; menyimpang berarti membuang hasil yang sudah terbukti.

## Prinsip
- Tampilan mengikuti video, bukan sebaliknya. Pembicara harus kelihatan jelas: jangan menggelapkan klip tanpa bertanya.
- Satu aksen saja, `accent` oranye, untuk kata penting. Selebihnya `ink`, `bg`, dan `ink-muted`.
- Gerak halus dan singkat. Satu elemen utama sekali tampil, tidak ada efek suara.
- Aturan campaign mengalahkan kit ini (platform, durasi, hashtag, logo, larangan klaim).

## Content fundamentals
- Bahasa Indonesia, santai tapi rapi, mudah dipahami semua generasi. Kutip ucapan pembicara apa adanya; ejaan nama diperbaiki (mis. Munger, Liquor, Leverage).
- Judul kartu merangkum isi klip dengan kata yang memang diucapkan. Contoh: "3 hal penghancur / hidup pria sukses". Tanpa janji hasil, tanpa rekomendasi saham, tanpa nominal penghasilan.
- Hook maksimal 20% durasi video dan harus relevan dengan isi.
- CTA penutup berbentuk satu ajakan atau pertanyaan yang spesifik. Contoh akun: "Menurutmu, apa risiko terbesarnya?"; contoh campaign: "Cek Fortis Circle, link di bio".
- Tanpa emoji. Hashtag hanya yang diwajibkan campaign ditambah yang relevan; tidak ada klaim "viral".

## Visual foundations
- Format 720 x 1280, 9:16, 30 fps, H.264 yuv420p, render penuh crf 19. Wajah dipotong 405 x 720 lalu diperbesar; `geser_x` memilih pusat wajah, `geser_x_kf` mengikuti pergantian shot.
- Tiga tampilan klip, dipilih lewat `tampilan`: `gelap` (klip digelapkan bergradasi dengan vinyet), `asli` (warna klip apa adanya, kartu judul dan penutup mengikuti pilihan), `terang` (putih bergradasi: tanpa penggelapan, gradasi putih di pinggir layar terbagi, teks `ink`, penutup putih).
- Warna: pada tema terang, latar `bg`, teks `ink`, aksen `accent`; pada tema gelap, `bg` hitam, teks `ink` putih, aksen `accent` yang lebih terang. Kartu judul bisa diputihkan sendiri dengan `judul.latar: "putih"` tanpa mengubah klip. Cincin putih hanya untuk kartu hitam.
- Tipografi: Poppins Bold untuk judul dan subtitle (`judul-kartu`, `subtitle`), Poppins Medium berspasi untuk label (`label-kartu`), Lora Italic untuk label bab (`label-bab`). Tidak ada font lain.
- Kartu judul 2 detik, tanpa suara, di depan klip: cincin tipis mengembang, kata muncul bergantian, kata aksen `accent`, garis sapuan `radius-sweep` di bawah judul. Maksimal sekitar 18 karakter per baris supaya tidak menyentuh tepi kanan; pecah baris atau pendekkan kata. Kartu tetap 2 detik.
- Subtitle: mesin ketik, Poppins Bold 29, di y 904, lebar maksimal 600 px, tanpa kontur, bayangan lembut, kata kunci `accent`. Di layar terbagi atau atas-bawah pada tema terang subtitle `ink` di batas tengah y 640.
- Label bab: `label-bab` oranye untuk bab aktif, `ink-muted` untuk lainnya, garis progres di bawahnya. Pada video terang diletakkan di dinding atas (y 120 dan 150). Isi label bab sesuai pokok bahasan; kosongkan hanya bila diminta.
- Zoom: punch-in kecil (sekitar 108%) selama 1,5 sampai 2 detik, dan di jump cut agar terasa disengaja.
- Penutup 2 detik: hitungan 0,0% ke 1%, "lebih baik setiap hari", kolom ketik CTA dengan kursor, pil handle `accent` berteks `on-accent`. Disambung xfade 0,15 detik.
- Area aman: atas `safe-top`, bawah `safe-bottom`, kanan `safe-right`. Teks penting tidak boleh masuk ke zona itu.
- Logo campaign: lencana kiri atas (`logo-x`, `logo-y`, `logo-w`, sudut `radius-logo`), latar logo apa adanya, dipotong rapi dari margin kosong. Tampil di seluruh klip dan penutup, tidak di kartu judul. Tidak boleh menutupi wajah atau bertabrakan dengan label bab dan subtitle. Hanya dipasang bila brief campaign mewajibkan.
- Audio: sekitar -14 LUFS, true peak maksimal -1,0 dBFS, tidak ada celah (selisih pts paket audio maksimal 0,05 detik).

## Legibilitas
- `ink` di atas `bg` dan `surface` lulus 4,5:1 di kedua tema.
- `accent` pada `bg` terang hanya 2,4:1 dan `ink-muted` hanya 3,6:1. Nilai asli dipertahankan; pakai keduanya hanya untuk teks besar dan bentuk, bukan untuk teks baca kecil. Di tema gelap keduanya lolos.
- Teks di atas isi aksen memakai `on-accent`, bukan putih (6,8:1 dibanding 2,6:1).

## Fitur yang bergantung pada mesin
Kolom `tampilan`, `logo`, `judul.latar`, `judul.cincin`, dan `logo.di_kartu` ada di `engine_noir.py` versi terbaru. Bila repo belum memilikinya, lampirkan berkasnya dan jangan ubah repo tanpa izin.
