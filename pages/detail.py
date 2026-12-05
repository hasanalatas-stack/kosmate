"""Halaman Detail Kos berdasarkan ID listing."""
import streamlit as st

from components.kos_card import render_kos_detail
from logic.data_loader import get_kos_by_id, load_kos

st.title("📄 Detail Kos")

try:
    kos_list = load_kos()
except Exception as exc:
    st.error(f"Gagal memuat dataset kos: {exc}")
    st.stop()

if not kos_list:
    st.info("Belum ada data kos tersedia.")
    st.stop()

ids = [k["id"] for k in kos_list]
default_id = st.session_state.get("selected_kos_id")
default_idx = ids.index(default_id) if default_id in ids else 0

kos_id_dipilih = st.selectbox("Pilih ID Listing Kos", options=ids, index=default_idx)
st.session_state["selected_kos_id"] = kos_id_dipilih

kos = get_kos_by_id(kos_id_dipilih, kos_list)
if kos is None:
    st.warning(f"Data kos dengan ID '{kos_id_dipilih}' tidak ditemukan.")
else:
    render_kos_detail(kos)
