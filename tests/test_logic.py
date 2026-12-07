from logic.data_loader import load_kos, get_kos_by_id, format_rupiah
from logic.search_utils import filter_kos, sort_kos
from logic.matching import hitung_kosmatch


def test_dataset_contains_real_ui_area_listings():
    data = load_kos()
    assert len(data) >= 8
    assert all(k["kampus_tujuan"] == "Universitas Indonesia (UI) Depok" for k in data)
    assert all("demo" not in k["nama_kos"].lower() for k in data)


def test_id_unik():
    ids = [k["id"] for k in load_kos()]
    assert len(ids) == len(set(ids))


def test_get_by_id():
    assert get_kos_by_id("KOS-001")["nama_kos"]
    assert get_kos_by_id("TIDAK-ADA") is None


def test_format_rupiah_none_bukan_nol():
    assert format_rupiah(None) == "Belum tersedia"
    assert format_rupiah(1100000) == "Rp 1.100.000"


def test_keyword_search_supports_area_alias_and_typos():
    data = load_kos()
    assert any(k["area"] == "Pondok Cina" for k in filter_kos(data, keyword="pocin"))
    assert any(k["area"] == "Kukusan" for k in filter_kos(data, keyword="Kukusn"))


def test_filters_by_price_and_distance():
    data = load_kos()
    result = filter_kos(data, harga_maks=1_500_000, jarak_maks=1.1)
    assert result
    assert all(k["harga_bulanan"] <= 1_500_000 for k in result)
    assert all(k["jarak_estimasi_km"] <= 1.1 for k in result)


def test_sort_unknown_price_last():
    data = load_kos() + [{"id":"KOS-X","nama_kos":"Harga belum diketahui","harga_bulanan":None}]
    result = sort_kos(data, "Harga Termurah")
    assert result[-1]["harga_bulanan"] is None


def test_matching_does_not_treat_unknown_facility_as_available():
    kos = dict(load_kos()[0])
    kos["fasilitas"] = {"wifi": None, "ac": None}
    result = hitung_kosmatch(kos, {
        "budget_bulanan": 2_000_000,
        "maks_jarak_km": None,
        "fasilitas_prioritas": ["wifi", "ac"],
        "aturan_diinginkan": {},
    })
    assert result["components"]["fasilitas"] is None


def test_matching_is_not_calculated_without_user_preferences():
    result = hitung_kosmatch(load_kos()[0], {
        "budget_bulanan": None,
        "maks_jarak_km": None,
        "area_tujuan": None,
        "fasilitas_prioritas": [],
        "aturan_diinginkan": {},
    })
    assert result["score"] is None
    assert result["coverage"] == 0


def test_verified_public_facilities_are_available_in_dataset():
    data = {item["id"]: item for item in load_kos()}
    assert data["KOS-001"]["fasilitas"]["wifi"] is True
    assert data["KOS-003"]["fasilitas"]["ac"] is True
    assert data["KOS-005"]["fasilitas"]["wifi"] is True
    assert data["KOS-002"]["fasilitas"]["ac"] is None  # differs by room type


def test_comparison_reads_nested_facilities():
    from logic.comparison import buat_perbandingan
    data = load_kos()
    rows = buat_perbandingan([data[0], data[2]])
    wifi = next(row for row in rows if row["Informasi"] == "Wi-Fi")
    ac = next(row for row in rows if row["Informasi"] == "AC")
    assert wifi["Kos 1"] is True
    assert ac["Kos 2"] is True


def test_ui_components_escape_data_and_render_all_listings():
    from ui import components as ui
    kos = dict(load_kos()[0])
    kos["nama_kos"] = "<script>alert(1)</script>"
    html = ui.card_html(kos)
    assert "<script>" not in html and "&lt;script&gt;" in html
    for k in load_kos():
        assert ui.card_html(k, "list") and ui.detail_tiles(k) and ui.facility_grid(k)
    assert "cmp-wrap" in ui.compare_table(load_kos()[:3])


def test_font_import_is_first_rule_in_injected_css():
    from ui import theme
    css = theme.build_css("Terang", "Zamrud")
    assert css.startswith("<style>@import url(")
    assert css.count("@import") == 1


def test_compare_table_does_not_flag_best_when_values_tie():
    from ui import components as ui
    a = dict(load_kos()[0]); b = dict(load_kos()[0]); b["id"] = "KOS-X"
    assert "Terbaik" not in ui.compare_table([a, b])


def test_cost_card_shows_partial_amount_without_inventing_total():
    from logic.cost_calculator import hitung_biaya
    from ui import components as ui
    kos = load_kos()[0]  # deposit berupa persentase => total awal belum pasti
    html = ui.cost_card(kos, hitung_biaya(kos))
    assert "baru sebagian" in html and "deposit" in html.lower()


def test_card_image_has_empty_alt_and_placeholder_without_photo():
    from ui import components as ui
    data = load_kos()
    assert 'alt=""' in ui.card_html(data[0])
    assert "kc-ph" in ui.card_html(data[-1])


def test_local_photo_by_listing_id(tmp_path, monkeypatch):
    from ui import components as ui
    monkeypatch.setattr(ui, "PHOTO_DIR", tmp_path)
    (tmp_path / "KOS-X.jpg").write_bytes(b"\xff\xd8\xff")
    assert ui.photo_url({"id": "KOS-X", "foto": []}).startswith("data:image/jpeg;base64,")
    assert ui.photo_url({"id": "KOS-Y", "foto": []}) is None
    assert ui.photo_url({"id": "KOS-Y", "foto": ["../etc/passwd"]}) is None
