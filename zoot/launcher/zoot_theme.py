# SPDX-License-Identifier: GPL-3.0-or-later
"""ZooT-PC launcher look: night blue, polished silver and old gold, the colours of the ZooT
shield. Fonts: Cinzel (titles) and Inter (text), SIL Open Font License, in assets/fonts.
Rounded buttons, switches and the game card are drawn by Pillow at 4x and scaled down.
Supports dark and light themes."""
import ctypes
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from PIL import Image, ImageDraw, ImageFilter, ImageTk

if getattr(sys, "frozen", False):
    ASSETS = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent)) / "assets"
else:
    ASSETS = Path(__file__).resolve().parent / "assets"

# Theme colors - Dark theme (default)
DARK = {
    "name": "dark",
    "BG": "#0a1120",
    "SIDE": "#070c18",
    "PANEL": "#101a2e",
    "CARD": "#15223b",
    "BORDER": "#283a5e",
    "TEXT_STRONG": "#fbe6a6",
    "TEXT": "#efd690",
    "MUTED": "#a8935c",
    "SILVER": "#d9bd6a",
    "GOLD": "#dcb44e",
    "GOLD_LIGHT": "#f2d98d",
    "GOLD_DARK": "#8a6a1e",
    "GREEN": "#4c9d62",
    "RED": "#ef5350",
    "BUTTON_PRIMARY_TOP": "#f2d98d",
    "BUTTON_PRIMARY_BOTTOM": "#dcb44e",
    "BUTTON_PRIMARY_HOVER_TOP": "#dcb44e",
    "BUTTON_PRIMARY_HOVER_BOTTOM": "#8a6a1e",
    "BUTTON_SECONDARY_TOP": "#2c3f66",
    "BUTTON_SECONDARY_BOTTOM": "#1c2b48",
    "BUTTON_SECONDARY_HOVER_TOP": "#22324f",
    "BUTTON_SECONDARY_HOVER_BOTTOM": "#172440",
    "BUTTON_BORDER_HOVER": "#4a5f8a",
    "BUTTON_BORDER_NORMAL": "#283a5e",
    "BUTTON_TEXT_PRIMARY": "#0a1120",
    "BUTTON_TEXT_SECONDARY": "#efd690",
    "SWITCH_ON_TRACK": "#4c9d62",
    "SWITCH_OFF_TRACK": "#26324a",
    "SWITCH_ON_KNOB": "#f2d98d",
    "SWITCH_OFF_KNOB": "#d9bd6a",
    "SWITCH_ON_BORDER": "#dcb44e",
    "SWITCH_OFF_BORDER": "#283a5e",
    "HERO_TOP": "#1b2c4c",
    "HERO_BOTTOM": "#0b1426",
    "HERO_OVERLAY": "#0a1120",
    "HERO_FADE": "#0a1120",
    "CARD_EDGE": "#283a5e",
    "COMBOBOX_BG": "#15223b",
    "COMBOBOX_FG": "#efd690",
    "COMBOBOX_ARROW": "#dcb44e",
    "COMBOBOX_BORDER": "#283a5e",
    "COMBOBOX_FOCUS": "#dcb44e",
    "COMBOBOX_SELECT_BG": "#8a6a1e",
    "SCALE_BG": "#101a2e",
    "SCALE_TROUGH": "#15223b",
    "SCALE_BORDER": "#283a5e",
    "SCALE_THUMB": "#dcb44e",
    "SCALE_THUMB_HOVER": "#8a6a1e",
    "LOG_BG": "#101a2e",
    "LOG_FG": "#efd690",
}

# Theme colors - Light theme
LIGHT = {
    "name": "light",
    "BG": "#f5f0e8",
    "SIDE": "#e8e0d0",
    "PANEL": "#fff8f0",
    "CARD": "#fffdf8",
    "BORDER": "#d4c4a8",
    "TEXT_STRONG": "#5d4a1a",
    "TEXT": "#7d6a2e",
    "MUTED": "#a8935c",
    "SILVER": "#b8964a",
    "GOLD": "#c49a2a",
    "GOLD_LIGHT": "#d4b05a",
    "GOLD_DARK": "#8a6a1e",
    "GREEN": "#3d7a4f",
    "RED": "#c44a4a",
    "BUTTON_PRIMARY_TOP": "#d4b05a",
    "BUTTON_PRIMARY_BOTTOM": "#c49a2a",
    "BUTTON_PRIMARY_HOVER_TOP": "#c49a2a",
    "BUTTON_PRIMARY_HOVER_BOTTOM": "#8a6a1e",
    "BUTTON_SECONDARY_TOP": "#e8e0d0",
    "BUTTON_SECONDARY_BOTTOM": "#dcd0b8",
    "BUTTON_SECONDARY_HOVER_TOP": "#dcd0b8",
    "BUTTON_SECONDARY_HOVER_BOTTOM": "#c8b898",
    "BUTTON_BORDER_HOVER": "#b8964a",
    "BUTTON_BORDER_NORMAL": "#d4c4a8",
    "BUTTON_TEXT_PRIMARY": "#1a1a1a",
    "BUTTON_TEXT_SECONDARY": "#3d3d3d",
    "SWITCH_ON_TRACK": "#3d7a4f",
    "SWITCH_OFF_TRACK": "#d4c4a8",
    "SWITCH_ON_KNOB": "#f5e8c0",
    "SWITCH_OFF_KNOB": "#e8d8b0",
    "SWITCH_ON_BORDER": "#c49a2a",
    "SWITCH_OFF_BORDER": "#b8964a",
    "HERO_TOP": "#e8e0d0",
    "HERO_BOTTOM": "#dcd0b8",
    "HERO_OVERLAY": "#f5f0e8",
    "HERO_FADE": "#f5f0e8",
    "CARD_EDGE": "#d4c4a8",
    "COMBOBOX_BG": "#fffdf8",
    "COMBOBOX_FG": "#3d3d3d",
    "COMBOBOX_ARROW": "#c49a2a",
    "COMBOBOX_BORDER": "#d4c4a8",
    "COMBOBOX_FOCUS": "#c49a2a",
    "COMBOBOX_SELECT_BG": "#d4b05a",
    "SCALE_BG": "#fff8f0",
    "SCALE_TROUGH": "#fffdf8",
    "SCALE_BORDER": "#d4c4a8",
    "SCALE_THUMB": "#c49a2a",
    "SCALE_THUMB_HOVER": "#8a6a1e",
    "LOG_BG": "#fff8f0",
    "LOG_FG": "#3d3d3d",
}

# Current theme (starts as dark)
CURRENT = DARK

# Expose individual color constants for backward compatibility
NIGHT = CURRENT["BG"]
SIDE = CURRENT["SIDE"]
TEXT_STRONG = CURRENT["TEXT_STRONG"]
PANEL = CURRENT["PANEL"]
CARD = CURRENT["CARD"]
BORDER = CURRENT["BORDER"]
TEXT = CURRENT["TEXT"]
MUTED = CURRENT["MUTED"]
SILVER = CURRENT["SILVER"]
GOLD = CURRENT["GOLD"]
GOLD_LIGHT = CURRENT["GOLD_LIGHT"]
GOLD_DARK = CURRENT["GOLD_DARK"]
GREEN = CURRENT["GREEN"]
RED = CURRENT["RED"]

HEAD = HEAD_BOLD = "Georgia"
BODY = BODY_SEMI = "Segoe UI"
ICONS = "Segoe MDL2 Assets"
SS = 4

# Segoe Fluent Icons (Windows 11) / Segoe MDL2 Assets (Windows 10), as in the SotC-PC launcher.
ICON = {
    "play": "",
    "display": "",
    "gameplay": "",
    "language": "",
    "saves": "",
    "help": "",
    "log": "",
    "folder": "",
    "controls": "",
}

THEMES = {"dark": DARK, "light": LIGHT}


def set_theme(name):
    """Switch the active theme."""
    global CURRENT, NIGHT, SIDE, TEXT_STRONG, PANEL, CARD, BORDER, TEXT, MUTED, SILVER, GOLD
    global GOLD_LIGHT, GOLD_DARK, GREEN, RED
    if name in THEMES:
        CURRENT = THEMES[name]
        NIGHT = CURRENT["BG"]
        SIDE = CURRENT["SIDE"]
        TEXT_STRONG = CURRENT["TEXT_STRONG"]
        PANEL = CURRENT["PANEL"]
        CARD = CURRENT["CARD"]
        BORDER = CURRENT["BORDER"]
        TEXT = CURRENT["TEXT"]
        MUTED = CURRENT["MUTED"]
        SILVER = CURRENT["SILVER"]
        GOLD = CURRENT["GOLD"]
        GOLD_LIGHT = CURRENT["GOLD_LIGHT"]
        GOLD_DARK = CURRENT["GOLD_DARK"]
        GREEN = CURRENT["GREEN"]
        RED = CURRENT["RED"]


def get_theme():
    """Get the current theme name."""
    return CURRENT["name"]


def rgba(color, alpha=255):
    c = color.lstrip("#")
    return tuple(int(c[i : i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4))


def vgrad(size, top, bottom):
    img = Image.new("RGBA", size)
    d = ImageDraw.Draw(img)
    for y in range(size[1]):
        d.line([(0, y), (size[0], y)], fill=mix(top, bottom, y / max(1, size[1] - 1)))
    return img


def rounded_mask(size, radius):
    big = Image.new("L", (size[0] * SS, size[1] * SS), 0)
    ImageDraw.Draw(big).rounded_rectangle([0, 0, big.width - 1, big.height - 1], radius * SS, fill=255)
    return big.resize(size, Image.LANCZOS)


def button_image(size, primary, hover, bg):
    w, h = size
    img = Image.new("RGBA", size, rgba(bg))
    if primary:
        top, bottom = (
            (rgba(CURRENT["BUTTON_PRIMARY_HOVER_TOP"]), rgba(CURRENT["BUTTON_PRIMARY_HOVER_BOTTOM"]))
            if hover
            else (rgba(CURRENT["BUTTON_PRIMARY_TOP"]), rgba(CURRENT["BUTTON_PRIMARY_BOTTOM"]))
        )
    else:
        top, bottom = (
            (rgba(CURRENT["BUTTON_SECONDARY_HOVER_TOP"]), rgba(CURRENT["BUTTON_SECONDARY_HOVER_BOTTOM"]))
            if hover
            else (rgba(CURRENT["BUTTON_SECONDARY_TOP"]), rgba(CURRENT["BUTTON_SECONDARY_BOTTOM"]))
        )
    fill = vgrad(size, top, bottom)
    img.paste(fill, (0, 0), rounded_mask(size, h // 2 if h < 40 else 12))
    border = Image.new("L", (w * SS, h * SS), 0)
    r = (h // 2 if h < 40 else 12) * SS
    ImageDraw.Draw(border).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], r, outline=255, width=2 * SS)
    edge = rgba(CURRENT["BUTTON_BORDER_HOVER"] if hover else CURRENT["BUTTON_BORDER_NORMAL"])
    img.paste(Image.new("RGBA", size, edge), (0, 0), border.resize(size, Image.LANCZOS))
    return img


class Button(tk.Label):
    """A rounded gold (primary) or blue button drawn as an image, with a hover state."""

    def __init__(self, parent, text, command, primary=False, big=False, small=False):
        bg = parent.cget("bg")
        font = (HEAD_BOLD, 18) if big else ((BODY_SEMI, 9) if small else (BODY_SEMI, 11))
        w = 230 if big else (90 if small else 200)
        h = 56 if big else (30 if small else 38)
        self.images = {k: ImageTk.PhotoImage(button_image((w, h), primary, k, bg)) for k in (False, True)}
        text_color = CURRENT["BUTTON_TEXT_PRIMARY"] if primary else CURRENT["BUTTON_TEXT_SECONDARY"]
        super().__init__(
            parent,
            image=self.images[False],
            text=text,
            compound="center",
            font=font,
            fg=text_color,
            bg=bg,
            cursor="hand2",
            bd=0,
        )
        self.command = command

        def on_enter(_):
            self.config(image=self.images[True])

        def on_leave(_):
            self.config(image=self.images[False])

        def on_click(_):
            self.command()

        self.bind("<Enter>", on_enter)
        self.bind("<Leave>", on_leave)
        self.bind("<Button-1>", on_click)


class Switch(tk.Label):
    """An on/off switch: green track with a gold knob when on, dark when off."""

    def __init__(self, parent, value, on_change):
        bg = parent.cget("bg")
        self.value = bool(value)
        self.on_change = on_change
        self.images = {v: ImageTk.PhotoImage(self.draw(v, bg)) for v in (False, True)}
        super().__init__(parent, image=self.images[self.value], bg=bg, cursor="hand2", bd=0)
        self.bind("<Button-1>", self.toggle)

    @staticmethod
    def draw(on, bg):
        w, h = 46, 24
        big = Image.new("RGBA", (w * SS, h * SS), rgba(bg))
        d = ImageDraw.Draw(big)
        d.rounded_rectangle(
            [0, 0, w * SS - 1, h * SS - 1],
            h * SS // 2,
            fill=rgba(CURRENT["SWITCH_ON_TRACK"] if on else CURRENT["SWITCH_OFF_TRACK"]),
            outline=rgba(CURRENT["SWITCH_ON_BORDER"] if on else CURRENT["SWITCH_OFF_BORDER"]),
            width=SS * 2,
        )
        r = (h - 8) * SS // 2
        cx = (w - h // 2) * SS if on else (h // 2) * SS
        cy = h * SS // 2
        d.ellipse(
            [cx - r, cy - r, cx + r, cy + r], fill=rgba(CURRENT["SWITCH_ON_KNOB"] if on else CURRENT["SWITCH_OFF_KNOB"])
        )
        return big.resize((w, h), Image.LANCZOS)

    def toggle(self, _=None):
        self.value = not self.value
        self.config(image=self.images[self.value])
        self.on_change(self.value)

    def set(self, value):
        """Shows `value` without calling on_change (another page changed the option)."""
        self.value = bool(value)
        self.config(image=self.images[self.value])


def hero_card(size, art, fallback):
    """The game card: the player's own game art over a blurred, darkened copy of itself, in a
    rounded frame with a silver edge and a dark fade at the bottom for the title. Without art,
    the ZooT shield on night blue."""
    w, h = size
    card = Image.new("RGBA", size, rgba(CURRENT["BG"]))
    src = None
    if art:
        try:
            src = Image.open(art).convert("RGBA")
        except OSError:
            src = None
    base = vgrad(size, rgba(CURRENT["HERO_TOP"]), rgba(CURRENT["HERO_BOTTOM"]))
    if src is not None and src.width / src.height > 1.2:
        # A wide picture (a cover or a screenshot): it fills the whole card.
        scale = max(w / src.width, h / src.height)
        full = src.resize((int(src.width * scale) + 1, int(src.height * scale) + 1), Image.LANCZOS)
        left = (full.width - w) // 2
        top = max(0, int((full.height - h) * 0.35))
        base = full.crop((left, top, left + w, top + h))
    elif src is not None:
        # blurred background filling the card
        scale = max(w / src.width, h / src.height)
        bg = src.resize((int(src.width * scale) + 1, int(src.height * scale) + 1), Image.LANCZOS)
        bg = bg.crop(((bg.width - w) // 2, (bg.height - h) // 2, (bg.width - w) // 2 + w, (bg.height - h) // 2 + h))
        bg = bg.filter(ImageFilter.GaussianBlur(28))
        base = Image.blend(bg, Image.new("RGBA", size, rgba(CURRENT["HERO_OVERLAY"])), 0.45)
        # the art itself, square, centred in the upper part
        side = int(min(h * 0.68, w * 0.5))
        fg = src.resize((side, side), Image.LANCZOS)
        shadow = Image.new("RGBA", size, (0, 0, 0, 0))
        sm = Image.new("L", size, 0)
        sm.paste(rounded_mask((side, side), 18), ((w - side) // 2 + 6, int(h * 0.07) + 10))
        shadow.paste(Image.new("RGBA", size, (0, 0, 0, 170)), (0, 0), sm)
        base = Image.alpha_composite(base, shadow.filter(ImageFilter.GaussianBlur(12)))
        base.paste(fg, ((w - side) // 2, int(h * 0.07)), rounded_mask((side, side), 18))
    else:
        try:
            shield = Image.open(fallback).convert("RGBA")
            side = int(min(h * 0.62, w * 0.5))
            shield = shield.resize((side, side), Image.LANCZOS)
            base.alpha_composite(shield, ((w - side) // 2, int(h * 0.07)))
        except OSError:
            pass
    # bottom fade for the title
    fade = Image.new("RGBA", size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(fade)
    start = int(h * 0.62)
    for y in range(start, h):
        a = int(230 * ((y - start) / max(1, h - start)) ** 1.2)
        fd.line([(0, y), (w, y)], fill=rgba(CURRENT["HERO_FADE"], a))
    base = Image.alpha_composite(base, fade)
    card.paste(base, (0, 0), rounded_mask(size, 16))
    # silver edge
    edge = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(edge).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], 16 * SS, outline=255, width=2 * SS)
    card.paste(Image.new("RGBA", size, rgba(CURRENT["CARD_EDGE"])), (0, 0), edge.resize(size, Image.LANCZOS))
    return card


def pill(w, h, fill, outline, bg):
    """A rounded card for the side bar (the current page, the hovered one, the gold accent)."""
    big = Image.new("RGBA", (w * SS, h * SS), rgba(bg))
    ImageDraw.Draw(big).rounded_rectangle(
        [0, 0, w * SS - 1, h * SS - 1],
        min(8, h // 2) * SS,
        fill=rgba(fill),
        outline=rgba(outline) if outline else None,
        width=SS,
    )
    return ImageTk.PhotoImage(big.resize((w, h), Image.LANCZOS))


FONTS_LOADED = False


def _pick_font(families, *names):
    """Pick the first available font from the list."""
    return next((n for n in names if n in families), names[-1])


def load_fonts(root, lang="pt"):
    """Picks the fonts for the launcher language. Cinzel and Inter are Latin (Inter also has
    Cyrillic): Japanese and Korean use Windows' own UI fonts, Russian titles use Georgia."""
    global HEAD, HEAD_BOLD, BODY, BODY_SEMI, ICONS, FONTS_LOADED
    _load_bundled(root)
    import tkinter.font as tkfont

    families = set(tkfont.families(root))
    if lang == "ja":
        BODY = BODY_SEMI = _pick_font(families, "Yu Gothic UI", "Meiryo UI", "Meiryo", "MS UI Gothic")
        HEAD = HEAD_BOLD = _pick_font(families, "Yu Gothic UI Semibold", "Yu Gothic UI", "Meiryo", "MS UI Gothic")
    elif lang == "ko":
        BODY = BODY_SEMI = _pick_font(families, "Malgun Gothic", "Gulim")
        HEAD = HEAD_BOLD = _pick_font(families, "Malgun Gothic Semilight", "Malgun Gothic", "Gulim")
    elif lang == "ru":
        HEAD = HEAD_BOLD = _pick_font(families, "Georgia", "Times New Roman")
    ICONS = _pick_font(families, "Segoe Fluent Icons", "Segoe MDL2 Assets")


def _load_bundled(root):
    global HEAD, HEAD_BOLD, BODY, BODY_SEMI, ICONS, FONTS_LOADED
    import tkinter.font as tkfont

    if not FONTS_LOADED:
        for path in sorted((ASSETS / "fonts").glob("*.ttf")):
            try:
                ctypes.windll.gdi32.AddFontResourceExW(str(path), 0x10, 0)  # FR_PRIVATE
            except (AttributeError, OSError):
                pass
        FONTS_LOADED = True
    families = set(tkfont.families(root))
    HEAD = _pick_font(families, "Cinzel SemiBold", "Georgia")
    HEAD_BOLD = _pick_font(families, "Cinzel Bold", "Cinzel SemiBold", "Georgia")
    BODY = _pick_font(families, "Inter", "Segoe UI")
    BODY_SEMI = _pick_font(families, "Inter SemiBold", "Inter", "Segoe UI Semibold")
    ICONS = _pick_font(families, "Segoe Fluent Icons", "Segoe MDL2 Assets")


def apply(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        "Zoot.TCombobox",
        fieldbackground=CURRENT["COMBOBOX_BG"],
        background=CURRENT["COMBOBOX_BG"],
        foreground=CURRENT["COMBOBOX_FG"],
        arrowcolor=CURRENT["COMBOBOX_ARROW"],
        bordercolor=CURRENT["COMBOBOX_BORDER"],
        lightcolor=CURRENT["COMBOBOX_BG"],
        darkcolor=CURRENT["COMBOBOX_BG"],
        selectbackground=CURRENT["COMBOBOX_BG"],
        selectforeground=CURRENT["COMBOBOX_FG"],
        padding=4,
    )
    style.map(
        "Zoot.TCombobox",
        fieldbackground=[("readonly", CURRENT["COMBOBOX_BG"])],
        foreground=[("readonly", CURRENT["COMBOBOX_FG"]), ("!disabled", CURRENT["COMBOBOX_FG"])],
        selectforeground=[("readonly", CURRENT["COMBOBOX_FG"]), ("!disabled", CURRENT["COMBOBOX_FG"])],
        selectbackground=[("readonly", CURRENT["COMBOBOX_BG"]), ("!disabled", CURRENT["COMBOBOX_BG"])],
        bordercolor=[("focus", CURRENT["COMBOBOX_FOCUS"])],
    )
    root.option_add("*TCombobox*Listbox.background", CURRENT["COMBOBOX_BG"])
    root.option_add("*TCombobox*Listbox.foreground", CURRENT["COMBOBOX_FG"])
    root.option_add("*TCombobox*Listbox.selectBackground", CURRENT["COMBOBOX_SELECT_BG"])
    root.option_add("*TCombobox*Listbox.font", (BODY, 10))
    style.configure(
        "Zoot.Horizontal.TScale",
        background=CURRENT["SCALE_BG"],
        troughcolor=CURRENT["SCALE_TROUGH"],
        bordercolor=CURRENT["SCALE_BORDER"],
        lightcolor=CURRENT["SCALE_THUMB"],
        darkcolor=CURRENT["SCALE_THUMB_HOVER"],
    )
    return style
