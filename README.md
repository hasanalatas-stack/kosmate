# KosMate — Student Boarding House Finder

**KosMate** adalah aplikasi pencarian dan perbandingan kos di sekitar Universitas Indonesia (UI) Depok. Aplikasi ini membantu mahasiswa menemukan pilihan tempat tinggal berdasarkan lokasi, anggaran, fasilitas, dan preferensi pribadi.

KosMate dikembangkan sebagai proyek kelompok mata kuliah Dasar-Dasar Pemrograman 1 (DDP1) dengan Python.

## 1. Latar Belakang

Mencari kos di sekitar kampus dapat menjadi proses yang memakan waktu. Mahasiswa perlu mengumpulkan informasi dari berbagai sumber, membandingkan harga, memeriksa fasilitas, dan mempertimbangkan jarak ke kampus.

KosMate menyediakan satu platform untuk membantu proses tersebut melalui pencarian, penyaringan, pencocokan preferensi, dan perbandingan beberapa listing kos.

## 2. Fitur Utama

- **Beranda:** akses cepat menuju pencarian dan rekomendasi listing.
- **Pencarian kos:** mencari berdasarkan kata kunci, area, rentang harga, dan jarak.
- **Filter dan pengurutan:** membantu pengguna menyaring pilihan sesuai kebutuhan.
- **KosMatch Score:** sistem penilaian kecocokan berdasarkan kriteria yang dipilih pengguna.
- **Penjelasan skor:** menampilkan komponen penilaian dan cakupan informasi yang digunakan.
- **Detail kos:** menampilkan informasi listing, foto, harga, fasilitas, dan informasi pendukung yang tersedia.
- **Perbandingan kos:** membandingkan 2–3 listing secara berdampingan.
- **Estimasi biaya:** membantu pengguna memahami komponen biaya awal dan biaya rutin berdasarkan informasi yang tersedia.
- **Penanganan data tidak lengkap:** informasi yang tidak diketahui ditampilkan sebagai **Belum dikonfirmasi**, bukan dianggap tidak tersedia atau bernilai nol.

## 3. UI/UX dan Personalisasi Tampilan

KosMate menyediakan beberapa opsi tampilan untuk meningkatkan kenyamanan pengguna:

- **Mode tampilan:** Terang, Gelap, dan Otomatis.
- **Lima palet warna:** Zamrud, Samudra, Senja, Ametis, dan Mawar.
- **Penyimpanan preferensi:** pilihan tampilan disimpan melalui URL.
- **Kartu listing:** tersedia dalam tampilan grid dan daftar.
- **Ikon SVG kustom:** digunakan untuk memperjelas informasi dan navigasi.
- **Tabel perbandingan:** dilengkapi penanda untuk membantu pengguna mengenali nilai terbaik pada setiap kategori.

Implementasi tampilan utama berada di folder `ui/`:
- `ui/icons.py` — ikon SVG kustom.
- `ui/style.css` — styling aplikasi.
- `ui/theme.py` — pengaturan tema dan palet warna.
- `ui/components.py` — komponen HTML dan tampilan antarmuka.

## 4. Teknologi yang Digunakan

| Teknologi | Penggunaan |
|---|---|
| Python | Bahasa pemrograman utama |
| Streamlit | Framework aplikasi web |
| JSON | Penyimpanan data listing kos |
| CSS | Kustomisasi tampilan |
| SVG | Ikon antarmuka |
| Pytest | Pengujian logika program |

## 5. Struktur Proyek


## 5. Struktur Proyek

```text
kosmate/
├── .streamlit/
│   └── config.toml
├── assets/
│   └── foto/
├── components/
│   └── kos_card.py
├── data/
│   └── kos.json
├── logic/
│   ├── __init__.py
│   ├── comparison.py
│   ├── cost_calculator.py
│   ├── data_loader.py
│   ├── matching.py
│   └── search_utils.py
├── pages/
│   ├── home.py
│   ├── search.py
│   ├── detail.py
│   ├── recommendations.py
│   └── compare.py
├── tests/
│   └── test_logic.py
├── ui/
│   ├── components.py
│   ├── icons.py
│   ├── style.css
│   └── theme.py
├── .gitignore
├── app.py
├── requirements.txt
├── README.md
├── HANDOFF.md
└── AUDIT.md
```


## 6. Instalasi dan Cara Menjalankan

Pastikan Python sudah terpasang di komputer.

**Langkah 1 — Clone repository**

```bash
git clone https://github.com/hasanalatas-stack/kosmate.git
```

**Langkah 2 — Masuk ke folder proyek**

```bash
cd kosmate
```

**Langkah 3 — Install dependencies**

```bash
python3 -m pip install -r requirements.txt
```

**Langkah 4 — Jalankan aplikasi**

```bash
python3 -m streamlit run app.py
```

Aplikasi akan berjalan melalui browser menggunakan alamat lokal yang ditampilkan di terminal.

## 7. Pengujian Program

KosMate menggunakan Pytest untuk menguji fungsi-fungsi logika program.

Install Pytest:

```bash
python3 -m pip install pytest
```

Jalankan pengujian:

```bash
python3 -m pytest -q
```

**Hasil pengujian terakhir: 17 passed.**

Hasil tersebut menunjukkan bahwa seluruh 17 pengujian yang tersedia berhasil dijalankan pada pengujian terakhir.

## 8. Penjelasan KosMatch Score

KosMatch Score merupakan indikator untuk membantu pengguna memahami tingkat kecocokan suatu listing dengan preferensi yang dimasukkan.

Penilaian baru dihitung setelah pengguna memilih kriteria pencarian. Skor digunakan sebagai alat bantu perbandingan, bukan jaminan bahwa suatu kos merupakan pilihan terbaik atau memiliki kualitas tertentu.

Komponen dan cakupan penilaian dijelaskan di dalam aplikasi agar pengguna dapat memahami dasar hasil pencocokan.

## 9. Estimasi Biaya

KosMate membantu pengguna memahami perkiraan pengeluaran dengan membedakan:

- **Biaya awal:** komponen biaya yang dibayarkan pada awal masa sewa, apabila informasinya tersedia.
- **Biaya rutin:** komponen biaya yang dibayarkan secara berkala, seperti harga sewa bulanan.
- **Informasi belum dikonfirmasi:** komponen yang belum memiliki data pendukung tidak diasumsikan bernilai nol.

Estimasi merupakan alat bantu perencanaan. Pengguna tetap perlu mengonfirmasi rincian biaya kepada pengelola kos.

## 10. Sumber dan Batasan Data

Dataset KosMate berisi listing kos di sekitar Universitas Indonesia, Depok. Informasi listing dikumpulkan dari halaman properti publik, termasuk halaman listing Rukita.

Beberapa hal yang perlu diperhatikan:

- Informasi harga dan fasilitas dapat berubah sewaktu-waktu.
- Fasilitas tertentu mungkin hanya tersedia pada tipe kamar tertentu.
- Informasi yang tidak ditemukan atau belum dapat dipastikan tidak dianggap sebagai fakta.
- Status listing dari sumber publik tidak berarti ketersediaan kamar telah dikonfirmasi.
- Jarak yang ditampilkan mengikuti informasi sumber dan tidak selalu merupakan hasil pengukuran rute perjalanan.
- Pengguna disarankan memeriksa tautan sumber dan menghubungi pengelola secara langsung sebelum melakukan survei atau transaksi.


## 11. Tim Pengembang

Proyek ini dikerjakan oleh kelompok yang terdiri dari empat anggota:

| Anggota | Kontribusi |
|---|---|
| Hasan Alatas | 	Project Foundation & Data Management - membangun repository GitHub, menyusun struktur folder dan fondasi aplikasi Streamlit, merancang struktur dataset kos, serta mengembangkan fungsi pembacaan dan pengelolaan data.  |
| Aflah | 	Search & Filtering - mengembangkan fitur pencarian kos berdasarkan kata kunci, area, rentang harga, jarak, serta fitur penyaringan dan pengurutan listing. |
| Rainsa |  Matching & Comparison - mengembangkan logika KosMatch Score, sistem pencocokan preferensi pengguna, fitur perbandingan listing, serta kalkulasi estimasi biaya.  |
| Nanda |  Integration & UI/UX - mengintegrasikan modul-modul yang dikembangkan anggota kelompok, menyempurnakan antarmuka dan pengalaman pengguna, serta memastikan konsistensi tampilan dan alur aplikasi.  |

Setiap anggota diharapkan berkontribusi dalam pengembangan proyek. Riwayat pengerjaan dan kontribusi dapat dilihat melalui commit history repository GitHub.

## 12. Repository

**GitHub:** https://github.com/hasanalatas-stack/kosmate

---

*KosMate — Making the Search for Student Accommodation Simpler.*