import streamlit as st

from components.kos_card import render_kos_grid
from logic.data_loader import format_rupiah, load_kos
from ui import components as ui
from ui.icons import icon

kos_list = load_kos()
prices = [k["harga_bulanan"] for k in kos_list if k.get("harga_bulanan") is not None]
dists = [k["jarak_estimasi_km"] for k in kos_list if k.get("jarak_estimasi_km") is not None]
areas = sorted({k.get("area") for k in kos_list if k.get("area")})

ui.render(st, ui.hero(len(kos_list), min(dists) if dists else None))

ui.render(st, ui.stat_tiles([
    ("home", str(len(kos_list)), "Listing terdata"),
    ("pin", str(len(areas)), "Area sekitar UI"),
    ("wallet", format_rupiah(min(prices)) if prices else "Belum tersedia", "Harga mulai terendah"),
    ("route", f"{min(dists):.2f} km" if dists else "Belum tersedia", "Terdekat dari UI"),
]))
st.caption("Ringkasan berdasarkan listing pada sumber publik, bukan jaminan kamar masih tersedia.")

ui.render(st, ui.section("Cara kerja", "Tiga langkah menuju kos impian",
                         "Dari mencari sampai survei, semuanya jelas dan tidak menebak-nebak.", "bolt"))
ui.render(st, ui.steps())

ui.render(st, ui.section("Area pencarian", "Fokus di sekitar kampus",
                         "Pilih area favoritmu dan lihat listing yang tersedia.", "pin"))
notes = {"Kukusan": "Akses Kukusan dan gerbang belakang kampus; banyak pilihan kos dan hunian modern.",
         "Pondok Cina": "Kawasan Margonda dan sekitar Stasiun UI dengan akses transportasi yang mudah."}
area_cols = st.columns(max(1, len(areas)), gap="medium")
for i, (col, area) in enumerate(zip(area_cols, areas)):
    items = [k for k in kos_list if k.get("area") == area]
    ap = [k["harga_bulanan"] for k in items if k.get("harga_bulanan") is not None]
    ad = [k["jarak_estimasi_km"] for k in items if k.get("jarak_estimasi_km") is not None]
    with col:
        with st.container(border=True):
            ui.render(st, ui.area_card(area, notes.get(area, "Listing kos di sekitar kampus UI."), len(items),
                                       min(ap) if ap else None, max(ap) if ap else None,
                                       min(ad) if ad else None, alt=bool(i % 2)))
            if st.button(f"Jelajahi {area}", key=f"area_{area}", use_container_width=True,
                         icon=":material/arrow_forward:"):
                st.session_state["_pending_area"] = [area]
                st.session_state.pop("selected_kos_id", None)
                st.session_state["_pending_keyword"] = ""
                st.switch_page("pages/search.py")

ui.render(st, ui.section("Pilihan awal", "Rekomendasi untuk memulai",
                         "Urutkan menurut yang paling kamu butuhkan.", "sparkle"))
tabs = st.tabs(["Harga terendah", "Paling dekat kampus", "Fasilitas terlengkap"])
sorters = [
    ("murah", lambda k: k.get("harga_bulanan") or float("inf")),
    ("dekat", lambda k: k.get("jarak_estimasi_km") if k.get("jarak_estimasi_km") is not None else float("inf")),
    ("lengkap", lambda k: (-ui.completeness(k), k.get("harga_bulanan") or float("inf"))),
]
for tab, (name, fn) in zip(tabs, sorters):
    with tab:
        picks = sorted(kos_list, key=fn)[:3]
        render_kos_grid([{"kos": k} for k in picks], columns=3, key_prefix=f"home_{name}_", show_rank=True)

ui.render(st, ui.note("Catatan transparansi:",
    "Harga yang tampil adalah harga mulai dari pada halaman sumber. Detail kamar, fasilitas, biaya tambahan, dan "
    "ketersediaan bisa berubah. Selalu buka sumber listing dan konfirmasi langsung sebelum mengambil keputusan."))
