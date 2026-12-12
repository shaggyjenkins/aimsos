#!/usr/bin/env python3
"""Generate the AIMS-OS xfwm4 window themes (AIMS-Dark, AIMS-Light).

Design match: flat grey frame with a 2px bevel, black 26px title bar with white title text,
small bevelled square buttons. Accent (red in dark, blue in light) shows on hover and press.

Writes XPM files + themerc into
  variants/xfce/includes.chroot/usr/share/themes/AIMS-<Mode>/xfwm4/
Run from the repo root:  python3 tools/gen-xfwm4-theme.py
Output is committed, so the image build does not need to run this.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "variants/xfce/includes.chroot/usr/share/themes"
TH, BW = 26, 4          # title height, border width
BTN = 18                # button size


FRAME = {
    "dark":  dict(face="#2f2f32", hi="#5a5a60", lo="#050505"),
    "light": dict(face="#d8dde6", hi="#f4f6fa", lo="#8a94a6"),
}
ACCENT = {   # winsel / deep from etc/aims-os/<mode>.toml
    "dark":  dict(hover="#7a1414", press="#8f1a1a", bright="#ff4a3d"),
    "light": dict(hover="#1c4fa0", press="#0b3d91", bright="#1c6ad6"),
}


def xpm(name, rows):
    """rows: list of lists of '#rrggbb' or None (transparent)."""
    h, w = len(rows), len(rows[0])
    cols = sorted({c for r in rows for c in r if c})
    alpha = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    codes = {}
    for i, c in enumerate(cols):
        codes[c] = alpha[i // len(alpha)] + alpha[i % len(alpha)]
    lines = ["/* XPM */", f"static char * {name}[] = {{", f'"{w} {h} {len(cols) + 1} 2",', '"  c None",']
    for c in cols:
        lines.append(f'"{codes[c]} c {c}",')
    for r in rows:
        lines.append('"' + "".join(codes[c] if c else "  " for c in r) + '",')
    lines[-1] = lines[-1].rstrip(",")
    return "\n".join(lines) + "\n};\n"


def grid(w, h, fill):
    return [[fill] * w for _ in range(h)]


def frame_images(mode, active):
    f = FRAME[mode]
    face, hi, lo = f["face"], f["hi"], f["lo"]
    title = "#000000" if active else "#1a1a1d"
    out = {}
    # side borders: tile 1 tall is enough; use 4 for stable rendering
    left = [[hi, face, face, lo] for _ in range(4)]
    right = [[lo, face, face, hi] for _ in range(4)]
    out["left"] = left
    out["right"] = right
    # bottom: rows inner -> outer
    bottom = [[hi] * 4, [face] * 4, [face] * 4, [lo] * 4]
    out["bottom"] = bottom
    cw = 16
    bl = [[(hi if x == 0 else bottom[r][0]) for x in range(cw)] for r in range(4)]
    br = [[(lo if x == cw - 1 else bottom[r][0]) for x in range(cw)] for r in range(4)]
    out["bottom-left"], out["bottom-right"] = bl, br
    # title row corners: frame colour for BW columns, black beyond
    tl = [[(face if x else hi) for x in range(BW)] for _ in range(TH)]
    tl[0] = [hi] * BW
    tr = [[(lo if x == BW - 1 else face) for x in range(BW)] for _ in range(TH)]
    tr[0] = [hi] * BW
    out["top-left"], out["top-right"] = tl, tr
    # title strips (all five identical: flat black with a light top edge)
    strip = [[hi] * 8] + [[title] * 8 for _ in range(TH - 1)]
    for i in range(1, 6):
        out[f"title-{i}"] = strip
    return out


def glyph(name, g):
    """Return set of (x,y) lit pixels on a BTN x BTN grid."""
    px = set()
    if name == "close":
        for i in range(8):
            for d in (0, 1):
                px.add((5 + i + d, 5 + i)); px.add((12 - i + d - 1, 5 + i))
    elif name == "hide":
        for x in range(5, 13):
            px.add((x, 11)); px.add((x, 12))
    elif name == "maximize":
        for x in range(5, 13):
            px.add((x, 5)); px.add((x, 6)); px.add((x, 12))
        for y in range(5, 13):
            px.add((5, y)); px.add((12, y))
    elif name == "maximize-toggled":
        for x in range(4, 11):
            px.add((x, 7)); px.add((x, 12))
        for y in range(7, 13):
            px.add((4, y)); px.add((10, y))
        for x in range(7, 14):
            px.add((x, 4)); px.add((x, 5))
        for y in range(4, 10):
            px.add((13, y))
    elif name == "shade":
        for x in range(5, 13):
            px.add((x, 5)); px.add((x, 6))
        for i in range(3):
            for x in range(8 - i, 10 + i):
                px.add((x, 9 + i))
    elif name == "shade-toggled":
        for x in range(5, 13):
            px.add((x, 5)); px.add((x, 6))
        for i in range(3):
            for x in range(7 + i, 11 - i):
                px.add((x, 9 + i))
    elif name == "stick":
        for x in range(7, 11):
            for y in range(7, 11):
                px.add((x, y))
    elif name == "stick-toggled":
        for x in range(5, 13):
            for y in range(5, 13):
                if x in (5, 12) or y in (5, 12):
                    px.add((x, y))
        for x in range(8, 10):
            for y in range(8, 10):
                px.add((x, y))
    elif name == "menu":
        for i in range(4):
            for x in range(5 + i, 13 - i):
                px.add((x, 6 + i))
    return px


def button(mode, name, state):
    a = ACCENT[mode]
    inactive = state == "inactive"
    face = {"active": "#3a3a3e", "inactive": "#1a1a1d", "prelight": a["hover"], "pressed": a["press"]}[state]
    light = {"active": "#6a6a70", "inactive": "#3a3a3e", "prelight": a["bright"], "pressed": "#000000"}[state]
    dark = {"active": "#000000", "inactive": "#000000", "prelight": "#000000", "pressed": a["bright"]}[state]
    ink = "#6a6a70" if inactive else "#f4f4f5"
    px = glyph(name, None)
    rows = []
    for y in range(BTN):
        row = []
        for x in range(BTN):
            if (x, y) in px:
                row.append(ink)
            elif x < 2 or y < 2:
                row.append(light)
            elif x >= BTN - 2 or y >= BTN - 2:
                row.append(dark)
            else:
                row.append(face)
        rows.append(row)
    # transparent outer pixels at the four corners keep the squares crisp on the black bar
    return rows


def themerc():
    return """active_text_color=#ffffff
inactive_text_color=#a4a4aa
active_text_shadow_color=#000000
inactive_text_shadow_color=#000000
title_shadow_active=false
title_shadow_inactive=false
button_layout=|HMC
button_offset=4
button_spacing=3
full_width_title=true
maximized_offset=0
show_app_icon=false
title_horizontal_offset=8
title_vertical_offset_active=0
title_vertical_offset_inactive=0
"""


def main():
    names = ["close", "hide", "maximize", "maximize-toggled", "shade", "shade-toggled",
             "stick", "stick-toggled", "menu"]
    for mode in ("dark", "light"):
        d = OUT / f"AIMS-{mode.capitalize()}" / "xfwm4"
        d.mkdir(parents=True, exist_ok=True)
        for p in d.glob("*"):
            p.unlink()
        n = 0
        for active, suffix in ((True, "active"), (False, "inactive")):
            for key, rows in frame_images(mode, active).items():
                (d / f"{key}-{suffix}.xpm").write_text(xpm(f"{key}_{suffix}".replace("-", "_"), rows)); n += 1
        for nm in names:
            for st in ("active", "inactive", "prelight", "pressed"):
                (d / f"{nm}-{st}.xpm").write_text(xpm(f"{nm}_{st}".replace("-", "_"), button(mode, nm, st))); n += 1
        (d / "themerc").write_text(themerc())
        print(f"{d}: {n} images")


if __name__ == "__main__":
    main()
