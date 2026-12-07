"""Pemuatan, validasi, dan pemformatan data listing KosMate.

Nilai yang tidak diketahui disimpan sebagai None (bukan 0 atau False).
Antarmuka harus menampilkan status belum dikonfirmasi untuk data yang kosong.
"""
import json
from pathlib import Path
from typing import Any, Optional

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "kos.json"
BELUM_TERSEDIA = "Belum tersedia"
REQUIRED_FIELDS = ("id", "nama_kos", "area", "harga_bulanan", "sumber_url")

STATUS_LABEL = {
    "sumber_publik_perlu_konfirmasi": "Sumber publik • perlu konfirmasi",
}


def load_kos(path: Path = DATA_PATH) -> list[dict]:
    """Baca dataset kos dan validasi dasar (field wajib, ID unik)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("kos.json harus berisi list listing.")
    seen = set()
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Setiap listing harus berupa object/dictionary.")
        missing = [k for k in REQUIRED_FIELDS if k not in item]
        if missing:
            raise ValueError(f"Listing {item.get('id', '?')} kekurangan field: {missing}")
        if item["id"] in seen:
            raise ValueError(f"ID listing duplikat: {item['id']}")
        if item.get("harga_bulanan") is not None and int(item["harga_bulanan"]) < 0:
            raise ValueError(f"Harga listing {item['id']} tidak boleh negatif.")
        seen.add(item["id"])
    return data


def get_kos_by_id(kos_id: str, data: Optional[list[dict]] = None) -> Optional[dict]:
    for item in data if data is not None else load_kos():
        if item["id"] == kos_id:
            return item
    return None


def format_rupiah(nilai: Any) -> str:
    if nilai is None:
        return BELUM_TERSEDIA
    return "Rp " + f"{int(nilai):,}".replace(",", ".")


def format_ya_tidak(nilai: Optional[bool]) -> str:
    if nilai is None:
        return "Belum dikonfirmasi"
    return "Ya" if nilai else "Tidak"


def label_status(status: Optional[str]) -> str:
    return STATUS_LABEL.get(status or "", BELUM_TERSEDIA)


def format_deposit(kos: dict[str, Any]) -> str:
    """Format deposit numeric or explanatory note without inventing a value."""
    if kos.get("deposit") is not None:
        return format_rupiah(kos.get("deposit"))
    return kos.get("deposit_keterangan") or "Belum dikonfirmasi"
