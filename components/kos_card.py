"""Komponen kartu listing, grid hasil, dan halaman detail kos (versi UI baru)."""
from typing import Any, Callable, Optional

import streamlit as st

from logic.data_loader import BELUM_TERSEDIA, format_deposit, format_rupiah, label_status, load_kos
from ui import components as ui
from ui.icons import icon


def render_kos_card(kos: dict[str, Any], on_select_detail: Optional[Callable[[str], None]] = None,
                    matching: Optional[dict[str, Any]] = None, layout: str = "grid",
                    rank: Optional[int] = None, key_prefix: str = "") -> None:
    """Kartu listing: visual HTML + tombol detail Streamlit di dalam satu kontainer."""
    with st.container(border=True):
        ui.render(st, ui.card_html(kos, layout=layout, matching=matching, rank=rank))
        link = ui.source_link(kos.get("sumber_url"))
        if link:
            ui.render(st, link)
        if st.button("Lihat detail", key=f"{key_prefix}detail_{kos['id']}", use_container_width=True,
                     icon=":material/arrow_forward:", type="primary"):
            if on_select_detail:
                on_select_detail(kos["id"])
            else:
                st.session_state["selected_kos_id"] = kos["id"]
                st.switch_page("pages/search.py")


def render_kos_grid(items: list[dict[str, Any]], on_select_detail: Optional[Callable[[str], None]] = None,
                    columns: int = 2, layout: str = "grid", key_prefix: str = "",
                    show_rank: bool = False) -> None:
    """Tampilkan daftar item {kos, matching} sebagai grid atau daftar."""
    if layout == "list":
        for i, it in enumerate(items, 1):
            render_kos_card(it["kos"], on_select_detail, it.get("matching"), "list",
                            i if show_rank else None, key_prefix)
        return
    for start in range(0, len(items), columns):
        cols = st.columns(columns, gap="medium")
        for offset, (col, it) in enumerate(zip(cols, items[start:start + columns])):
            with col:
                render_kos_card(it["kos"], on_select_detail, it.get("matching"), "grid",
                                start + offset + 1 if show_rank else None, key_prefix)


def render_kos_detail(kos: dict[str, Any]) -> None:
    aturan = kos.get("aturan") or {}
    listrik = kos.get("biaya_listrik") or {}
    biaya_lain = kos.get("biaya_lain") or []

    ui.render(st, ui.detail_hero(kos, label_status(kos.get("status_data"))))
    ui.render(st, ui.detail_tiles(kos))
    if kos.get("deskripsi"):
        st.write(kos["deskripsi"])
    b1, b2, _sp = st.columns([1.3, 1, 1.4])
    with b1:
        if kos.get("sumber_url"):
            st.link_button("Buka listing sumber", kos["sumber_url"], use_container_width=True,
                           icon=":material/open_in_new:")
    with b2:
        if st.button("Bandingkan", key=f"cmp_{kos['id']}", use_container_width=True, icon=":material/balance:"):
            ids = [k["id"] for k in load_kos()]
            st.session_state["_pending_cmp"] = [ids.index(kos["id"])]
            st.switch_page("pages/compare.py")
    ui.render(st, ui.callout(kos.get("catatan_verifikasi") or "Informasi listing perlu dikonfirmasi langsung ke pengelola."))

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        with st.container(border=True):
            ui.render(st, ui.panel("Fasilitas kamar", "bed", ui.facility_grid(kos)))
        with st.container(border=True):
            ukuran = kos.get("ukuran_opsional")
            rows = [
                ("pin", "Alamat", kos.get("alamat_ringkas")),
                ("cap", "Kampus tujuan", kos.get("kampus_tujuan")),
                ("route", "Catatan jarak", kos.get("catatan_akses")),
                ("ruler", "Ukuran kamar", f"{ukuran} m²" if ukuran is not None else None),
            ]
            ui.render(st, ui.panel("Lokasi & akses", "pin", ui.info_rows(rows)))
    with c2:
        with st.container(border=True):
            if listrik.get("termasuk_dalam_sewa") is True:
                lis = "Termasuk dalam sewa"
            elif listrik.get("estimasi_bulanan") is not None:
                lis = f"Estimasi {format_rupiah(listrik['estimasi_bulanan'])}/bulan"
            else:
                lis = None
            if biaya_lain:
                lain = "; ".join(f"{b.get('nama') or 'Biaya lain'}: {format_rupiah(b.get('jumlah'))}" for b in biaya_lain)
            else:
                lain = None
            rows = [("wallet", "Deposit", format_deposit(kos)), ("bolt", "Listrik", lis),
                    ("tag", "Biaya tambahan", lain)]
            ui.render(st, ui.panel("Biaya", "wallet", ui.info_rows(rows)))
        with st.container(border=True):
            rows = [("clock", "Jam malam", aturan.get("jam_malam")), ("users", "Akses tamu", aturan.get("akses_tamu")),
                    ("shield", "Ketentuan gender", aturan.get("khusus_gender")),
                    ("paw", "Aturan hewan", aturan.get("aturan_hewan"))]
            ui.render(st, ui.panel("Aturan kos", "shield", ui.info_rows(rows)))

    ui.render(st, f'<div class="srcline">{icon("link", 14)}Sumber: {ui.e(kos.get("sumber_data") or BELUM_TERSEDIA)} · '
                  f'Diperiksa {ui.e(kos.get("last_updated") or BELUM_TERSEDIA)}</div>')
