"""Sistem tema KosMate: mode (Terang / Gelap / Otomatis) dan palet warna aksen."""
from __future__ import annotations

import colorsys
from pathlib import Path

from ui.icons import mask_uri

MODES = ["Terang", "Gelap", "Otomatis"]
MODE_ICON = {"Terang": "sun", "Gelap": "moon", "Otomatis": "auto"}
DEFAULT_MODE = "Terang"
DEFAULT_PALETTE = "Zamrud"

# Warna primer bawaan Streamlit di .streamlit/config.toml (dipakai sebagai acuan hue-shift
# untuk slider/checkbox bawaan Streamlit agar ikut berganti warna).
BASE_PRIMARY = "#0b8f7e"

# a/a2 = gradien aksen, tl/td = warna teks aksen (terang/gelap), h = tiga warna hero.
PALETTES: dict[str, dict] = {
    "Zamrud": {
        "a": "#0b8f7e", "a2": "#19b394", "tl": "#07715f", "td": "#5eead4",
        "h": ("#0a3733", "#0b8f7e", "#5ccfa5"),
        "light": dict(bg="#f2f8f6", tint="#eaf5f2", line="#dcebe7", soft="#e0f3ee"),
        "dark": dict(bg="#071311", surface="#0e1d1b", tint="#142826", line="#223a37", soft="#12302c"),
    },
    "Samudra": {
        "a": "#2563eb", "a2": "#0ea5c6", "tl": "#1d4ed8", "td": "#8ab8ff",
        "h": ("#0b2554", "#2563eb", "#38d0ee"),
        "light": dict(bg="#f2f6fd", tint="#e9f0fc", line="#dbe4f4", soft="#e2ecfd"),
        "dark": dict(bg="#070d1a", surface="#0f1930", tint="#152342", line="#243557", soft="#14264d"),
    },
    "Senja": {
        "a": "#e8590c", "a2": "#f59f00", "tl": "#c2410c", "td": "#ffab73",
        "h": ("#6b2306", "#e8590c", "#ffb347"),
        "light": dict(bg="#fff7f1", tint="#fdeee3", line="#f3e1d3", soft="#fde8d8"),
        "dark": dict(bg="#140b07", surface="#20130d", tint="#2a1a12", line="#43291b", soft="#3a2013"),
    },
    "Ametis": {
        "a": "#7c3aed", "a2": "#d946ef", "tl": "#6d28d9", "td": "#c9a8ff",
        "h": ("#33106b", "#7c3aed", "#e879f9"),
        "light": dict(bg="#f8f4ff", tint="#f0e9fd", line="#e5dcf5", soft="#ede3fd"),
        "dark": dict(bg="#0d0918", surface="#181129", tint="#20173a", line="#33264f", soft="#2a1b4d"),
    },
    "Mawar": {
        "a": "#e11d48", "a2": "#fb7185", "tl": "#be123c", "td": "#ff8fa8",
        "h": ("#6d0f2b", "#e11d48", "#ff8fa3"),
        "light": dict(bg="#fff4f6", tint="#fde9ee", line="#f4dbe2", soft="#fde5eb"),
        "dark": dict(bg="#14090c", surface="#211017", tint="#2b1620", line="#43202d", soft="#3d1522"),
    },
}
PALETTE_NAMES = list(PALETTES)

FONT_IMPORT = ("@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800"
               "&family=Manrope:wght@600;700;800&display=swap');")


def _hue(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return colorsys.rgb_to_hls(r, g, b)[0] * 360


def _vars_block(p: dict, dark: bool) -> str:
    hue = round(_hue(p["a"]) - _hue(BASE_PRIMARY), 1)
    if dark:
        d = p["dark"]
        v = {
            "bg": d["bg"], "surface": d["surface"], "surface2": d["tint"], "line": d["line"],
            "soft": d["soft"], "text": "#e8f1f0", "muted": "#93a8a6", "atext": p["td"],
            "input": d["tint"], "glow": f"{p['a']}33", "ring": f"{p['a']}55",
            "shadow": "0 10px 30px rgba(0,0,0,.35)", "shadow-lg": "0 24px 60px rgba(0,0,0,.5)",
            "side": d["surface"], "ph1": d["tint"], "ph2": d["soft"], "scheme": "dark",
            "warn-bg": "#3b2d0e", "warn-tx": "#ffd779", "err-bg": "#3d1519", "err-tx": "#ffb3b8",
            "ok-bg": "#0f3326", "ok-tx": "#7ee2b0",
        }
    else:
        l = p["light"]
        v = {
            "bg": l["bg"], "surface": "#ffffff", "surface2": l["tint"], "line": l["line"],
            "soft": l["soft"], "text": "#13252b", "muted": "#5a6e76", "atext": p["tl"],
            "input": "#ffffff", "glow": f"{p['a']}26", "ring": f"{p['a']}40",
            "shadow": "0 8px 26px rgba(20,50,45,.07)", "shadow-lg": "0 22px 50px rgba(20,50,45,.16)",
            "side": "#ffffff", "ph1": l["tint"], "ph2": l["soft"], "scheme": "light",
            "warn-bg": "#fff4d6", "warn-tx": "#7a5a10", "err-bg": "#fde8ea", "err-tx": "#9b1c2c",
            "ok-bg": "#e1f6ea", "ok-tx": "#17653f",
        }
    v.update({"accent": p["a"], "accent2": p["a2"], "h1": p["h"][0], "h2": p["h"][1],
              "h3": p["h"][2], "hue": f"{hue}deg"})
    return ";".join(f"--{k}:{val}" for k, val in v.items())


def theme_variables(mode: str, palette: str) -> str:
    p = PALETTES.get(palette, PALETTES[DEFAULT_PALETTE])
    light = _vars_block(p, dark=False)
    dark = _vars_block(p, dark=True)
    if mode == "Gelap":
        css = f":root{{{dark};color-scheme:dark}}"
    elif mode == "Otomatis":
        css = (f":root{{{light};color-scheme:light}}"
               f"@media (prefers-color-scheme: dark){{:root{{{dark};color-scheme:dark}}}}")
    else:
        css = f":root{{{light};color-scheme:light}}"
    # swatch warna pada pemilih palet di sidebar
    extra = []
    for name in PALETTE_NAMES:
        pp = PALETTES[name]
        extra.append(
            f".stApp .st-key-pal_{name} button[data-testid^=\"stBaseButton\"]{{background:linear-gradient(135deg,{pp['a']},{pp['a2']}) !important;"
            f"--sw:{pp['a']}}}"
        )
    extra.append(
        ".st-key-s_keyword [data-baseweb=\"input\"]::before{"
        f"-webkit-mask-image:{mask_uri('search')};mask-image:{mask_uri('search')}}}"
    )
    return css + "".join(extra)


def build_css(mode: str, palette: str) -> str:
    base = (Path(__file__).parent / "style.css").read_text(encoding="utf-8")
    # @import hanya valid di awal stylesheet, jadi diletakkan sebelum variabel tema.
    return f"<style>{FONT_IMPORT}\n{theme_variables(mode, palette)}\n{base}</style>"


def inject(st, mode: str, palette: str) -> None:
    st.markdown(build_css(mode, palette), unsafe_allow_html=True)
