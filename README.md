# KosMate Revised 2.0

KosMate adalah aplikasi pencarian kos di sekitar Universitas Indonesia (UI) Depok.

## Fitur
- Beranda dengan akses cepat ke pencarian.
- Pencarian listing berdasarkan kata kunci, area, rentang harga, dan jarak.
- Prioritas kecocokan yang hanya dihitung setelah pengguna memilih kriteria.
- Penjelasan komponen skor dan cakupan data.
- Kartu listing dengan foto dari sumber publik jika tersedia.
- Detail kos, perbandingan 2–3 listing, dan estimasi biaya.
- Nilai yang tidak diketahui ditampilkan sebagai **Belum dikonfirmasi**, bukan dianggap tidak ada atau bernilai nol.

## Tampilan (UI/UX)
- Mode **Terang / Gelap / Otomatis** dan **5 palet warna** (Zamrud, Samudra, Senja, Ametis, Mawar) dipilih dari kartu "Tampilan" di sidebar (segmented control + lingkaran warna); pilihan tersimpan di URL.
- Ikon SVG kustom (`ui/icons.py`), kartu listing grid/daftar, hero berilustrasi, tabel perbandingan dengan penanda nilai terbaik.
- Gaya ada di `ui/style.css`, warna tema di `ui/theme.py`, pembangun HTML di `ui/components.py`.

## Menjalankan aplikasi

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Menjalankan pengujian logika

```bash
python -m pip install pytest
python -m pytest -q
```

## Catatan data
Dataset memuat listing di sekitar UI Depok. Sebagian detail fasilitas, deposit, dan aturan sudah diisi berdasarkan halaman listing properti yang bersangkutan. Data harga dan fasilitas dapat berubah serta beberapa fasilitas berlaku hanya untuk tipe kamar tertentu. Periksa tautan sumber dan konfirmasi langsung kepada pengelola sebelum survei atau transaksi.

Menambah foto sendiri: taruh file di `assets/foto/` dengan nama `<ID listing>.jpg` (mis. `KOS-007.jpg`; tambahan `KOS-007_2.jpg`), atau tulis nama filenya di kolom `foto` pada `data/kos.json`. Foto langsung muncul di kartu, detail, dan perbandingan.

Foto properti dari sumber publik berasal dari URL gambar yang disediakan pada halaman listing publik Rukita. Jika foto tidak tersedia untuk listing tertentu, aplikasi menampilkan placeholder, bukan foto properti lain.

Lihat `AUDIT.md` untuk ringkasan perubahan dan batasan data.
