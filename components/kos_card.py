"""Komponen kartu dan detail listing kos."""
from typing import Any, Callable, Optional
import streamlit as st

from logic.data_loader import (
    BELUM_TERSEDIA,
    format_rupiah,
    format_ya_tidak,
    label_status,
)
from logic.search_utils import FASILITAS_LABELS


def _ringkasan_fasilitas(fasilitas: dict[str, Any]) -> str:
    aktif = [
        label for key, label in FASILITAS_LABELS.items() if fasilitas.get(key) is True
    ]
    return ", ".join(aktif) if aktif else "Tidak ada fasilitas utama tercatat"


def render_kos_card(
    kos: dict[str, Any],
    on_select_detail: Optional[Callable[[str], None]] = None,
) -> None:
    """Render satu kartu listing kos."""
    fasilitas = kos.get("fasilitas") or {}
    aturan = kos.get("aturan") or {}
    jarak = kos.get("jarak_estimasi_km")
    jarak_str = f"{jarak} km" if jarak is not None else BELUM_TERSEDIA
    periode = kos.get("periode_sewa") or "bulanan"

    with st.container(border=True):
        st.caption(f"{kos.get('id')} • {label_status(kos.get('status_data'))}")
        st.subheader(kos.get("nama_kos") or BELUM_TERSEDIA)
        st.write(f"**Area:** {kos.get('area') or BELUM_TERSEDIA} • **Tipe:** {kos.get('tipe_kamar') or BELUM_TERSEDIA}")

        harga_str = format_rupiah(kos.get("harga_bulanan"))
        if harga_str != BELUM_TERSEDIA:
            st.markdown(f"### {harga_str} <span style='font-size:0.85rem;font-weight:400;'>/ {periode}</span>", unsafe_allow_html=True)
        else:
            st.markdown(f"### {BELUM_TERSEDIA}")

        st.write(kos.get("deskripsi") or BELUM_TERSEDIA)
        st.write(f"**Fasilitas:** {_ringkasan_fasilitas(fasilitas)}")

        gender = aturan.get("khusus_gender") or "Campur / Tidak disebut"
        jam_malam = aturan.get("jam_malam") or BELUM_TERSEDIA
        st.caption(f"Jarak: {jarak_str} • Gender: {gender} • Jam malam: {jam_malam}")

        btn_col1, btn_col2 = st.columns([1, 1])
        with btn_col1:
            if st.button("Lihat Detail", key=f"detail_btn_{kos['id']}", use_container_width=True):
                if on_select_detail:
                    on_select_detail(kos["id"])
                else:
                    st.session_state["selected_kos_id"] = kos["id"]
                    st.switch_page("pages/detail.py")
        with btn_col2:
            st.caption(f"Update: {kos.get('last_updated') or BELUM_TERSEDIA}")


def render_kos_detail(kos: dict[str, Any]) -> None:
    """Render informasi lengkap satu listing kos berdasarkan dictionary kos."""
    fasilitas = kos.get("fasilitas") or {}
    aturan = kos.get("aturan") or {}
    listrik = kos.get("biaya_listrik") or {}
    biaya_lain = kos.get("biaya_lain") or []
    kontak = kos.get("kontak_demo") or {}
    foto_list = kos.get("foto") or []

    st.caption(f"ID Listing: {kos.get('id')} • {label_status(kos.get('status_data'))} • Terakhir diperbarui: {kos.get('last_updated') or BELUM_TERSEDIA}")
    st.title(kos.get("nama_kos") or BELUM_TERSEDIA)
    st.write(kos.get("deskripsi") or BELUM_TERSEDIA)

    if foto_list:
        st.image(foto_list, use_container_width=True)
    else:
        st.info("Foto belum tersedia (menggunakan tampilan placeholder data demo).")

    st.divider()

    col_kiri, col_kanan = st.columns(2)

    with col_kiri:
        st.subheader("📍 Lokasi & Akses")
        st.write(f"**Area:** {kos.get('area') or BELUM_TERSEDIA}")
        st.write(f"**Alamat Ringkas:** {kos.get('alamat_ringkas') or BELUM_TERSEDIA}")
        st.write(f"**Kampus Tujuan:** {kos.get('kampus_tujuan') or BELUM_TERSEDIA}")
        jarak = kos.get("jarak_estimasi_km")
        st.write(f"**Estimasi Jarak:** {f'{jarak} km' if jarak is not None else BELUM_TERSEDIA}")
        st.write(f"**Catatan Akses:** {kos.get('catatan_akses') or BELUM_TERSEDIA}")

        st.subheader("🛏️ Informasi Kamar")
        st.write(f"**Tipe Kamar:** {kos.get('tipe_kamar') or BELUM_TERSEDIA}")
        ukuran = kos.get("ukuran_opsional")
        st.write(f"**Ukuran Kamar:** {f'{ukuran} m²' if ukuran is not None else BELUM_TERSEDIA}")
        st.write(f"**Kamar Mandi Dalam:** {format_ya_tidak(kos.get('kamar_mandi_dalam'))}")
        st.write(f"**Furnished:** {format_ya_tidak(kos.get('furnished'))}")

    with col_kanan:
        st.subheader("💰 Rincian Harga & Biaya")
        periode = kos.get("periode_sewa") or "bulanan"
        st.write(f"**Harga Sewa ({periode}):** {format_rupiah(kos.get('harga_bulanan'))}")
        st.write(f"**Deposit:** {format_rupiah(kos.get('deposit'))}")

        status_listrik = listrik.get("termasuk_dalam_sewa")
        est_listrik = listrik.get("estimasi_bulanan")
        if status_listrik is True:
            st.write("**Biaya Listrik:** Termasuk dalam sewa")
        elif est_listrik is not None:
            st.write(f"**Biaya Listrik:** Tidak termasuk (estimasi {format_rupiah(est_listrik)}/bulan)")
        else:
            st.write(f"**Biaya Listrik:** {BELUM_TERSEDIA}")

        if biaya_lain:
            st.write("**Biaya Tambahan:**")
            for item in biaya_lain:
                nama_b = item.get("nama") or "Biaya lain"
                jml_b = format_rupiah(item.get("jumlah"))
                jenis_b = item.get("jenis") or "-"
                st.write(f"- {nama_b}: {jml_b} ({jenis_b})")
        else:
            st.write("**Biaya Tambahan:** Tidak ada")

        st.subheader("✨ Fasilitas")
        for key, label in FASILITAS_LABELS.items():
            st.write(f"- **{label}:** {format_ya_tidak(fasilitas.get(key))}")

    st.divider()

    col_aturan, col_kontak = st.columns(2)
    with col_aturan:
        st.subheader("📜 Aturan Kos")
        st.write(f"**Jam Malam:** {aturan.get('jam_malam') or BELUM_TERSEDIA}")
        st.write(f"**Akses Tamu:** {aturan.get('akses_tamu') or BELUM_TERSEDIA}")
        st.write(f"**Khusus Gender:** {aturan.get('khusus_gender') or 'Campur / Tidak disebut'}")
        st.write(f"**Aturan Hewan:** {aturan.get('aturan_hewan') or BELUM_TERSEDIA}")

    with col_kontak:
        st.subheader("📞 Kontak Demo")
        st.write(f"**Pengelola:** {kontak.get('nama') or BELUM_TERSEDIA}")
        st.write(f"**Telepon:** {kontak.get('telepon') or BELUM_TERSEDIA}")
        st.caption(kontak.get("catatan") or "Kontak placeholder untuk keperluan demo.")
