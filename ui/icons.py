"""Ikon SVG kustom (gaya garis, 24x24) untuk KosMate.

Semua ikon memakai ``currentColor`` sehingga otomatis mengikuti warna tema
(terang/gelap) dan palet aksen yang dipilih pengguna.
"""

_P = {
    "home": '<path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5a1 1 0 0 0 1 1H10v-5.5h4v5.5h3.5a1 1 0 0 0 1-1V10"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>',
    "scale": '<path d="M12 4v16"/><path d="M7 20h10"/><path d="M5 7h14"/><path d="m5 7-3 7a3.2 3.2 0 0 0 6 0Z"/><path d="m19 7-3 7a3.2 3.2 0 0 0 6 0Z"/>',
    "pin": '<path d="M12 21s7-6.2 7-11.2A7 7 0 0 0 5 9.8C5 14.8 12 21 12 21Z"/><circle cx="12" cy="9.8" r="2.5"/>',
    "wifi": '<path d="M2.5 9a14 14 0 0 1 19 0"/><path d="M5.6 12.4a9.5 9.5 0 0 1 12.8 0"/><path d="M8.8 15.7a5 5 0 0 1 6.4 0"/><circle cx="12" cy="19" r="1" fill="currentColor"/>',
    "ac": '<rect x="3" y="4" width="18" height="8" rx="2"/><path d="M7 8h6"/><path d="M8 16v2.5M12 16v4M16 16v2.5"/>',
    "laundry": '<rect x="4" y="3" width="16" height="18" rx="2.5"/><circle cx="12" cy="13.5" r="4.2"/><path d="M8 6.5h.01M11 6.5h.01"/><path d="M9.8 13.5a2.4 2.4 0 0 1 4.4 0"/>',
    "parkir": '<rect x="4" y="3.5" width="16" height="17" rx="3"/><path d="M10 16.5V8h3.2a2.6 2.6 0 0 1 0 5.2H10"/>',
    "dapur": '<path d="M6 3v7a2 2 0 0 0 2 2v9"/><path d="M10 3v7a2 2 0 0 1-2 2"/><path d="M8 3v5"/><path d="M17 21V3c-2.3 1.2-3.5 3.8-3.5 7.5V13H17"/>',
    "keamanan": '<path d="M12 3 4.5 6v5.5c0 4.4 3.1 7.9 7.5 9.5 4.4-1.6 7.5-5.1 7.5-9.5V6Z"/><path d="m9 12 2.2 2.2L15.2 10"/>',
    "kamar_mandi_dalam": '<path d="M4 12h16v3a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4Z"/><path d="M6 12V6.5a2.5 2.5 0 0 1 4.6-1.3"/><path d="M7 19.5 6 21M17 19.5l1 1.5"/>',
    "furnished": '<path d="M4 18v-6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v6"/><path d="M2.5 18h19"/><path d="M6 10V7a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v3"/><path d="M5 18v2.5M19 18v2.5"/>',
    "bed": '<path d="M3 19V6"/><path d="M3 15h18v4"/><path d="M21 15v-2.5A2.5 2.5 0 0 0 18.5 10H11v5"/><circle cx="7" cy="11.5" r="1.8"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "x": '<path d="M6 6l12 12M18 6 6 18"/>',
    "help": '<circle cx="12" cy="12" r="9"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.4 2.3c-.7.3-1 .9-1 1.6"/><path d="M12 17h.01"/>',
    "wallet": '<path d="M4 7.5A2.5 2.5 0 0 1 6.5 5H18a1 1 0 0 1 1 1v2"/><path d="M4 7.5V17a2 2 0 0 0 2 2h12.5a1.5 1.5 0 0 0 1.5-1.5v-8A1.5 1.5 0 0 0 18.5 8H6a2 2 0 0 1-2-.5Z"/><circle cx="16" cy="13.5" r="1.1" fill="currentColor"/>',
    "route": '<circle cx="6" cy="18" r="2.2"/><circle cx="18" cy="6" r="2.2"/><path d="M8.2 18H15a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h6.8"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
    "users": '<circle cx="9" cy="8.5" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5.6a3.2 3.2 0 0 1 0 5.8"/><path d="M18 14.5a6 6 0 0 1 3 5.5"/>',
    "paw": '<circle cx="6.5" cy="10" r="1.7"/><circle cx="10" cy="6.2" r="1.7"/><circle cx="14" cy="6.2" r="1.7"/><circle cx="17.5" cy="10" r="1.7"/><path d="M12 11.5c-2.6 0-5 2.6-5 5 0 1.6 1.4 2.5 3 2.2 1.1-.2 1.4-.5 2-.5s.9.3 2 .5c1.6.3 3-.6 3-2.2 0-2.4-2.4-5-5-5Z"/>',
    "bolt": '<path d="M13 3 5 13.5h6L10 21l8-10.5h-6Z"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "external": '<path d="M14 4h6v6"/><path d="m20 4-9 9"/><path d="M18 14v4.5a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 4 18.5v-11A1.5 1.5 0 0 1 5.5 6H10"/>',
    "arrow": '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    "back": '<path d="M19 12H5"/><path d="m11 6-6 6 6 6"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6"/>',
    "moon": '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z"/>',
    "auto": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
    "palette": '<path d="M12 3a9 9 0 0 0 0 18c1.3 0 2-.8 2-1.8 0-1-.8-1.4-.8-2.4s.8-1.8 2-1.8H18a3 3 0 0 0 3-3C21 7 17 3 12 3Z"/><circle cx="7.5" cy="11" r="1" fill="currentColor"/><circle cx="10" cy="7.5" r="1" fill="currentColor"/><circle cx="14.5" cy="7.5" r="1" fill="currentColor"/>',
    "sparkle": '<path d="M12 3c.6 4.2 2.8 6.4 7 7-4.2.6-6.4 2.8-7 7-.6-4.2-2.8-6.4-7-7 4.2-.6 6.4-2.8 7-7Z"/><path d="M19 17.5c.2 1.4.9 2.1 2.2 2.3-1.3.2-2 .9-2.2 2.2-.2-1.3-.9-2-2.2-2.2 1.3-.2 2-.9 2.2-2.3Z"/>',
    "grid": '<rect x="3.5" y="3.5" width="7" height="7" rx="1.8"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.8"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.8"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.8"/>',
    "list": '<path d="M8 6.5h12M8 12h12M8 17.5h12"/><path d="M4 6.5h.01M4 12h.01M4 17.5h.01"/>',
    "cap": '<path d="m2.5 9.5 9.5-5 9.5 5-9.5 5Z"/><path d="M6.5 12v4.3c0 1.4 2.5 2.7 5.5 2.7s5.5-1.3 5.5-2.7V12"/><path d="M21.5 9.5v5.5"/>',
    "train": '<rect x="5" y="3" width="14" height="15" rx="3.5"/><path d="M5 11h14"/><path d="M9 14.5h.01M15 14.5h.01"/><path d="m8 21 2-3M16 21l-2-3"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 7.8h.01"/>',
    "shield": '<path d="M12 3 4.5 6v5.5c0 4.4 3.1 7.9 7.5 9.5 4.4-1.6 7.5-5.1 7.5-9.5V6Z"/>',
    "ruler": '<rect x="2.5" y="8" width="19" height="8" rx="1.8" transform="rotate(-30 12 12)"/><path d="m8 9.5 1.2 1.2M11 7.7l1.2 1.2M14 6l1.2 1.2" transform="rotate(0)"/>',
    "tag": '<path d="M3.5 12.2V4.8a1.3 1.3 0 0 1 1.3-1.3h7.4a1.3 1.3 0 0 1 .9.4l8 8a1.3 1.3 0 0 1 0 1.8l-7.4 7.4a1.3 1.3 0 0 1-1.8 0l-8-8a1.3 1.3 0 0 1-.4-.9Z"/><circle cx="8" cy="8" r="1.3"/>',
    "refresh": '<path d="M20 11a8 8 0 0 0-14.3-4.3L4 8.5"/><path d="M4 4v4.5h4.5"/><path d="M4 13a8 8 0 0 0 14.3 4.3L20 15.5"/><path d="M20 20v-4.5h-4.5"/>',
    "inbox": '<path d="M3 13.5 5.8 5.8A2 2 0 0 1 7.7 4.5h8.6a2 2 0 0 1 1.9 1.3L21 13.5"/><path d="M3 13.5V18a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-4.5h-5.2a3.8 3.8 0 0 1-7.6 0Z"/>',
}


def icon(name: str, size: int = 20, stroke: float = 1.8, cls: str = "") -> str:
    """Kembalikan string SVG inline satu baris untuk ikon ``name``."""
    body = _P.get(name, _P["info"])
    c = f' class="{cls}"' if cls else ""
    return (
        f'<svg{c} width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="{stroke}" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true" focusable="false">{body}</svg>'
    )


def mask_uri(name: str, stroke: float = 2.0) -> str:
    """Data-URI SVG untuk dipakai sebagai CSS mask (ikon di dalam widget Streamlit)."""
    body = _P.get(name, _P["info"]).replace('"', "'")
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
        f"stroke='black' stroke-width='{stroke}' stroke-linecap='round' stroke-linejoin='round'>{body}</svg>"
    )
    svg = svg.replace("<", "%3C").replace(">", "%3E").replace("#", "%23")
    return f'url("data:image/svg+xml,{svg}")'


FASILITAS_ICON = {
    "wifi": "wifi", "ac": "ac", "laundry": "laundry", "parkir": "parkir",
    "dapur": "dapur", "keamanan": "keamanan", "kamar_mandi_dalam": "kamar_mandi_dalam",
}
