"""Utilitas pencarian, penyaringan, dan pengurutan listing kos."""
from difflib import SequenceMatcher
from typing import Any, Optional

FASILITAS_LABELS = {
    "wifi": "Wi-Fi",
    "ac": "AC",
    "laundry": "Laundry",
    "parkir": "Parkir",
    "dapur": "Dapur",
    "keamanan": "Keamanan",
    "kamar_mandi_dalam": "Kamar mandi dalam",
}

ALIASES = {
    "pocin": "pondok cina",
    "kutek": "kukusan",
    "ui depok": "universitas indonesia",
    "stasiun ui": "universitas indonesia",
}


def validasi_rentang_harga(harga_min: Optional[int], harga_maks: Optional[int]) -> Optional[str]:
    if harga_min is not None and harga_maks is not None and harga_min > harga_maks:
        return "Harga minimum tidak boleh lebih besar dari harga maksimum."
    return None


def _teks_listing(kos: dict[str, Any]) -> str:
    fields = ("id", "nama_kos", "area", "alamat_ringkas", "deskripsi",
              "kampus_tujuan", "catatan_akses", "sumber_data")
    return " ".join(str(kos.get(field) or "") for field in fields).lower()


def _cocok_keyword(keyword: str, teks: str) -> bool:
    """Semua kata kunci harus cocok; toleransi typo ringan untuk kata >= 4 huruf."""
    query = keyword.strip().lower()
    if not query:
        return True

    tokens = []
    for token in query.split():
        if token in ALIASES:
            tokens.extend(ALIASES[token].split())
        else:
            tokens.append(token)
    words = set(teks.replace(",", " ").replace(".", " ").split())

    for token in tokens:
        if token in teks:
            continue
        if len(token) >= 4 and any(
            SequenceMatcher(None, token, word).ratio() >= 0.78
            for word in words if len(word) >= 4
        ):
            continue
        return False
    return True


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
    jarak_maks: Optional[float] = None,
) -> list[dict[str, Any]]:
    if validasi_rentang_harga(harga_min, harga_maks):
        return []

    areas = set(area_terpilih or [])
    fas_wajib = fasilitas_wajib or []
    jam_malam_set = set(jam_malam_terpilih or [])
    hasil = []

    for kos in kos_list:
        if keyword and not _cocok_keyword(keyword, _teks_listing(kos)):
            continue

        if areas and kos.get("area") not in areas:
            continue

        harga = kos.get("harga_bulanan")
        if harga_min is not None and (harga is None or int(harga) < harga_min):
            continue
        if harga_maks is not None and (harga is None or int(harga) > harga_maks):
            continue

        fasilitas = kos.get("fasilitas") or {}
        if fas_wajib and not all(fasilitas.get(k) is True for k in fas_wajib):
            continue

        if tipe_kamar and tipe_kamar != "Semua":
            if (kos.get("tipe_kamar") or "").lower() != tipe_kamar.lower():
                continue

        aturan = kos.get("aturan") or {}
        if jam_malam_set and aturan.get("jam_malam") not in jam_malam_set:
            continue

        if gender_terpilih != "Semua":
            gender = aturan.get("khusus_gender")
            if gender_terpilih == "Campur / Tidak disebut":
                if gender not in (None, "", "Putra/Putri"):
                    continue
            elif gender != gender_terpilih:
                continue

        if hewan_terpilih != "Semua" and aturan.get("aturan_hewan") != hewan_terpilih:
            continue

        distance = kos.get("jarak_estimasi_km")
        if jarak_maks is not None and (distance is None or float(distance) > jarak_maks):
            continue

        hasil.append(kos)

    return hasil


def sort_kos(kos_list: list[dict[str, Any]], sort_by: str = "Harga Termurah") -> list[dict[str, Any]]:
    salinan = list(kos_list)
    if sort_by == "Harga Termahal":
        return sorted(salinan, key=lambda k: (k.get("harga_bulanan") is None,
            -(int(k.get("harga_bulanan") or 0)), str(k.get("nama_kos") or "")))
    if sort_by == "Area (A-Z)":
        return sorted(salinan, key=lambda k: (not bool(k.get("area")),
            str(k.get("area") or "").lower(), int(k.get("harga_bulanan") or 0)))
    if sort_by == "Jarak Terdekat":
        return sorted(salinan, key=lambda k: (k.get("jarak_estimasi_km") is None,
            float(k.get("jarak_estimasi_km") or 0), str(k.get("nama_kos") or "")))
    return sorted(salinan, key=lambda k: (k.get("harga_bulanan") is None,
        int(k.get("harga_bulanan") or 0), str(k.get("nama_kos") or "")))
