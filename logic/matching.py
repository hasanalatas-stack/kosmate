"""Logika skor kecocokan listing untuk alur pencarian KosMate.

Skema data utama mengikuti Panduan Proyek KosMate:
harga_bulanan, deposit, biaya_listrik, biaya_lain, tipe_kamar,
kamar_mandi_dalam, furnished, wifi, AC, laundry, parkir, dapur,
keamanan, jarak_estimasi_km, jam_malam, akses_tamu, aturan_hewan,
last_updated, status_data.
"""

from datetime import date, datetime

WEIGHTS = {
    "budget": 0.35,
    "lokasi": 0.30,
    "fasilitas": 0.25,
    "aturan": 0.10,
}


def _to_number(value):
    """Mengubah nilai numerik; None/kosong/'belum tersedia' menjadi None."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.lower().replace("rp", "").replace(".", "").replace(",", ".").strip()
        if cleaned in {"belum tersedia", "tidak diketahui", "-", "none"}:
            return None
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def _truthy(value):
    if isinstance(value, bool):
        return value
    if value is None:
        return None
    if isinstance(value, str):
        v = value.strip().lower()
        if v in {"ya", "ada", "true", "tersedia", "yes"}:
            return True
        if v in {"tidak", "tidak ada", "false", "no"}:
            return False
    return None


def _score_budget(kos, preferensi):
    budget = _to_number(preferensi.get("budget_bulanan"))
    rent = _to_number(kos.get("harga_bulanan"))
    if budget is None or budget <= 0 or rent is None:
        return None, "Data budget atau harga bulanan belum tersedia."
    if rent <= budget:
        return 100.0, "Harga sewa berada dalam anggaran."
    # Skor turun secara bertahap saat harga melewati anggaran.
    score = max(0.0, 100.0 - ((rent - budget) / budget * 100.0))
    return score, "Harga sewa melebihi anggaran."


def _score_lokasi(kos, preferensi):
    max_distance = _to_number(preferensi.get("maks_jarak_km"))
    distance = _to_number(kos.get("jarak_estimasi_km"))
    preferred_area = preferensi.get("area_tujuan")
    kos_area = kos.get("area")

    distance_score = None
    area_score = None
    reasons = []

    if max_distance is not None and distance is not None:
        if distance <= max_distance:
            distance_score = 100.0
            reasons.append(f"Jarak {distance:g} km sesuai batas preferensi.")
        elif max_distance == 0:
            distance_score = 0.0
            reasons.append("Jarak kos melebihi batas preferensi.")
        else:
            distance_score = max(
                0.0,
                100.0 - ((distance - max_distance) / max_distance * 100.0)
            )
            reasons.append(f"Jarak {distance:g} km melebihi batas {max_distance:g} km.")

    if preferred_area and kos_area:
        area_score = 100.0 if str(preferred_area).strip().lower() == str(kos_area).strip().lower() else 0.0
        reasons.append(
            "Area kos sesuai dengan area tujuan." if area_score == 100.0
            else f"Lokasi kos berada di {kos_area}, bukan area prioritas {preferred_area}."
        )

    available = []
    if distance_score is not None:
        available.append((distance_score, 0.6 if area_score is not None else 1.0))
    if area_score is not None:
        available.append((area_score, 0.4 if distance_score is not None else 1.0))

    if not available:
        return None, "Jarak atau area belum cukup tersedia untuk dinilai."

    total_weight = sum(weight for _, weight in available)
    score = sum(value * weight for value, weight in available) / total_weight
    return score, " ".join(reasons)


def _score_facilities(kos, preferensi):
    wanted = preferensi.get("fasilitas_prioritas", []) or []
    if not wanted:
        return None, "Pengguna belum memilih fasilitas prioritas."
    
    facilities_data = kos.get("fasilitas") or {}
    known = []
    available = 0
    
    for facility in wanted:
        if facility == "kamar_mandi_dalam":
            value = _truthy(kos.get(facility))
        else:
            value = _truthy(facilities_data.get(facility))
        
        if value is not None:
            known.append((facility, value))
            if value:
                available += 1
    
    if not known:
        return None, "Informasi fasilitas yang diprioritaskan belum tersedia."
    
    score = available / len(wanted) * 100.0
    reason = (
        f"Fasilitas tersedia: {available} dari "
        f"{len(known)} data fasilitas yang diketahui."
    )
    
    unknown_count = len(wanted) - len(known)
    if unknown_count:
        reason += f" {unknown_count} fasilitas belum memiliki informasi."
    return score, reason


def _score_rules(kos, preferensi):
    desired = preferensi.get("aturan_diinginkan", {}) or {}
    
    if not desired:
        return None, "Pengguna belum menentukan aturan yang diinginkan."
    
    rules_data = kos.get("aturan") or {}
    checks = []

    for key, wanted in desired.items():
        actual = rules_data.get(key)

        if actual is None or actual == "":
            continue

        actual = str(actual).strip().lower()
        wanted = str(wanted).strip().lower()

        if key == "akses_tamu":
            if actual.startswith("boleh"):
                actual = "boleh"
            elif actual.startswith("terbatas"):
                actual = "terbatas"
            elif actual == "tidak boleh":
                actual = "tidak boleh"

        elif key == "aturan_hewan":
            if actual.startswith("boleh"):
                actual = "boleh"
            elif actual.startswith("tidak boleh"):
                actual = "tidak boleh"

        checks.append(actual == wanted)
    
    if not checks:
        return None, "Informasi aturan kos belum tersedia."
    
    score = sum(checks) / len(checks) * 100.0
    
    return score, (
        f"{sum(checks)} dari {len(checks)} " 
        "aturan yang diketahui sesuai."
    )

def hitung_kosmatch(kos, preferensi):
    """Menghasilkan skor 0-100, rincian komponen, alasan, dan data yang belum tersedia.

    Komponen yang tidak punya data tidak diberi nilai sempurna. Bobot komponen
    yang dapat dihitung dinormalisasi agar skor tetap berada pada skala 0-100.
    """
    evaluators = {
        "budget": _score_budget,
        "lokasi": _score_lokasi,
        "fasilitas": _score_facilities,
        "aturan": _score_rules,
    }
    components, reasons, missing = {}, [], []
    weighted_total = 0.0
    available_weight = 0.0

    for name, evaluator in evaluators.items():
        score, reason = evaluator(kos, preferensi)
        components[name] = score
        reasons.append(reason)
        if score is None:
            missing.append(name)
        else:
            weighted_total += score * WEIGHTS[name]
            available_weight += WEIGHTS[name]

    final_score = round(weighted_total / available_weight, 2) if available_weight else None
    return {
        "score": final_score,
        "components": components,
        "reasons": reasons,
        "missing_components": missing,
        "coverage": round(available_weight * 100, 1),
    }


def urutkan_berdasarkan_kecocokan(daftar_kos, preferensi):
    """Mengurutkan kos dengan skor tertinggi; kos tanpa skor diletakkan terakhir."""
    results = []
    for kos in daftar_kos:
        result = hitung_kosmatch(kos, preferensi)
        results.append({"kos": kos, "matching": result})
    return sorted(
        results,
        key=lambda item: (
            item["matching"]["score"] is not None,
            item["matching"]["score"] if item["matching"]["score"] is not None else -1,
        ),
        reverse=True,
    )
