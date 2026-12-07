# Audit dan perubahan KosMate Revised 2.0

## Perubahan UI/UX
- Navigasi sidebar aplikasi disembunyikan secara default agar konten utama lebih lapang.
- Halaman Cari Kos menggunakan filter utama di area konten, bukan sidebar kiri.
- Filter lanjutan ditempatkan dalam expander.
- Kartu listing menggunakan layout foto dan informasi berdampingan.
- Compare diubah dari dataframe polos menjadi kartu listing dan matriks atribut yang lebih mudah dipindai.
- Harga diformat ke Rupiah.
- Foto ditampilkan hanya jika URL gambar listing yang sesuai tersedia; listing tanpa foto memakai placeholder yang jelas.

## Perbaikan skor kecocokan
- Budget, area, dan jarak tidak lagi diberi nilai default yang diam-diam memengaruhi skor.
- Skor tidak dihitung sebelum pengguna memilih setidaknya satu prioritas.
- Skor ditampilkan sebagai **skor kecocokan**, bukan kelayakan mutlak.
- Pengguna dapat membuka penjelasan komponen skor dan cakupan data.
- Komponen yang tidak punya data tetap tidak dinilai.

## Perbaikan data dan Compare
- Pembacaan fasilitas bersarang (`fasilitas.wifi`, `fasilitas.ac`, dan seterusnya) diperiksa.
- Compare menampilkan fasilitas dari struktur JSON yang benar.
- Harga tampil dalam format Rupiah dan tetap diberi label harga mulai dari jika sesuai sumber.
- Deposit dapat ditampilkan sebagai nominal atau keterangan persentase; kalkulator tidak mengubah keterangan persentase menjadi nominal pasti.
- Status data yang tidak diketahui ditampilkan sebagai belum dikonfirmasi.

## Pengayaan data dari sumber publik
Informasi yang berhasil diverifikasi dari halaman listing Rukita diperbarui untuk enam properti: Rukita Sakura, Dhameita Kost, Rukita Akasia, Rukita Lavender, Rukita Lotus, dan Rukita Tulip. Fasilitas bersama dipisahkan dari fasilitas kamar jika sumber menyebutkan perbedaan tipe kamar. Untuk Dhameita, AC dan kamar mandi dalam dibiarkan tidak dipastikan pada level properti karena fasilitasnya berbeda antar tipe kamar.

Foto yang tersedia dari hasil pencarian gambar pada halaman properti resmi dimasukkan untuk enam listing tersebut. Listing lain tetap memakai placeholder sampai foto yang cocok berhasil diverifikasi.

## Perbaikan tahap penyempurnaan (v2.1)
- **Font tidak termuat**: `@import` berada di tengah stylesheet sehingga diabaikan browser; kini diletakkan di awal (`ui/theme.py`).
- **Pencarian cepat dari Beranda terhapus**: widget tanpa `key` berganti identitas saat nilai awalnya berubah, sehingga kata kunci/area hilang pada interaksi berikutnya. Semua filter kini memakai `key` dan bertahan saat pindah halaman.
- **Tombol Reset tidak mereset filter**: kini mengembalikan semua filter ke nilai awal.
- **Opsi "dalam budget" diam-diam tidak berfungsi** tanpa prioritas budget: kini dinonaktifkan dengan keterangan.
- **Urutan hasil** otomatis ke "Paling cocok" saat skor pertama kali diaktifkan dan tidak lagi mereset pilihan secara acak.
- **Label "Terbaik"** tidak lagi muncul bila semua pilihan bernilai sama.
- **Estimasi biaya** menampilkan angka yang sudah pasti beserta komponen yang belum dikonfirmasi (sebelumnya hanya pesan kosong).
- Foto rusak/tidak termuat memakai latar placeholder (tanpa teks alt yang menimpa kartu); kartu satu baris kini sama tinggi dengan tombol sejajar.
- Kartu melayang di hero tidak lagi menimpa judul; tombol "Bandingkan" ditambahkan di halaman detail; navigasi atas muncul di layar sempit saat sidebar tertutup.

## Batasan yang masih ada
- Tidak semua 10 listing memiliki data fasilitas lengkap atau foto yang dapat diverifikasi.
- Harga adalah harga mulai dari yang tercantum pada sumber, bukan penawaran final untuk setiap tipe kamar.
- Ketersediaan kamar dapat berubah.
- Detail tipe kamar, deposit, listrik, aturan, dan biaya lain perlu dikonfirmasi lagi sebelum transaksi.
- Streamlit tidak dapat dipasang pada lingkungan build ini; halaman diuji dengan stub Streamlit dan dirender di Chromium, tetapi tetap jalankan `streamlit run app.py` sekali untuk memeriksa tampilan pada Streamlit asli.

## Pengujian
`python -m compileall -q .` — berhasil.
`python -m pytest -q` — 16 pengujian lulus.
