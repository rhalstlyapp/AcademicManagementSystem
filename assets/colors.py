"""Palet warna & tipografi aplikasi SIAKAD.

Tema:
    Academic Forest (POLNES)

Prinsip:
- Profesional.
- Bersih.
- Nyaman untuk membaca data akademik.
- Menggunakan hijau sebagai identitas utama.
- Konstanta lama dipertahankan agar halaman lama
  tetap kompatibel.
"""


# ============================================================
# BRAND
# ============================================================

PRIMARY_COLOR = "#36592D"
PRIMARY_DARK = "#223A1C"
PRIMARY_HOVER = "#2B4824"

PRIMARY_LIGHT = "#D7E6D2"

PRIMARY_ACCENT = "#4A773E"
PRIMARY_ACCENT_SOFT = "#36592D"

PRIMARY_GRADIENT_TOP = "#36592D"
PRIMARY_GRADIENT_BOT = "#192B14"


# ============================================================
# SURFACE
# ============================================================

BG_COLOR = "#F4F6F3"

CARD_BG = "#FFFFFF"

SURFACE_ELEVATED = "#FFFFFF"

SURFACE_MUTED = "#E6ECE4"

BORDER_COLOR = "#CBD5C8"


# ============================================================
# INPUT
# ============================================================

INPUT_BORDER = "#BFCBB9"

INPUT_BORDER_FOCUS = "#36592D"

FOCUS_RING = "#4A773E"


# ============================================================
# TAB
# ============================================================

TAB_ACTIVE_BG = "#36592D"

TAB_IDLE_BG = "#E2E9DF"


# ============================================================
# TEXT
# ============================================================

TEXT_DARK = "#182216"

TEXT_MUTED = "#556452"


# ============================================================
# STATUS
# ============================================================

SUCCESS_COLOR = "#246A3B"
SUCCESS_BG = "#E3F3E8"

WARNING_COLOR = "#9A6700"
WARNING_BG = "#FDF3D7"

DANGER_COLOR = "#B42318"
DANGER_BG = "#FEECEB"

INFO_COLOR = "#1D5B79"
INFO_BG = "#E3F0F7"


# ============================================================
# ROLE
# ============================================================

ROLE_ADMIN_BG = "#223A1C"

ROLE_DOSEN_BG = "#1D5B79"

ROLE_MHS_BG = "#4A773E"


# ============================================================
# SIDEBAR
# ============================================================

SIDEBAR_BG = "#1B2E16"

SIDEBAR_ACTIVE = "#4A773E"

SIDEBAR_HOVER = "#274020"

SIDEBAR_TEXT = "#DCE5D9"


# ============================================================
# FONT
# ============================================================

FONT_FAMILY = "Segoe UI"

FONT_BRAND = (
    "Segoe UI",
    26,
    "bold",
)

FONT_TITLE = (
    "Segoe UI",
    22,
    "bold",
)

FONT_HEADING = (
    "Segoe UI",
    14,
    "bold",
)

FONT_BOLD = (
    "Segoe UI",
    10,
    "bold",
)

FONT_BODY = (
    "Segoe UI",
    10,
)

FONT_SMALL = (
    "Segoe UI",
    9,
)

FONT_BUTTON = (
    "Segoe UI",
    10,
    "bold",
)

FONT_LINK = (
    "Segoe UI",
    10,
    "bold",
)


# ============================================================
# PALETTE DICTIONARY
# ============================================================

ACADEMIC_COLOR_PALETTE = {
    "bg_color": BG_COLOR,
    "card_bg": CARD_BG,
    "alt_bg": SURFACE_MUTED,
    "text_dark": TEXT_DARK,
    "primary_color": PRIMARY_COLOR,
    "accent_color": PRIMARY_ACCENT,
    "sidebar_bg": SIDEBAR_BG,
}
