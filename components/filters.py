"""Komponen UI untuk pencarian, filter, dan sorting listing kos."""
from typing import Any
import streamlit as st

from logic.data_loader import format_rupiah
from logic.search_utils import FASILITAS_LABELS

DEFAULT_FILTER_STATE = {
    "search_keyword": "",
    "search_areas": [],
    "search_harga_min": 0,
    "search_harga_maks": 5_000_000,
    "search_fasilitas": [],
    "search_tipe_kamar": "Semua",
    "search_jam_malam": [],
    "search_gender": "Semua",
    "search_hewan": "Semua",
    "search_sort_by": "Harga Termurah",
}


def init_filter_state(kos_list: list[dict[str, Any]]) -> None:
    """Inisialisasi state filter di st.session_state jika belum ada."""
    harga_valid = [int(k["harga_bulanan"]) for k in kos_list if k.get("harga_bulanan") is not None]
    max_data = max(harga_valid) if harga_valid else 5_000_000

    if "search_harga_maks" not in st.session_state:
        st.session_state["search_harga_maks"] = max_data

    # Sinkronkan query_awal dari halaman Home bila ada
    if st.session_state.get("query_awal") and "search_keyword" not in st.session_state:
        st.session_state["search_keyword"] = st.session_state["query_awal"]

    for key, default_val in DEFAULT_FILTER_STATE.items():
        if key not in st.session_state:
            st.session_state[key] = list(default_val) if isinstance(default_val, list) else default_val

    # Jika ada kata kunci dari Home setelah state sudah ada
    if st.session_state.get("query_awal"):
        st.session_state["search_keyword"] = st.session_state.pop("query_awal")


def reset_filter_state(kos_list: list[dict[str, Any]]) -> None:
    """Kembalikan seluruh nilai filter dan sorting ke awal."""
    harga_valid = [int(k["harga_bulanan"]) for k in kos_list if k.get("harga_bulanan") is not None]
    max_data = max(harga_valid) if harga_valid else 5_000_000

    st.session_state["search_keyword"] = ""
    st.session_state["search_areas"] = []
    st.session_state["search_harga_min"] = 0
    st.session_state["search_harga_maks"] = max_data
    st.session_state["search_fasilitas"] = []
    st.session_state["search_tipe_kamar"] = "Semua"
    st.session_state["search_jam_malam"] = []
    st.session_state["search_gender"] = "Semua"
    st.session_state["search_hewan"] = "Semua"
    st.session_state["search_sort_by"] = "Harga Termurah"


def render_filter_controls(kos_list: list[dict[str, Any]]) -> dict[str, Any]:
    """Render form pencarian, filter, dan sorting; kembalikan nilai filter aktif."""
    init_filter_state(kos_list)

    areas_tersedia = sorted(
        {str(k["area"]) for k in kos_list if k.get("area")}
    )
    tipe_tersedia = ["Semua"] + sorted(
        {str(k["tipe_kamar"]) for k in kos_list if k.get("tipe_kamar")}
    )
    jam_malam_tersedia = sorted(
        {
            str((k.get("aturan") or {})["jam_malam"])
            for k in kos_list
            if (k.get("aturan") or {}).get("jam_malam")
        }
    )
    gender_tersedia = ["Semua", "Putri", "Putra", "Putra/Putri", "Campur / Tidak disebut"]
    hewan_tersedia = ["Semua"] + sorted(
        {
            str((k.get("aturan") or {})["aturan_hewan"])
            for k in kos_list
            if (k.get("aturan") or {}).get("aturan_hewan")
        }
    )

    col_cari, col_sort, col_reset = st.columns([4, 2, 1.5])
    with col_cari:
        st.text_input(
            "Cari nama kos, area, kampus, atau kata kunci",
            key="search_keyword",
            placeholder="Contoh: Melati, Babakan Raya, Dramaga...",
        )
    with col_sort:
        st.selectbox(
            "Urutkan berdasarkan",
            options=["Harga Termurah", "Harga Termahal", "Area (A-Z)", "Jarak Terdekat"],
            key="search_sort_by",
        )
    with col_reset:
        st.write("")
        st.write("")
        if st.button("Reset Filter", use_container_width=True):
            reset_filter_state(kos_list)
            st.rerun()

    with st.expander("Filter Lanjutan (Harga, Fasilitas, Tipe Kamar, Aturan)", expanded=True):
        col_h1, col_h2, col_area = st.columns(3)
        with col_h1:
            st.number_input(
                "Harga Minimum / bulan (Rp)",
                min_value=0,
                step=50_000,
                key="search_harga_min",
            )
        with col_h2:
            st.number_input(
                "Harga Maksimum / bulan (Rp)",
                min_value=0,
                step=50_000,
                key="search_harga_maks",
            )
        with col_area:
            st.multiselect(
                "Area / Lokasi",
                options=areas_tersedia,
                key="search_areas",
                placeholder="Semua area",
            )

        st.multiselect(
            "Fasilitas Wajib",
            options=list(FASILITAS_LABELS.keys()),
            format_func=lambda k: FASILITAS_LABELS[k],
            key="search_fasilitas",
            placeholder="Pilih fasilitas",
        )

        col_a1, col_a2, col_a3, col_a4 = st.columns(4)
        with col_a1:
            st.selectbox("Tipe Kamar", options=tipe_tersedia, key="search_tipe_kamar")
        with col_a2:
            st.multiselect(
                "Jam Malam",
                options=jam_malam_tersedia,
                key="search_jam_malam",
                placeholder="Semua jam malam",
            )
        with col_a3:
            st.selectbox("Ketentuan Gender", options=gender_tersedia, key="search_gender")
        with col_a4:
            st.selectbox("Aturan Hewan", options=hewan_tersedia, key="search_hewan")

    st.caption(
        f"Rentang harga dipilih: {format_rupiah(st.session_state['search_harga_min'])} "
        f"s.d. {format_rupiah(st.session_state['search_harga_maks'])}"
    )

    return {
        "keyword": st.session_state["search_keyword"],
        "area_terpilih": st.session_state["search_areas"],
        "harga_min": st.session_state["search_harga_min"],
        "harga_maks": st.session_state["search_harga_maks"],
        "fasilitas_wajib": st.session_state["search_fasilitas"],
        "tipe_kamar": st.session_state["search_tipe_kamar"],
        "jam_malam_terpilih": st.session_state["search_jam_malam"],
        "gender_terpilih": st.session_state["search_gender"],
        "hewan_terpilih": st.session_state["search_hewan"],
        "sort_by": st.session_state["search_sort_by"],
    }
