# Alur kerja Noir

1. Terima klip, `kata.json` dari Colab, dan brief campaign. Rangkum aturan campaign (platform, durasi, hashtag, larangan) dan beri tahu bila bentrok dengan kit.
2. Tanyakan sekali per campaign: warna kartu judul, warna penutup, dan warna klip (gelap, asli, atau putih bergradasi). Bila campaign mewajibkan logo, tanyakan file dan posisinya.
3. Periksa transkrip (nama dan kata aneh). Bila ada kalimat yang harus dibuang, simpan klip asli, potong di jeda antar-kata, beri fade audio sekitar 0,05 detik, dan geser waktu `kata.json`.
4. Ukur posisi wajah per shot dari contact sheet, lalu isi `geser_x_kf`.
5. Tulis brief, render tes 10 detik (lebih panjang bila ada shot lebar atau jump cut), kirim bersama preview penutup, tunggu "oke".
6. Setelah "oke": render penuh crf 19, cek durasi, 720 x 1280, audio, loudness, dan celah audio. Lalu tulis caption.
7. Satu klip sekali jalan; dua render tidak boleh berjalan bersamaan. Repo dan kit hanya diubah bila diminta.

Periksa sebelum mengirim tes: frame kartu judul, satu frame tiap layout, satu frame penutup; logo, label, dan subtitle tidak bertabrakan dan tidak menutupi wajah.
