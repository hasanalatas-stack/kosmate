
"""Kalkulator estimasi biaya awal dan bulanan KosMate."""


def _number(value):
    """Mengubah nilai menjadi angka, atau None jika tidak tersedia."""
    if value is None or value == "":
        return None

    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, str):
        cleaned = (
            value.lower()
            .replace("rp", "")
            .replace(".", "")
            .replace(",", ".")
            .strip()
        )

        if cleaned in {
            "belum tersedia",
            "tidak diketahui",
            "-",
            "none",
        }:
            return None

        try:
            return float(cleaned)
        except ValueError:
            return None

    return None


def hitung_biaya(kos):
    """Menghitung estimasi biaya awal dan bulanan."""

    rent = _number(kos.get("harga_bulanan"))
    deposit = _number(kos.get("deposit"))

    # Biaya listrik berada di dalam dictionary.
    listrik_data = kos.get("biaya_listrik") or {}

    if listrik_data.get("termasuk_dalam_sewa") is True:
        listrik = 0.0
    else:
        listrik = _number(
            listrik_data.get("estimasi_bulanan")
        )

    # Biaya lain dipisahkan berdasarkan jenisnya.
    biaya_lain = kos.get("biaya_lain") or []

    biaya_awal_lain = 0.0
    biaya_bulanan_lain = 0.0
    biaya_awal_missing = False
    biaya_bulanan_missing = False

    for item in biaya_lain:
        jumlah = _number(item.get("jumlah"))
        jenis = item.get("jenis")

        if jenis == "awal":
            if jumlah is None:
                biaya_awal_missing = True
            else:
                biaya_awal_lain += jumlah

        elif jenis == "bulanan":
            if jumlah is None:
                biaya_bulanan_missing = True
            else:
                biaya_bulanan_lain += jumlah

    initial_parts = {
        "Sewa periode pertama": rent,
        "Deposit": deposit,
        "Biaya awal lain": (
            None if biaya_awal_missing else biaya_awal_lain
        ),
    }

    monthly_parts = {
        "Sewa bulanan": rent,
        "Listrik": listrik,
        "Biaya rutin lain": (
            None if biaya_bulanan_missing else biaya_bulanan_lain
        ),
    }

    initial_known = sum(
        value for value in initial_parts.values()
        if value is not None
    )

    monthly_known = sum(
        value for value in monthly_parts.values()
        if value is not None
    )

    initial_missing = [
        key for key, value in initial_parts.items()
        if value is None
    ]

    monthly_missing = [
        key for key, value in monthly_parts.items()
        if value is None
    ]

    return {
        "biaya_awal_diketahui": initial_known,
        "biaya_awal_total": (
            None if initial_missing else initial_known
        ),
        "biaya_awal_rincian": initial_parts,
        "biaya_awal_belum_tersedia": initial_missing,

        "biaya_bulanan_diketahui": monthly_known,
        "biaya_bulanan_total": (
            None if monthly_missing else monthly_known
        ),
        "biaya_bulanan_rincian": monthly_parts,
        "biaya_bulanan_belum_tersedia": monthly_missing,

        "periode_sewa": kos.get("periode_sewa", "bulanan"),
    }
