import streamlit as st

from components.kos_card import render_kos_detail, render_kos_grid
from logic.data_loader import format_rupiah, load_kos
from logic.matching import hitung_kosmatch
from logic.search_utils import filter_kos, validasi_rentang_harga
from ui import components as ui
from ui.icons import icon

kos_list = load_kos()
areas = sorted({k.get("area") for k in kos_list if k.get("area")})
prices = [int(k["harga_bulanan"]) for k in kos_list if k.get("harga_bulanan") is not None]
max_price = max(prices) if prices else 5_000_000
PRICE_TOP = max(1_000_000, -(-max_price // 100_000) * 100_000)   # batas atas slider, dibulatkan ke 100 rb

ui.render(st, ui.page_head("Temukan tempat tinggalmu", "Cari kos dekat UI",
          "Atur pencarian sesuai kebutuhan. Skor kecocokan hanya dihitung jika kamu mengaktifkan preferensi.", "search"))

DISTANCE_OPTIONS = ["Tidak dibatasi", "0.5 km", "1 km", "2 km", "3 km"]
NO_AREA = "Tidak ada prioritas"
PRICE_CAP = 20_000_000
DEFAULTS = {
    "s_keyword": "", "s_area": [], "s_range": (0, int(PRICE_TOP)), "s_dist": DISTANCE_OPTIONS[0],
    "s_under": False, "s_pbud": False, "s_budget": 2_000_000, "s_parea": NO_AREA,
    "s_pdist": False, "s_dprio": 1.5, "s_sort": "Harga termurah", "view_mode": "Grid",
}
ss = st.session_state

# Nilai widget dipertahankan saat pengguna berpindah halaman lalu kembali.
for _k in DEFAULTS:
    if _k in ss:
        ss[_k] = ss[_k]
    else:
        ss[_k] = list(DEFAULTS[_k]) if isinstance(DEFAULTS[_k], list) else DEFAULTS[_k]

# Pencarian cepat dari Beranda (diterapkan sebelum widget dibuat).
if "_pending_keyword" in ss:
    ss["s_keyword"] = ss.pop("_pending_keyword")
if "_pending_area" in ss:
    ss["s_area"] = [a for a in ss.pop("_pending_area") if a in areas]


selected_id = st.session_state.get("selected_kos_id")
if selected_id:
    selected = next((k for k in kos_list if k["id"] == selected_id), None)
    if st.button("Kembali ke hasil pencarian", icon=":material/arrow_back:"):
        st.session_state.pop("selected_kos_id", None)
        st.rerun()
    if selected:
        render_kos_detail(selected)
    else:
        st.warning("Listing tidak ditemukan.")
    st.stop()


def _reset_filters():
    for key, val in DEFAULTS.items():
        ss[key] = list(val) if isinstance(val, list) else val
    ss.pop("selected_kos_id", None)


def _head(ic, title, sub):
    ui.render(st, f'<div class="sp-head"><i>{icon(ic, 18)}</i><div><b>{ui.e(title)}</b><span>{ui.e(sub)}</span></div></div>')


# ---------- 1. Pencarian ----------
with st.container(border=True, key="panel_search"):
    _head("search", "Mulai dari kebutuhanmu", "Ketik nama kos, pilih area, lalu atur rentang harga.")
    keyword = st.text_input("Cari nama kos, area, atau alamat", key="s_keyword", label_visibility="collapsed",
                            placeholder="Cari nama kos, area, atau alamat. Contoh: Rukita, Kukusan, Pondok Cina")
    c1, c2 = st.columns([1, 1.25], gap="large")
    with c1:
        ui.render(st, '<div class="fl">Area</div>')
        area_filter = st.pills("Area", areas, selection_mode="multi", key="s_area", label_visibility="collapsed")
        area_filter = list(area_filter or [])
        if not area_filter:
            st.caption("Semua area ditampilkan. Pilih satu atau lebih untuk mempersempit.")
    with c2:
        lo_hi = st.session_state["s_range"]
        ui.render(st, f'<div class="fl">Rentang harga per bulan<span class="range-badge">{format_rupiah(lo_hi[0])} – {format_rupiah(lo_hi[1])}</span></div>')
        min_price, max_price_filter = st.slider("Rentang harga", 0, int(PRICE_TOP), step=100_000, key="s_range",
                                                label_visibility="collapsed")
    with st.expander("Filter lanjutan", expanded=False, icon=":material/tune:"):
        ui.render(st, '<div class="fl">Jarak maksimum dari UI</div>')
        max_distance_filter = st.radio("Jarak maksimum dari UI", DISTANCE_OPTIONS, key="s_dist", horizontal=True,
                                       label_visibility="collapsed")
        under_budget = st.toggle("Hanya tampilkan harga dalam budget target", key="s_under",
                                 disabled=not ss["s_pbud"],
                                 help="Aktif setelah kamu mengaktifkan 'Prioritaskan budget' di bawah.")

# ---------- 2. Prioritas ----------
with st.container(border=True, key="panel_prio"):
    _head("sparkle", "Prioritas hasil", "Aktifkan kriteria yang penting. Skor kecocokan baru dihitung setelah ada preferensi aktif.")
    p1, p2, p3 = st.columns(3, gap="medium")
    with p1:
        with st.container(key="prio_budget"):
            ui.render(st, f'<div class="pt"><i>{icon("wallet", 17)}</i>Budget</div>')
            prioritize_budget = st.toggle("Prioritaskan budget", key="s_pbud")
            budget = st.number_input("Budget target per bulan (Rp)", min_value=100_000, max_value=PRICE_CAP,
                                     step=100_000, key="s_budget", disabled=not prioritize_budget)
    with p2:
        with st.container(key="prio_area"):
            ui.render(st, f'<div class="pt"><i>{icon("pin", 17)}</i>Area</div>')
            st.caption("Area yang paling ingin kamu tinggali.")
            area_priority = st.selectbox("Area prioritas", [NO_AREA] + areas, key="s_parea")
    with p3:
        with st.container(key="prio_dist"):
            ui.render(st, f'<div class="pt"><i>{icon("route", 17)}</i>Jarak</div>')
            use_distance_priority = st.toggle("Prioritaskan jarak", key="s_pdist")
            distance_priority = st.slider("Jarak ideal dari UI (km)", 0.2, 5.0, step=0.1, key="s_dprio",
                                          disabled=not use_distance_priority)

use_match = prioritize_budget or area_priority != NO_AREA or use_distance_priority

sort_options = ["Paling cocok", "Harga termurah", "Jarak terdekat"] if use_match else ["Harga termurah", "Jarak terdekat"]
if use_match and not ss.get("_match_seen"):
    ss["s_sort"] = "Paling cocok"          # saat skor pertama kali aktif, urutkan menurut kecocokan
if ss["s_sort"] not in sort_options:
    ss["s_sort"] = sort_options[0]
ss["_match_seen"] = use_match
with st.container(key="toolbar"):
    o1, o2, o3 = st.columns([1.4, 1.2, 0.9], vertical_alignment="bottom")
    with o1:
        sort_mode = st.selectbox("Urutkan hasil", sort_options, key="s_sort")
    with o2:
        view_mode = st.radio("Tampilan hasil", ["Grid", "Daftar"], horizontal=True, key="view_mode")
    with o3:
        st.button("Reset pencarian", type="secondary", use_container_width=True,
                  icon=":material/restart_alt:", on_click=_reset_filters)

hard_distance = None if max_distance_filter == "Tidak dibatasi" else float(max_distance_filter.replace(" km", ""))
error = validasi_rentang_harga(min_price, max_price_filter)
if error:
    st.error(error)
    st.stop()

results = filter_kos(
    kos_list,
    keyword=keyword,
    area_terpilih=area_filter,
    harga_min=min_price if min_price > 0 else None,
    harga_maks=max_price_filter if max_price_filter < PRICE_TOP else None,
    jarak_maks=hard_distance,
)
if under_budget and prioritize_budget and budget > 0:
    results = [k for k in results if k.get("harga_bulanan") is not None and k["harga_bulanan"] <= budget]

preferences = {
    "budget_bulanan": budget if prioritize_budget else None,
    "area_tujuan": None if area_priority == NO_AREA else area_priority,
    "maks_jarak_km": distance_priority if use_distance_priority else None,
    "fasilitas_prioritas": [],
    "aturan_diinginkan": {},
}
scored = []
for kos in results:
    matching = hitung_kosmatch(kos, preferences) if use_match else {"score": None, "components": {}, "reasons": [], "missing_components": [], "coverage": 0}
    scored.append({"kos": kos, "matching": matching})

if sort_mode == "Paling cocok":
    scored.sort(key=lambda x: (x["matching"]["score"] is None,
                               -(x["matching"]["score"] or 0),
                               x["kos"].get("harga_bulanan") or float("inf")))
elif sort_mode == "Harga termurah":
    scored.sort(key=lambda x: (x["kos"].get("harga_bulanan") is None,
                               x["kos"].get("harga_bulanan") or float("inf")))
else:
    scored.sort(key=lambda x: (x["kos"].get("jarak_estimasi_km") is None,
                               x["kos"].get("jarak_estimasi_km") or float("inf")))

area_label = ", ".join(area_filter) if area_filter else "Semua area"
ui.render(st, f'''<div class="summary">
  <span class="pill hl">{icon("home", 16)}<b>{len(scored)}</b> listing ditemukan</span>
  <span class="pill">{icon("pin", 16)}{ui.e(area_label)}</span>
  <span class="pill">{icon("list", 16)}{ui.e(sort_mode)}</span></div>''')

if not scored:
    ui.render(st, ui.empty_state("Belum ada listing yang sesuai",
              "Coba longgarkan filter harga, jarak, atau area agar hasil pencarian lebih banyak.", "inbox"))
else:
    if use_match:
        st.caption("Skor dihitung dari preferensi yang kamu aktifkan dan data yang tersedia. Komponen tanpa data tidak diberi nilai otomatis.")
    else:
        st.info("Skor kecocokan belum diaktifkan. Aktifkan prioritas hasil jika ingin menilai listing berdasarkan kebutuhanmu.")

    def _open_detail(kos_id):
        st.session_state["selected_kos_id"] = kos_id
        st.rerun()

    render_kos_grid(scored, on_select_detail=_open_detail, columns=2,
                    layout="list" if view_mode == "Daftar" else "grid",
                    key_prefix="s_", show_rank=use_match)

ui.render(st, ui.note("Transparansi data.", "Harga yang ditampilkan dapat berupa harga mulai dari. Fasilitas, deposit, aturan, dan ketersediaan yang tidak dicantumkan sumber akan ditandai belum dikonfirmasi. Periksa sumber listing dan hubungi pengelola sebelum survei."))
