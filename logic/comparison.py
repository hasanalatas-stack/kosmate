
"""Menyusun data perbandingan 2-3 listing kos."""

COMPARISON_FIELDS = [
    ("Nama kos", "nama_kos"),
    ("Area", "area"),
    ("Harga mulai dari", "harga_bulanan"),
    ("Jenis harga", "jenis_harga"),
    ("Deposit", "deposit"),
    ("Tipe kamar", "tipe_kamar"),
    ("Kamar mandi dalam", "kamar_mandi_dalam"),
    ("Furnished", "furnished"),
    ("Wi-Fi", "fasilitas.wifi"),
    ("AC", "fasilitas.ac"),
    ("Laundry", "fasilitas.laundry"),
    ("Parkir", "fasilitas.parkir"),
    ("Dapur", "fasilitas.dapur"),
    ("Keamanan", "fasilitas.keamanan"),
    ("Jarak estimasi (km)", "jarak_estimasi_km"),
    ("Jam malam", "aturan.jam_malam"),
    ("Akses tamu", "aturan.akses_tamu"),
    ("Aturan hewan", "aturan.aturan_hewan"),
    ("Terakhir diperbarui", "last_updated"),
    ("Status data", "status_data"),
    ("Sumber data", "sumber_data"),
]


def ambil_nilai(kos, key):
    """Mengambil nilai termasuk dari dictionary bersarang."""
    value = kos

    for bagian in key.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(bagian)

    return value


def buat_perbandingan(daftar_kos):
    """Mengembalikan baris tabel untuk 2 sampai 3 kos."""

    if not 2 <= len(daftar_kos) <= 3:
        raise ValueError("Pilih 2 sampai 3 kos untuk dibandingkan.")

    rows = []

    for label, key in COMPARISON_FIELDS:
        row = {"Informasi": label}

        for index, kos in enumerate(daftar_kos, start=1):
            value = ambil_nilai(kos, key)

            row[f"Kos {index}"] = (
                value if value not in (None, "") else "Belum tersedia"
            )

        rows.append(row)

    return rows
