"""Entry point KosMate."""
from pathlib import Path

import streamlit as st

from logic.data_loader import format_rupiah, load_kos
from ui import theme
from ui.components import render
from ui.icons import icon

ASSETS = Path(__file__).parent / "assets"
FAVICON = ASSETS / "favicon.png"

st.set_page_config(
    page_title="KosMate | Cari Kos Dekat UI",
    page_icon=str(FAVICON) if FAVICON.exists() else ":material/home_pin:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---- Preferensi tampilan (bertahan saat refresh lewat query param) ----
qp = st.query_params
if "ui_mode" not in st.session_state:
    m = qp.get("mode")
    st.session_state["ui_mode"] = m if m in theme.MODES else theme.DEFAULT_MODE
if "ui_palette" not in st.session_state:
    p = qp.get("palet")
    st.session_state["ui_palette"] = p if p in theme.PALETTE_NAMES else theme.DEFAULT_PALETTE

theme.inject(st, st.session_state["ui_mode"], st.session_state["ui_palette"])

home = st.Page("pages/home.py", title="Beranda", icon=":material/home:", default=True)
search = st.Page("pages/search.py", title="Cari Kos", icon=":material/search:")
compare = st.Page("pages/compare.py", title="Bandingkan", icon=":material/balance:")
try:
    nav = st.navigation([home, search, compare], position="hidden")
except TypeError:  # Streamlit lama: navigasi bawaan disembunyikan lewat CSS
    nav = st.navigation([home, search, compare])

PAGES = [home, search, compare]
current_title = getattr(nav, "title", "Beranda")
current_idx = next((i for i, p in enumerate(PAGES) if p.title == current_title), 0)


def _set_pref(key: str, value: str) -> None:
    st.session_state[key] = value


kos_list = load_kos()
prices = [k["harga_bulanan"] for k in kos_list if k.get("harga_bulanan") is not None]
areas = {k.get("area") for k in kos_list if k.get("area")}

with st.sidebar:
    render(st, f"""
    <div class="brand">
      <div class="brand-mark">{icon("home", 24, 2)}</div>
      <div><div class="brand-name">Kos<b>Mate</b></div>
      <div class="brand-tag">Temukan kos di sekitar Universitas Indonesia</div></div>
    </div>
    <div class="side-label">{icon("grid", 13, 2.2)}<span>Menu</span></div>
    """)
    with st.container(key="sidenav"):
        st.page_link(home, label="Beranda", icon=":material/home:", use_container_width=True)
        st.page_link(search, label="Cari Kos", icon=":material/search:", use_container_width=True)
        st.page_link(compare, label="Bandingkan", icon=":material/balance:", use_container_width=True)

    render(st, f'<div class="side-label">{icon("palette", 13, 2.2)}<span>Tampilan</span></div>')
    with st.container(key="theme_card"):
        render(st, '<div class="pick-title">Mode</div>')
        with st.container(key="mode_picker"):
            for m, mi in zip(theme.MODES, (":material/light_mode:", ":material/dark_mode:", ":material/contrast:")):
                active = st.session_state["ui_mode"] == m
                st.button(m, key=f"mode_{m}", icon=mi, help=f"Mode {m.lower()}",
                          type="primary" if active else "secondary",
                          on_click=_set_pref, args=("ui_mode", m))
        render(st, f'<div class="pick-title">Warna aksen <em>{st.session_state["ui_palette"]}</em></div>')
        with st.container(key="palette_picker"):
            for pn in theme.PALETTE_NAMES:
                active = st.session_state["ui_palette"] == pn
                st.button(":material/check:" if active else "\u200b", key=f"pal_{pn}", help=pn,
                          on_click=_set_pref, args=("ui_palette", pn))

    render(st, f"""
    <div class="side-label">{icon("pin", 13, 2.2)}Sekilas data</div>
    <div class="side-card"><div class="side-stats">
      <div class="side-stat"><b>{len(kos_list)}</b><span>Listing terdata</span></div>
      <div class="side-stat"><b>{len(areas)}</b><span>Area sekitar UI</span></div>
      <div class="side-stat" style="grid-column:1/3"><b>{format_rupiah(min(prices)) if prices else "–"}</b><span>Harga mulai terendah</span></div>
    </div></div>
    <div class="side-label">{icon("check", 13, 2.4)}Checklist survei</div>
    <div class="side-card">
      <div class="tip"><i>{icon("clock", 15)}</i><span>Konfirmasi ketersediaan &amp; harga final ke pengelola.</span></div>
      <div class="tip"><i>{icon("wallet", 15)}</i><span>Tanyakan deposit, listrik, dan biaya tambahan.</span></div>
      <div class="tip"><i>{icon("route", 15)}</i><span>Cek rute nyata ke kampus, bukan hanya jarak estimasi.</span></div>
    </div>
    <div class="side-foot">Harga dan detail bersumber dari informasi publik. Konfirmasi langsung ke pengelola sebelum mengambil keputusan.</div>
    """)

# simpan preferensi ke URL agar tidak hilang saat halaman di-refresh
if qp.get("mode") != st.session_state["ui_mode"]:
    qp["mode"] = st.session_state["ui_mode"]
if qp.get("palet") != st.session_state["ui_palette"]:
    qp["palet"] = st.session_state["ui_palette"]

# Penanda halaman aktif pada menu sidebar (tidak bergantung pada atribut internal Streamlit).
st.markdown(
    f"<style>.st-key-sidenav [data-testid='stElementContainer']:nth-child({current_idx + 1}) a,"
    f".st-key-sidenav > div:nth-child({current_idx + 1}) a{{background:linear-gradient(135deg,var(--accent),var(--accent2)) !important;"
    "border-color:transparent !important;box-shadow:0 12px 24px -10px var(--accent) !important}"
    f".st-key-sidenav [data-testid='stElementContainer']:nth-child({current_idx + 1}) a *,"
    f".st-key-sidenav > div:nth-child({current_idx + 1}) a *{{color:#fff !important}}</style>",
    unsafe_allow_html=True,
)

# Navigasi atas: hanya tampil di layar sempit (lihat style.css), saat sidebar tertutup.
with st.container(key="topnav"):
    _n1, _n2, _n3 = st.columns(3)
    _n1.page_link(home, label="Beranda", icon=":material/home:", use_container_width=True)
    _n2.page_link(search, label="Cari Kos", icon=":material/search:", use_container_width=True)
    _n3.page_link(compare, label="Bandingkan", icon=":material/balance:", use_container_width=True)

nav.run()
