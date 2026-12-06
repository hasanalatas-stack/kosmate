"""Komponen Preference Form Streamlit untuk KosMate."""

import streamlit as st

FACILITIES = {
    "wifi": "Wi-Fi",
    "ac": "AC",
    "laundry": "Laundry",
    "parkir": "Parkir",
    "dapur": "Dapur",
    "keamanan": "Keamanan",
    "kamar_mandi_dalam": "Kamar mandi dalam",
}

def render_preference_form():
    """Menampilkan form dan mengembalikan dict preferensi atau None."""
    with st.form("kosmate_preference_form"):
        st.subheader("Atur Preferensi Kos")
        budget = st.number_input("Budget bulanan (Rp)", min_value=0, step=100000, value=1500000)
        area = st.text_input("Kampus/area tujuan", placeholder="Contoh: sekitar kampus")
        max_distance = st.number_input("Jarak maksimal (km)", min_value=0.0, step=0.5, value=3.0)
        selected_labels = st.multiselect(
            "Fasilitas prioritas",
            options=list(FACILITIES.keys()),
            format_func=lambda key: FACILITIES[key],
        )
        akses_tamu = st.selectbox(
            "Preferensi akses tamu", 
            ["Bebas", "Boleh", "Terbatas", "Tidak boleh"]
        )

        aturan_hewan = st.selectbox(
            "Preferensi aturan hewan", ["Bebas", "Boleh", "Tidak boleh"]
        )
        submitted = st.form_submit_button("Simpan Preferensi")

    if not submitted:
        return None

    rules = {}
    if akses_tamu != "Bebas":
        rules["akses_tamu"] = akses_tamu.lower()
    if aturan_hewan != "Bebas":
        rules["aturan_hewan"] = aturan_hewan.lower()

    return {
        "budget_bulanan": budget if budget > 0 else None,
        "area_tujuan": area.strip() or None,
        "maks_jarak_km": max_distance if max_distance > 0 else None,
        "fasilitas_prioritas": selected_labels,
        "aturan_diinginkan": rules,
    }
