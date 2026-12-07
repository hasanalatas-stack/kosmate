"""Pembangun HTML (murni string, tanpa dependensi Streamlit) untuk tampilan KosMate.

Semua nilai dari data di-escape. HTML dipadatkan menjadi satu baris agar parser
markdown Streamlit tidak salah menafsirkan indentasi sebagai blok kode.
"""
from __future__ import annotations

import base64
from functools import lru_cache
from html import escape as _e
from pathlib import Path
from typing import Any, Optional

from logic.data_loader import BELUM_TERSEDIA, format_deposit, format_rupiah
from logic.search_utils import FASILITAS_LABELS
from ui.icons import FASILITAS_ICON, icon

FAC_ORDER = ["wifi", "ac", "laundry", "parkir", "dapur", "keamanan", "kamar_mandi_dalam"]


def e(v: Any) -> str:
    return _e(str(v), quote=True)


def compact(html: str) -> str:
    return "".join(line.strip() for line in html.strip().splitlines())


def render(st, html: str) -> None:
    st.markdown(compact(html), unsafe_allow_html=True)


# ---------- util data ----------
PHOTO_DIR = Path(__file__).resolve().parent.parent / "assets" / "foto"
PHOTO_EXT = (".jpg", ".jpeg", ".png", ".webp", ".avif")
MAX_PHOTO_BYTES = 6 * 1024 * 1024
_MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".avif": "image/avif"}


@lru_cache(maxsize=64)
def _local_photo(path_str: str, mtime: float) -> Optional[str]:
    p = Path(path_str)
    try:
        if p.stat().st_size > MAX_PHOTO_BYTES:
            return None
        data = base64.b64encode(p.read_bytes()).decode()
    except OSError:
        return None
    return f"data:{_MIME[p.suffix.lower()]};base64,{data}"


def _find_local(name: str) -> Optional[Path]:
    """Cari file di assets/foto (nama persis, atau ``<nama>`` tanpa ekstensi)."""
    if not name or "/" in name or "\\" in name or name.startswith("."):
        return None
    cand = PHOTO_DIR / name
    if cand.is_file() and cand.suffix.lower() in PHOTO_EXT:
        return cand
    for ext in PHOTO_EXT:
        c = PHOTO_DIR / f"{name}{ext}"
        if c.is_file():
            return c
    return None


def photo_urls(kos: dict) -> list[str]:
    """Semua foto listing: URL web, file di assets/foto yang disebut pada data, atau
    file ber-awalan id listing (mis. ``KOS-007.jpg``, ``KOS-007_2.png``)."""
    out: list[str] = []
    for p in kos.get("foto") or []:
        if not isinstance(p, str):
            continue
        if p.startswith(("http://", "https://")):
            out.append(p)
        else:
            f = _find_local(p)
            if f:
                out.append(str(f))
    kid = str(kos.get("id") or "")
    if kid and PHOTO_DIR.is_dir():
        for f in sorted(PHOTO_DIR.iterdir()):
            if f.suffix.lower() in PHOTO_EXT and (f.stem == kid or f.stem.startswith(kid + "_") or f.stem.startswith(kid + "-")):
                if str(f) not in out:
                    out.append(str(f))
    res = []
    for u in out:
        if u.startswith("http"):
            res.append(u)
        else:
            p = Path(u)
            d = _local_photo(u, p.stat().st_mtime)
            if d:
                res.append(d)
    return res


def photo_url(kos: dict) -> Optional[str]:
    urls = photo_urls(kos)
    return urls[0] if urls else None


def jarak_text(kos: dict, short: bool = False) -> str:
    j = kos.get("jarak_estimasi_km")
    if j is None:
        return "Jarak belum tersedia"
    return f"{j:.2f} km" if short else f"{j:.2f} km dari UI"


def gender_badge(kos: dict) -> str:
    g = (kos.get("aturan") or {}).get("khusus_gender")
    if not g:
        return ""
    cls = {"putri": "putri", "putra": "putra"}.get(str(g).lower(), "campur")
    return f'<span class="kc-badge {cls}">{icon("users", 13)}{e(g)}</span>'


def facility_state(kos: dict, key: str):
    if key == "kamar_mandi_dalam":
        return kos.get("kamar_mandi_dalam")
    return (kos.get("fasilitas") or {}).get(key)


def completeness(kos: dict) -> int:
    return sum(1 for k in FAC_ORDER if facility_state(kos, k) is True)


# ---------- ilustrasi ----------
def placeholder(label: str = "Foto belum tersedia dari sumber") -> str:
    svg = (
        '<svg width="64" height="64" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M8 30 32 10l24 20"/><path d="M14 27v26h36V27"/>'
        '<path d="M26 53V38h12v15"/><circle cx="46" cy="16" r="3" fill="currentColor" stroke="none" opacity=".5"/></svg>'
    )
    return f'<div class="kc-ph">{svg}<span>{e(label)}</span></div>'


def hero_scene() -> str:
    def win(x, y, on):
        return f'<rect x="{x}" y="{y}" width="14" height="18" rx="3.5" fill="{"#fff7c2" if on else "rgba(255,255,255,.28)"}"/>'
    wins = "".join(
        win(150 + c * 26, 176 + r * 34, (r * 3 + c) % 4 != 1) for r in range(4) for c in range(4)
    )
    wins2 = "".join(win(262 + c * 24, 214 + r * 34, (r + c) % 3 == 0) for r in range(3) for c in range(2))
    return (
        '<svg class="scene" viewBox="0 0 420 340" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<ellipse cx="210" cy="312" rx="190" ry="16" fill="rgba(0,0,0,.22)"/>'
        '<circle cx="330" cy="70" r="40" fill="rgba(255,255,255,.2)"/><circle cx="330" cy="70" r="24" fill="rgba(255,255,255,.55)"/>'
        '<rect x="40" y="206" width="84" height="104" rx="10" fill="rgba(255,255,255,.22)"/>'
        '<rect x="132" y="150" width="130" height="160" rx="14" fill="rgba(255,255,255,.93)"/>'
        '<rect x="132" y="150" width="130" height="26" rx="14" fill="rgba(255,255,255,.65)"/>'
        '<path d="M120 150 197 98l77 52Z" fill="rgba(255,255,255,.98)"/>'
        '<path d="M197 98 274 150H197Z" fill="rgba(0,0,0,.08)"/>'
        f'<g transform="translate(-6 -4)">{wins}</g>'
        '<rect x="180" y="262" width="34" height="48" rx="8" fill="rgba(0,0,0,.28)"/>'
        '<rect x="254" y="190" width="86" height="120" rx="12" fill="rgba(255,255,255,.78)"/>'
        f'{wins2}'
        '<rect x="350" y="236" width="40" height="74" rx="8" fill="rgba(255,255,255,.3)"/>'
        '<path d="M56 262c-14 0-22 12-22 24h44c0-12-8-24-22-24Z" fill="rgba(255,255,255,.4)"/>'
        '<rect x="54" y="284" width="4" height="26" fill="rgba(255,255,255,.5)"/>'
        '<g transform="translate(180 40)"><path d="M17 44S34 28 34 16A17 17 0 0 0 0 16c0 12 17 28 17 28Z" fill="#fff"/>'
        '<circle cx="17" cy="16" r="6.5" fill="currentColor" opacity=".9"/></g></svg>'
    )


# ---------- potongan umum ----------
def page_head(kicker: str, title: str, sub: str, ic: str) -> str:
    return (
        f'<div class="page-head"><div><div class="ph-k">{e(kicker)}</div><div class="ph-t">{e(title)}</div>'
        f'<div class="ph-s">{e(sub)}</div></div><div class="ph-ico">{icon(ic, 38, 1.6)}</div></div>'
    )


def section(kicker: str, title: str, sub: str = "", ic: str = "sparkle") -> str:
    s = f'<div class="sec-sub">{e(sub)}</div>' if sub else ""
    return (
        f'<div class="sec"><div><div class="sec-kicker">{icon(ic, 14, 2)}{e(kicker)}</div>'
        f'<div class="sec-title">{e(title)}</div>{s}</div></div>'
    )


def note(text_bold: str, text: str) -> str:
    return f'<div class="note"><i>{icon("info", 20)}</i><div><b>{e(text_bold)}</b> {e(text)}</div></div>'


def empty_state(title: str, desc: str, ic: str = "search") -> str:
    return (
        f'<div class="empty"><div class="eic">{icon(ic, 44, 1.5)}</div><h4>{e(title)}</h4>'
        f'<div class="d">{e(desc)}</div></div>'
    )


def stat_tiles(items: list[tuple[str, str, str]]) -> str:
    cells = "".join(
        f'<div class="stat"><i>{icon(ic, 22)}</i><div><b>{e(v)}</b><span>{e(lbl)}</span></div></div>'
        for ic, v, lbl in items
    )
    return f'<div class="stats">{cells}</div>'


def steps() -> str:
    data = [
        ("search", "Cari sesuai kebutuhan", "Filter area, harga, dan jarak ke kampus. Aktifkan prioritas bila ingin skor kecocokan."),
        ("scale", "Bandingkan 2–3 kos", "Lihat harga, fasilitas, aturan, dan estimasi biaya berdampingan dalam satu tabel."),
        ("shield", "Survei dengan yakin", "Data yang belum pasti ditandai jelas. Buka sumber dan konfirmasi ke pengelola."),
    ]
    cells = "".join(
        f'<div class="step"><div class="num">0{i}</div><i>{icon(ic, 26)}</i><h4>{e(t)}</h4><div class="d">{e(d)}</div></div>'
        for i, (ic, t, d) in enumerate(data, 1)
    )
    return f'<div class="steps">{cells}</div>'


def area_card(name: str, note_text: str, count: int, pmin, pmax, dmin, alt: bool = False) -> str:
    metas = [f'<span>{count} listing</span>']
    if pmin is not None:
        metas.append(f'<span>Mulai {e(format_rupiah(pmin))}</span>')
    if dmin is not None:
        metas.append(f'<span>Terdekat {dmin:.2f} km</span>')
    return (
        f'<div class="area{" alt" if alt else ""}"><div class="a-pin">{icon("pin", 22)}</div>'
        f'<div class="a-name">{e(name)}</div><div class="a-note">{e(note_text)}</div>'
        f'<div class="a-meta">{"".join(metas)}</div></div>'
    )


def hero(listing_count: int, jarak_min: Optional[float]) -> str:
    jm = f"{jarak_min:.2f} km ke UI" if jarak_min is not None else "Dekat kampus"
    return (
        '<div class="hero"><div>'
        f'<div class="hero-kicker">{icon("sparkle", 16, 2)}Kos sekitar Universitas Indonesia</div>'
        '<div class="hero-title">Temukan kos yang <em>pas</em> untuk hidup kampusmu.</div>'
        '<div class="hero-sub">Jelajahi listing di sekitar UI Depok, bandingkan harga awal, fasilitas, dan jarak '
        'dalam satu tempat. Data yang belum pasti selalu ditandai, tidak ditebak.</div>'
        f'<div class="hero-chips"><span class="glass">{icon("tag", 16)}Harga transparan</span>'
        f'<span class="glass">{icon("route", 16)}Jarak ke kampus</span>'
        f'<span class="glass">{icon("scale", 16)}Bandingkan 3 kos</span></div></div>'
        f'<div class="hero-art">{hero_scene()}'
        f'<div class="float-card fc1"><i>{icon("pin", 17)}</i><div>{e(jm)}<small>Estimasi jarak</small></div></div>'
        f'<div class="float-card fc2"><i>{icon("wifi", 17)}</i><div>Wi-Fi · AC · Laundry<small>Fasilitas terkonfirmasi</small></div></div>'
        f'<div class="float-card fc3"><i>{icon("home", 17)}</i><div>{listing_count} listing<small>Siap dijelajahi</small></div></div>'
        '</div></div>'
    )


# ---------- kartu listing ----------
def facility_chips(kos: dict, limit: int = 5) -> str:
    on = [k for k in FAC_ORDER if facility_state(kos, k) is True]
    if not on:
        return f'<div class="facs"><span class="fac unk">{icon("help", 14)}Fasilitas belum dikonfirmasi sumber</span></div>'
    chips = "".join(
        f'<span class="fac on">{icon(FASILITAS_ICON[k], 14)}{e(FASILITAS_LABELS.get(k, k))}</span>' for k in on[:limit]
    )
    if len(on) > limit:
        chips += f'<span class="fac unk">+{len(on) - limit}</span>'
    return f'<div class="facs">{chips}</div>'


def match_block(matching: dict) -> str:
    score = matching.get("score")
    if score is None:
        return ""
    s = max(0, min(100, int(round(score))))
    label = "Sangat cocok" if s >= 75 else "Cukup cocok" if s >= 50 else "Kurang cocok"
    comps = matching.get("components") or {}
    names = {"budget": "Budget", "lokasi": "Lokasi", "fasilitas": "Fasilitas", "aturan": "Aturan"}
    bars = ""
    for k, nm in names.items():
        v = comps.get(k)
        if v is None:
            bars += f'<div class="bar"><span>{nm}</span><span class="t"></span><em>–</em></div>'
        else:
            bars += (f'<div class="bar"><span>{nm}</span><span class="t"><i style="width:{max(0, min(100, v)):.0f}%"></i></span>'
                     f'<em>{v:.0f}</em></div>')
    reasons = "".join(f"<div>• {e(r)}</div>" for r in matching.get("reasons", []))
    cov = matching.get("coverage", 0)
    return (
        f'<div class="kc-match"><div class="ring" style="--p:{s}"><b>{s}</b></div><div>'
        f'<div class="mt">{label}</div><div class="ms">Cakupan data {cov:g}% dari bobot</div>'
        f'<details><summary>Kenapa skornya segini?</summary><div class="bars">{bars}</div>'
        f'<div class="why">{reasons}<div>Komponen tanpa data tidak diberi nilai otomatis.</div></div></details></div></div>'
    )


def card_html(kos: dict, layout: str = "grid", matching: Optional[dict] = None, rank: Optional[int] = None) -> str:
    url = photo_url(kos)
    media = (f'<img src="{e(url)}" alt="" loading="lazy" referrerpolicy="no-referrer">'
             if url else placeholder())
    rank_b = f'<span class="kc-badge rank">#{rank}</span>' if rank else "<span></span>"
    badges = f'<div class="kc-badges">{rank_b}{gender_badge(kos)}</div>'
    dist = f'<div class="kc-dist">{icon("route", 14)}{e(jarak_text(kos))}</div>'
    prefix = "<small>Mulai dari</small>" if kos.get("jenis_harga") == "mulai_dari" else ""
    return (
        f'<div class="kc{" list" if layout == "list" else ""}">'
        f'<div class="kc-media">{media}{badges}{dist}</div>'
        '<div class="kc-body">'
        f'<div class="kc-top"><span class="kc-area">{icon("pin", 14)}{e(kos.get("area") or BELUM_TERSEDIA)}</span>'
        f'<span class="kc-verify">{icon("refresh", 12, 2)}Cek ulang</span></div>'
        f'<div class="kc-name">{e(kos.get("nama_kos") or BELUM_TERSEDIA)}</div>'
        f'<div class="kc-addr">{e(kos.get("alamat_ringkas") or BELUM_TERSEDIA)}</div>'
        f'<div class="kc-price">{prefix}{e(format_rupiah(kos.get("harga_bulanan")))}<span>/ bulan</span></div>'
        f'{facility_chips(kos)}{match_block(matching) if matching else ""}'
        '</div></div>'
    )


def source_link(url: Optional[str]) -> str:
    if not url:
        return ""
    return (f'<a class="kc-src" href="{e(url)}" target="_blank" rel="noopener noreferrer">'
            f'{icon("external", 14)}Sumber listing</a>')


# ---------- detail ----------
def _state_word(v) -> str:
    return "Tersedia" if v is True else "Tidak ada" if v is False else "Belum dikonfirmasi"


def detail_hero(kos: dict, status_label: str) -> str:
    url = photo_url(kos)
    img = f'<img src="{e(url)}" alt="" referrerpolicy="no-referrer">' if url else ""
    return (
        f'<div class="dh">{img}<div class="dh-in"><div class="dh-badges">{gender_badge(kos)}'
        f'<span class="kc-badge">{icon("refresh", 13)}{e(status_label)}</span></div>'
        f'<div class="dh-title">{e(kos.get("nama_kos") or BELUM_TERSEDIA)}</div>'
        f'<div class="dh-loc">{icon("pin", 17)}{e(kos.get("area") or BELUM_TERSEDIA)} · {e(kos.get("alamat_ringkas") or "")}</div>'
        '</div></div>'
    )


def detail_tiles(kos: dict) -> str:
    ukuran = kos.get("ukuran_opsional")
    items = [
        ("wallet", "Harga mulai dari", format_rupiah(kos.get("harga_bulanan")), "per bulan, cek tipe kamar"),
        ("route", "Jarak dari UI", jarak_text(kos, True), "estimasi sumber"),
        ("bed", "Tipe kamar", kos.get("tipe_kamar") or BELUM_TERSEDIA, f"{ukuran} m²" if ukuran is not None else "ukuran belum tersedia"),
        ("users", "Ketentuan", (kos.get("aturan") or {}).get("khusus_gender") or "Belum dikonfirmasi", "penghuni"),
    ]
    cells = "".join(
        f'<div class="tile"><div class="tl">{icon(ic, 16)}{e(lbl)}</div><div class="tv">{e(v)}</div><div class="tn">{e(n)}</div></div>'
        for ic, lbl, v, n in items
    )
    return f'<div class="tiles">{cells}</div>'


def facility_grid(kos: dict) -> str:
    cells = ""
    for k in FAC_ORDER:
        st_ = facility_state(kos, k)
        cls = "on" if st_ is True else "off" if st_ is False else "unk"
        cells += (f'<div class="ftile {cls}"><i>{icon(FASILITAS_ICON[k], 19)}</i><div>'
                  f'<b>{e(FASILITAS_LABELS.get(k, k))}</b><span>{_state_word(st_)}</span></div></div>')
    return f'<div class="fgrid">{cells}</div>'


def info_rows(rows: list[tuple[str, str, Optional[str]]]) -> str:
    out = ""
    for ic, label, val in rows:
        unk = val in (None, "", "Belum dikonfirmasi", BELUM_TERSEDIA)
        shown = val if not unk else "Belum dikonfirmasi"
        out += (f'<div class="rrow"><i>{icon(ic, 17)}</i><div><div class="rl">{e(label)}</div>'
                f'<div class="rv{" unk" if unk else ""}">{e(shown)}</div></div></div>')
    return out


def panel(title: str, ic: str, inner: str) -> str:
    return f'<div class="panel-title"><i>{icon(ic, 18)}</i>{e(title)}</div>{inner}'


def callout(text: str) -> str:
    return f'<div class="callout">{icon("info", 22)}<div>{e(text)}</div></div>'


# ---------- perbandingan ----------
def compare_head(kos: dict) -> str:
    url = photo_url(kos)
    media = f'<img src="{e(url)}" alt="" loading="lazy" referrerpolicy="no-referrer">' if url else placeholder("Foto belum tersedia")
    return (
        f'<div class="cmp-head"><div class="cmp-photo">{media}</div><div class="cmp-name">{e(kos.get("nama_kos") or BELUM_TERSEDIA)}</div>'
        f'<div class="cmp-sub">{icon("pin", 14)}{e(kos.get("area") or BELUM_TERSEDIA)} · {e(jarak_text(kos, True))}</div></div>'
    )


def _yn(v) -> str:
    if v is True:
        return f'<span class="yes"><i>{icon("check", 13, 3)}</i>Ya</span>'
    if v is False:
        return f'<span class="no"><i>{icon("x", 12, 3)}</i>Tidak</span>'
    return f'<span class="no"><i>{icon("help", 13, 2.2)}</i>Belum dikonfirmasi</span>'


def compare_table(chosen: list[dict]) -> str:
    n = len(chosen)
    prices = [k.get("harga_bulanan") for k in chosen]
    dists = [k.get("jarak_estimasi_km") for k in chosen]
    pk = [p for p in prices if p is not None]
    dk = [d for d in dists if d is not None]
    # "Terbaik" hanya bermakna bila nilainya benar-benar berbeda antar pilihan.
    best_p = min(pk) if len(pk) > 1 and len(set(pk)) > 1 else None
    best_d = min(dk) if len(dk) > 1 and len(set(dk)) > 1 else None
    fac_scores = [completeness(k) for k in chosen]
    best_f = max(fac_scores) if len(set(fac_scores)) > 1 else 0
    head = "<tr><td class='k'></td>" + "".join(f"<th>{e(k.get('nama_kos') or BELUM_TERSEDIA)}</th>" for k in chosen) + "</tr>"

    def grp(t):
        return f'<tr class="grp"><td colspan="{n + 1}">{e(t)}</td></tr>'

    def row(label, cells, best_idx=()):
        tds = ""
        for i, c in enumerate(cells):
            cls = ' class="bestcell"' if i in best_idx else ""
            tds += f"<td{cls}>{c}</td>"
        return f'<tr><td class="k">{e(label)}</td>{tds}</tr>'

    badge = '<span class="best">Terbaik</span>'
    rows = [grp("Ringkasan")]
    rows.append(row("Area", [e(k.get("area") or BELUM_TERSEDIA) for k in chosen]))
    rows.append(row("Harga mulai dari",
                    [e(format_rupiah(k.get("harga_bulanan"))) + (badge if best_p is not None and k.get("harga_bulanan") == best_p else "") for k in chosen],
                    [i for i, k in enumerate(chosen) if best_p is not None and k.get("harga_bulanan") == best_p]))
    rows.append(row("Jarak ke UI",
                    [e(jarak_text(k, True)) + (badge if best_d is not None and k.get("jarak_estimasi_km") == best_d else "") for k in chosen],
                    [i for i, k in enumerate(chosen) if best_d is not None and k.get("jarak_estimasi_km") == best_d]))
    rows.append(row("Tipe kamar", [e(k.get("tipe_kamar") or "Belum dikonfirmasi") for k in chosen]))
    rows.append(row("Deposit", [e(format_deposit(k)) for k in chosen]))
    rows.append(grp("Fasilitas"))
    for key in FAC_ORDER:
        rows.append(row(FASILITAS_LABELS.get(key, key), [_yn(facility_state(k, key)) for k in chosen]))
    rows.append(row("Furnished", [_yn(k.get("furnished")) for k in chosen]))
    rows.append(row("Jumlah fasilitas terkonfirmasi",
                    [f"{completeness(k)} dari {len(FAC_ORDER)}" + (badge if completeness(k) == best_f and best_f > 0 else "") for k in chosen],
                    [i for i, k in enumerate(chosen) if completeness(k) == best_f and best_f > 0]))
    rows.append(grp("Aturan"))
    for lbl, key in (("Ketentuan gender", "khusus_gender"), ("Jam malam", "jam_malam"), ("Akses tamu", "akses_tamu"), ("Aturan hewan", "aturan_hewan")):
        rows.append(row(lbl, [e((k.get("aturan") or {}).get(key) or "Belum dikonfirmasi") for k in chosen]))
    rows.append(grp("Sumber data"))
    rows.append(row("Terakhir diperbarui", [e(k.get("last_updated") or BELUM_TERSEDIA) for k in chosen]))
    rows.append(row("Sumber", [e(k.get("sumber_data") or BELUM_TERSEDIA) for k in chosen]))
    return f'<div class="cmp-wrap"><table class="ct">{head}{"".join(rows)}</table></div>'


def cost_card(kos: dict, result: dict) -> str:
    """Kartu estimasi biaya. Total ditampilkan hanya bila lengkap; bila tidak, tampilkan angka yang sudah pasti."""
    def block(label: str, total, known, missing: list[str]) -> str:
        if total is not None:
            return f'<div class="cl">{e(label)}</div><div class="cv">{e(format_rupiah(total))}</div>'
        miss = ", ".join(m.lower() for m in missing)
        return (f'<div class="cl">{e(label)}</div><div class="cv partial">{e(format_rupiah(known))}'
                f'<small>baru sebagian</small></div><div class="cn">Belum termasuk: {e(miss)} (belum dikonfirmasi).</div>')
    return (
        f'<div class="cost-card"><div class="cmp-name">{e(kos.get("nama_kos") or BELUM_TERSEDIA)}</div>'
        f'<div class="cl" style="margin-top:12px">Harga sewa</div><div class="cv">{e(format_rupiah(kos.get("harga_bulanan")))}</div>'
        + block("Biaya awal", result["biaya_awal_total"], result["biaya_awal_diketahui"], result["biaya_awal_belum_tersedia"])
        + block("Estimasi bulanan", result["biaya_bulanan_total"], result["biaya_bulanan_diketahui"], result["biaya_bulanan_belum_tersedia"])
        + "</div>"
    )
