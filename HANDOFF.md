# Catatan pengembangan KosMate

## Alur aplikasi
1. Beranda mengarahkan pengguna ke satu alur **Cari Kos**.
2. Pencarian menggabungkan keyword, filter, dan pengurutan kecocokan. Tidak ada halaman KosMatch terpisah agar tidak terjadi duplikasi fungsi.
3. Halaman Bandingkan dipakai untuk membandingkan 2–3 listing.
4. Detail listing menampilkan informasi sumber dan menandai data yang belum tersedia.

## Aturan data
- `harga_bulanan` adalah angka harga mulai dari sesuai sumber publik.
- `jenis_harga = "mulai_dari"` menjelaskan bahwa harga bukan harga final untuk semua tipe kamar.
- Informasi yang belum terverifikasi harus `null`, bukan `false`, `0`, atau teks yang dibuat-buat.
- `sumber_url`, `sumber_data`, `last_updated`, dan `catatan_verifikasi` harus diisi.
- Harga, ketersediaan, fasilitas, biaya, dan aturan perlu dikonfirmasi lagi kepada pengelola.

## Menambah listing
1. Cari sumber listing yang bisa ditelusuri.
2. Pastikan nama dan alamat benar-benar mengarah ke properti yang dimaksud.
3. Catat harga mulai dan jarak hanya jika sumber menyebutkannya.
4. Biarkan field lain `null` jika tidak tersedia.
5. Tambahkan pengujian atau validasi jika mengubah skema data.

## Menjalankan
`python -m streamlit run app.py`

## Menguji
`python -m pytest -q`
