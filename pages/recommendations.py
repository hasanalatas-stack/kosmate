"""Contoh fungsi UI Streamlit yang dapat dipanggil dari app.py/pages lain."""

import streamlit as st
import pandas as pd

from components.preference_form import render_preference_form
from logic.matching import urutkan_berdasarkan_kecocokan
from logic.comparison import buat_perbandingan
from logic.cost_calculator import hitung_biaya
from logic.data_loader import load_kos

def render_kosmatch(daftar_kos):
    st.header("KosMatch")
    preferensi = render_preference_form()
    if preferensi is not None:
        st.session_state["kosmate_preferensi"] = preferensi

    preferensi = st.session_state.get("kosmate_preferensi")
    if not preferensi:
        st.info("Isi dan simpan preferensi untuk melihat kecocokan kos.")
        return

    for item in urutkan_berdasarkan_kecocokan(daftar_kos, preferensi):
        kos = item["kos"]
        result = item["matching"]
        st.subheader(kos.get("nama_kos", "Kos tanpa nama"))
        if result["score"] is None:
            st.write("Skor belum dapat dihitung karena data belum mencukupi.")
        else:
            st.metric("KosMatch Score", f'{result["score"]}/100')
        st.caption(f'Kelengkapan komponen penilaian: {result["coverage"]}%')
        for reason in result["reasons"]:
            st.write(f"• {reason}")
        if result["missing_components"]:
            st.caption("Belum dapat dinilai: " + ", ".join(result["missing_components"]))
        st.divider()


def render_compare(daftar_kos):
    st.header("Bandingkan Kos")
    if len(daftar_kos) < 2:
        st.info("Dibutuhkan minimal dua listing untuk dibandingkan.")
        return
    options = list(range(len(daftar_kos)))
    selected = st.multiselect(
        "Pilih 2–3 kos",
        options=options,
        format_func=lambda i: daftar_kos[i].get("nama_kos", f"Kos {i+1}"),
        max_selections=3,
    )
    if len(selected) >= 2:
        rows = buat_perbandingan([daftar_kos[i] for i in selected])
        st.dataframe(pd.DataFrame(rows).set_index("Informasi"), use_container_width=True)
    else:
        st.caption("Pilih minimal dua kos.")


def render_cost_preview(kos):
    st.subheader("Total Cost Preview")
    result = hitung_biaya(kos)
    st.write("**Estimasi biaya awal**")
    if result["biaya_awal_total"] is None:
        st.write(f'Jumlah komponen yang diketahui: Rp{result["biaya_awal_diketahui"]:,.0f}')
        st.warning("Belum dapat menampilkan total pasti. Belum tersedia: " +
                   ", ".join(result["biaya_awal_belum_tersedia"]))
    else:
        st.metric("Total biaya awal", f'Rp{result["biaya_awal_total"]:,.0f}')

    st.write("**Estimasi biaya bulanan**")
    if result["biaya_bulanan_total"] is None:
        st.write(f'Jumlah komponen yang diketahui: Rp{result["biaya_bulanan_diketahui"]:,.0f}')
        st.warning("Belum dapat menampilkan total pasti. Belum tersedia: " +
                   ", ".join(result["biaya_bulanan_belum_tersedia"]))
    else:
        st.metric("Total biaya bulanan", f'Rp{result["biaya_bulanan_total"]:,.0f}')
    st.caption(f'Periode sewa: {result["periode_sewa"]}. Nilai yang belum diketahui tidak dianggap Rp0.')


def render_status_informasi(kos):
    st.subheader("Status Informasi")
    st.write("Terakhir diperbarui:", kos.get("last_updated") or "Belum tersedia")
    st.write("Status data:", kos.get("status_data") or "Belum diverifikasi")

try:
    daftar_kos = load_kos()
except Exception as exc:
    st.error(f"Gagal memuat dataset kos: {exc}")
    st.stop()

st.title("⭐ Rekomendasi KosMate")

render_kosmatch(daftar_kos)

st.divider()

render_compare(daftar_kos)

st.divider()

st.header("Informasi Biaya dan Data Kos")

pilihan = st.selectbox(
    "Pilih kos untuk melihat rincian biaya",
    options=range(len(daftar_kos)),
    format_func=lambda i: daftar_kos[i].get(
        "nama_kos", f"Kos {i+1}"
    )
)

kos_terpilih = daftar_kos[pilihan]

render_cost_preview(kos_terpilih)

render_status_informasi(kos_terpilih)