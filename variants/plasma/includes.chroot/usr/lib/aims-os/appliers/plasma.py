"""Plasma applier: Global Theme (colours, panel style, layout), wallpaper, login screen.

build time (ctx["reload"] False): write the skeleton config so the first login already looks right.
live (ctx["reload"] True): apply the Global Theme to the running session with lookandfeeltool.
"""
import re, subprocess
from pathlib import Path


def run(*cmd, timeout=20):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout
    except Exception:
        return ""


def ini(path, sections):
    """Write a simple INI file: sections = {name: {key: value}} (replaces the file)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    out = []
    for sec, kv in sections.items():
        out.append(f"[{sec}]")
        out += [f"{k}={v}" for k, v in kv.items()]
        out.append("")
    path.write_text("\n".join(out))


def apply(ctx):
    t, mode, light = ctx["target"], ctx["mode"], ctx["light"]
    cap = mode.capitalize()
    lnf = f"org.aims.{mode}"

    # Skeleton / next-login defaults. Plasma applies the Global Theme's panel layout on first run.
    ini(t / ".config/kdeglobals", {
        "General": {"ColorScheme": f"AIMS{cap}", "BrowserApplication": "chromium.desktop"},
        "Icons": {"Theme": "breeze" if light else "breeze-dark"},
        "KDE": {"LookAndFeelPackage": lnf, "widgetStyle": "Breeze"},
    })
    ini(t / ".config/plasmarc", {"Theme": {"name": f"aims-{mode}"}})
    ini(t / ".config/kwinrc", {"org.kde.kdecoration2": {"library": "org.kde.breeze", "theme": "Breeze"}})

    # Login screen background follows the appearance.
    conf = Path("/usr/share/sddm/themes/breeze/theme.conf.user")
    if conf.exists():
        ctx["sudo_write"](conf, f"[General]\nbackground={ctx['ring']}\ntype=image\n")

    if not ctx["reload"]:
        return

    marker = t / ".config/aims-os/plasma-theme-applied"
    if ctx["session"] and marker.exists() and not ctx["reset_wall"]:
        return            # a normal login: leave the user's own tweaks alone
    run("lookandfeeltool", "-a", lnf)
    if ctx["reset_wall"] or not marker.exists():
        run("plasma-apply-wallpaperimage", ctx["wall"])
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(mode + "\n")
