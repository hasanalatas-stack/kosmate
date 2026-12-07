import streamlit as st

from logic.cost_calculator import hitung_biaya
from logic.data_loader import format_rupiah, load_kos
from ui import components as ui

kos_list = load_kos()
ui.render(st, ui.page_head("Buat keputusan dengan percaya diri", "Bandingkan pilihan kos",
          "Lihat harga, lokasi, kamar, dan fasilitas dalam satu tampilan. Data yang belum dipastikan tidak dianggap tersedia.",
          "scale"))


if "_pending_cmp" in st.session_state:
    st.session_state["cmp_sel"] = st.session_state.pop("_pending_cmp")
elif "cmp_sel" in st.session_state:
    st.session_state["cmp_sel"] = st.session_state["cmp_sel"]  # pertahankan pilihan antar halaman


def _quick_pick():
    cheapest = sorted(range(len(kos_list)), key=lambda i: kos_list[i].get("harga_bulanan") or float("inf"))[:3]
    st.session_state["cmp_sel"] = cheapest


with st.container(border=True):
    ui.render(st, ui.panel("Pilih kos yang ingin dibandingkan", "list", ""))
    selected = st.multiselect(
        "Pilih 2–3 kos untuk dibandingkan",
        options=list(range(len(kos_list))),
        format_func=lambda i: f"{kos_list[i]['nama_kos']} · {kos_list[i].get('area') or ''}",
        max_selections=3,
        key="cmp_sel",
        placeholder="Ketik nama kos yang ingin dibandingkan...",
    )
    st.button("Coba 3 harga terendah", on_click=_quick_pick, icon=":material/bolt:")

if len(selected) >= 2:
    chosen = [kos_list[i] for i in selected]
    cols = st.columns(len(chosen), gap="medium")
    for col, kos in zip(cols, chosen):
        with col:
            with st.container(border=True):
                ui.render(st, ui.compare_head(kos))
                prefix = "Mulai dari " if kos.get("jenis_harga") == "mulai_dari" else ""
                ui.render(st, f'<div class="kc-price"><small>{ui.e(prefix)}</small>{ui.e(format_rupiah(kos.get("harga_bulanan")))}<span>/ bulan</span></div>')
                if kos.get("sumber_url"):
                    st.link_button("Lihat sumber listing", kos["sumber_url"], use_container_width=True,
                                   icon=":material/open_in_new:")

    ui.render(st, ui.section("Perbandingan", "Informasi berdampingan", "Sel yang disorot menandai nilai terbaik di antara pilihanmu.", "scale"))
    ui.render(st, ui.compare_table(chosen))

    ui.render(st, ui.section("Estimasi biaya", "Berapa yang perlu disiapkan?", "", "wallet"))
    cost_cols = st.columns(len(chosen), gap="medium")
    for col, kos in zip(cost_cols, chosen):
        result = hitung_biaya(kos)
        with col:
            with st.container(border=True):
                ui.render(st, ui.cost_card(kos, result))
else:
    ui.render(st, ui.empty_state("Pilih minimal dua listing",
              "Tabel perbandingan dan estimasi biaya akan muncul setelah kamu memilih 2–3 kos. Coba tombol di atas untuk contoh cepat.", "scale"))

ui.render(st, ui.note("Catatan biaya:", "KosMate tidak menganggap data kosong sebagai Rp0. Harga mulai dari juga bukan harga final untuk semua tipe kamar. Konfirmasi rincian biaya dan ketersediaan kepada pengelola."))
