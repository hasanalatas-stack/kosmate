"""Halaman Explore / Search KosMate (Tahap 2 - Aflah)."""
import streamlit as st

from components.filters import render_filter_controls, reset_filter_state
from components.kos_card import render_kos_card, render_kos_detail
from logic.data_loader import get_kos_by_id, load_kos
from logic.search_utils import filter_kos, sort_kos, validasi_rentang_harga

st.title("🔎 Explore / Search Kos")
st.caption("Menampilkan data demo KosMate. Gunakan pencarian, filter, dan pengurutan di bawah.")

try:
    kos_list = load_kos()
except Exception as exc:
    st.error(f"Gagal memuat dataset kos: {exc}")
    st.stop()

# Jika pengguna sedang melihat detail satu listing
selected_id = st.session_state.get("selected_kos_id")
if selected_id:
    kos_detail = get_kos_by_id(selected_id, kos_list)
    if st.button("← Kembali ke Daftar Kos"):
        st.session_state.pop("selected_kos_id", None)
        st.rerun()

    if kos_detail is None:
        st.warning(f"Listing dengan ID '{selected_id}' tidak ditemukan.")
    else:
        render_kos_detail(kos_detail)
    st.stop()


def _buka_detail(kos_id: str) -> None:
    st.session_state["selected_kos_id"] = kos_id
    st.rerun()


filter_params = render_filter_controls(kos_list)

error_harga = validasi_rentang_harga(
    filter_params["harga_min"], filter_params["harga_maks"]
)
if error_harga:
    st.error(error_harga)
    if st.button("Reset Filter", key="reset_invalid_price"):
        reset_filter_state(kos_list)
        st.rerun()
    st.stop()

hasil_filter = filter_kos(
    kos_list=kos_list,
    keyword=filter_params["keyword"],
    area_terpilih=filter_params["area_terpilih"],
    harga_min=filter_params["harga_min"],
    harga_maks=filter_params["harga_maks"],
    fasilitas_wajib=filter_params["fasilitas_wajib"],
    tipe_kamar=filter_params["tipe_kamar"],
    jam_malam_terpilih=filter_params["jam_malam_terpilih"],
    gender_terpilih=filter_params["gender_terpilih"],
    hewan_terpilih=filter_params["hewan_terpilih"],
)
hasil_akhir = sort_kos(hasil_filter, sort_by=filter_params["sort_by"])

st.markdown(f"**Menampilkan {len(hasil_akhir)} dari {len(kos_list)} kos demo**")

if not hasil_akhir:
    st.warning("Tidak ada kos yang cocok dengan kriteria pencarian atau filter saat ini.")
    if st.button("Reset Filter", key="reset_empty_state"):
        reset_filter_state(kos_list)
        st.rerun()
    st.stop()

# Tampilkan kartu dalam grid 2 kolom agar nyaman di desktop maupun layar sempit
jumlah_kolom = 2
for i in range(0, len(hasil_akhir), jumlah_kolom):
    cols = st.columns(jumlah_kolom)
    for idx, kos in enumerate(hasil_akhir[i : i + jumlah_kolom]):
        with cols[idx]:
            render_kos_card(kos, on_select_detail=_buka_detail)
