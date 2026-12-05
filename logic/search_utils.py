"""Utilitas pencarian, penyaringan (filter), dan pengurutan (sorting) listing kos."""
from typing import Any, Optional

FASILITAS_LABELS = {
    "wifi": "WiFi",
    "ac": "AC",
    "laundry": "Laundry",
    "parkir": "Parkir",
    "dapur": "Dapur",
    "keamanan": "Keamanan",
}


def validasi_rentang_harga(
    harga_min: Optional[int], harga_maks: Optional[int]
) -> Optional[str]:
    """Kembalikan pesan error jika harga_min > harga_maks, atau None jika valid."""
    if harga_min is not None and harga_maks is not None and harga_min > harga_maks:
        return "Harga minimum tidak boleh lebih besar dari harga maksimum."
    return None


def filter_kos(
    kos_list: list[dict[str, Any]],
    keyword: str = "",
    area_terpilih: Optional[list[str]] = None,
    harga_min: Optional[int] = None,
    harga_maks: Optional[int] = None,
    fasilitas_wajib: Optional[list[str]] = None,
    tipe_kamar: str = "Semua",
    jam_malam_terpilih: Optional[list[str]] = None,
    gender_terpilih: str = "Semua",
    hewan_terpilih: str = "Semua",
) -> list[dict[str, Any]]:
    """Saring daftar kos berdasarkan keyword, area, harga, fasilitas, tipe kamar, dan aturan."""
    if validasi_rentang_harga(harga_min, harga_maks) is not None:
        return []

    kw = (keyword or "").strip().lower()
    areas = set(area_terpilih or [])
    fas_wajib = fasilitas_wajib or []
    jam_malam_set = set(jam_malam_terpilih or [])

    hasil: list[dict[str, Any]] = []
    for kos in kos_list:
        # 1. Pencarian keyword (nama kos, area, alamat, deskripsi, catatan akses)
        if kw:
            teks_cari = " ".join(
                str(kos.get(field) or "")
                for field in (
                    "id",
                    "nama_kos",
                    "area",
                    "alamat_ringkas",
                    "deskripsi",
                    "kampus_tujuan",
                    "catatan_akses",
                )
            ).lower()
            if kw not in teks_cari:
                continue

        # 2. Filter area
        if areas and kos.get("area") not in areas:
            continue

        # 3. Filter rentang harga bulanan
        harga = kos.get("harga_bulanan")
        if harga_min is not None:
            if harga is None or int(harga) < harga_min:
                continue
        if harga_maks is not None:
            if harga is None or int(harga) > harga_maks:
                continue

        # 4. Filter fasilitas wajib (semua fasilitas yang dipilih harus True)
        fas_data = kos.get("fasilitas") or {}
        if fas_wajib and not all(fas_data.get(k) is True for k in fas_wajib):
            continue

        # 5. Filter tipe kamar
        if tipe_kamar and tipe_kamar != "Semua":
            if (kos.get("tipe_kamar") or "").lower() != tipe_kamar.lower():
                continue

        # 6. Filter aturan
        aturan = kos.get("aturan") or {}
        if jam_malam_set and aturan.get("jam_malam") not in jam_malam_set:
            continue

        if gender_terpilih and gender_terpilih != "Semua":
            gender_kos = aturan.get("khusus_gender")
            if gender_terpilih == "Campur / Tidak disebut":
                if gender_kos not in (None, "", "Putra/Putri"):
                    continue
            else:
                if gender_kos != gender_terpilih:
                    continue

        if hewan_terpilih and hewan_terpilih != "Semua":
            if aturan.get("aturan_hewan") != hewan_terpilih:
                continue

        hasil.append(kos)

    return hasil


def sort_kos(
    kos_list: list[dict[str, Any]], sort_by: str = "Harga Termurah"
) -> list[dict[str, Any]]:
    """Urutkan daftar kos tanpa mengubah list asli. Nilai None diletakkan di akhir."""
    salinan = list(kos_list)

    if sort_by == "Harga Termurah":
        return sorted(
            salinan,
            key=lambda k: (
                k.get("harga_bulanan") is None,
                int(k.get("harga_bulanan") or 0),
                str(k.get("nama_kos") or ""),
            ),
        )
    if sort_by == "Harga Termahal":
        return sorted(
            salinan,
            key=lambda k: (
                k.get("harga_bulanan") is None,
                -(int(k.get("harga_bulanan") or 0)),
                str(k.get("nama_kos") or ""),
            ),
        )
    if sort_by == "Area (A-Z)":
        return sorted(
            salinan,
            key=lambda k: (
                not bool(k.get("area")),
                str(k.get("area") or "").lower(),
                int(k.get("harga_bulanan") or 0),
            ),
        )
    if sort_by == "Jarak Terdekat":
        return sorted(
            salinan,
            key=lambda k: (
                k.get("jarak_estimasi_km") is None,
                float(k.get("jarak_estimasi_km") or 0.0),
                str(k.get("nama_kos") or ""),
            ),
        )

    return salinan
