"""Xfce applier: GTK colours, window frame theme, wallpaper, menu icon, greeter.

Two ways to run:
  build time  (ctx["reload"] False): write files under the skeleton directory.
  live        (ctx["reload"] True):  also push settings to the running session with xfconf-query.
"""
import re, subprocess
from pathlib import Path

FONT = "IBM Plex Sans 11"
XFCONF_DIR = ".config/xfce4/xfconf/xfce-perchannel-xml"


def run(*cmd, timeout=10):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout
    except Exception:
        return ""


def palette(ctx):
    c, light = ctx["colors"], ctx["light"]
    return dict(
        win="#d8dde6" if light else "#2f2f32",       # window chrome (the grey of the design)
        base=c["panel2"] if light else c["panel"],   # content areas
        fg=c["text"], dim=c["dim"], line=c["line"],
        sel=c["winsel"], link=c["bright"], accent=c["bright"],
        btn="#c9d1de" if light else "#3a3a3e",
    )


def gtk3_css(ctx):
    p = palette(ctx)
    return f"""/* AIMS-OS appearance ({ctx['mode']}). Written by aims-theme; edits are overwritten. */
@define-color theme_bg_color {p['win']};
@define-color theme_fg_color {p['fg']};
@define-color theme_base_color {p['base']};
@define-color theme_text_color {p['fg']};
@define-color theme_selected_bg_color {p['sel']};
@define-color theme_selected_fg_color #ffffff;
@define-color theme_unfocused_bg_color {p['win']};
@define-color theme_unfocused_fg_color {p['dim']};
@define-color theme_unfocused_base_color {p['base']};
@define-color theme_unfocused_text_color {p['fg']};
@define-color theme_unfocused_selected_bg_color {p['sel']};
@define-color theme_unfocused_selected_fg_color #ffffff;
@define-color insensitive_bg_color {p['win']};
@define-color insensitive_fg_color {p['dim']};
@define-color insensitive_base_color {p['base']};
@define-color borders {p['line']};
@define-color unfocused_borders {p['line']};
@define-color link_color {p['link']};
@define-color tooltip_bg_color #000000;
@define-color tooltip_fg_color #f4f4f5;

/* Menus are dark grey in both appearances, like the NeXT menu stack. */
menu, .menu, .context-menu, menu.background {{
  background-color: #2f2f32; color: #d9d9db; border-radius: 0;
  border: 2px solid; border-color: #5a5a60 #050505 #050505 #5a5a60;
}}
menu menuitem, .menu menuitem {{ color: #d9d9db; }}
menu menuitem:hover, .menu menuitem:hover {{ background-color: {p['sel']}; color: #ffffff; }}
menu separator {{ background-color: #050505; }}

/* Top menu bar. */
.xfce4-panel button, .xfce4-panel menubar, .xfce4-panel menubar > menuitem {{
  color: #f4f4f5; background: transparent; border-radius: 0; border: none; box-shadow: none;
}}
.xfce4-panel button:hover, .xfce4-panel menubar > menuitem:hover {{ background-color: {p['sel']}; }}

/* Dock: bevelled square buttons like the design. */
#docklike-plugin button {{
  min-width: 48px; min-height: 48px; margin: 3px 0; padding: 0; border-radius: 0;
  background-image: none; background-color: #3a3a3e; color: #e8e8ea;
  border: 2px solid; border-color: #6a6a70 #000000 #000000 #6a6a70; box-shadow: none;
}}
#docklike-plugin button:hover {{ background-color: {p['sel']}; }}
#docklike-plugin button:active, #docklike-plugin button:checked {{
  border-color: #000000 #6a6a70 #6a6a70 #000000;
}}
"""


def gtk4_css(ctx):
    p = palette(ctx)
    return f"""/* AIMS-OS appearance ({ctx['mode']}). Written by aims-theme; edits are overwritten. */
@define-color accent_bg_color {p['sel']};
@define-color accent_fg_color #ffffff;
@define-color accent_color {p['accent']};
@define-color window_bg_color {p['win']};
@define-color window_fg_color {p['fg']};
@define-color view_bg_color {p['base']};
@define-color view_fg_color {p['fg']};
@define-color headerbar_bg_color #000000;
@define-color headerbar_fg_color #ffffff;
@define-color headerbar_backdrop_color #1a1a1d;
@define-color sidebar_bg_color {p['win']};
@define-color card_bg_color {p['base']};
@define-color popover_bg_color #2f2f32;
@define-color popover_fg_color #d9d9db;
"""


def settings_ini(ctx):
    light = ctx["light"]
    return f"""[Settings]
gtk-theme-name={'Adwaita' if light else 'Adwaita-dark'}
gtk-icon-theme-name=Adwaita
gtk-font-name={FONT}
gtk-cursor-theme-name=Adwaita
gtk-application-prefer-dark-theme={0 if light else 1}
"""


def xsettings_xml(ctx):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<channel name="xsettings" version="1.0">
  <property name="Net" type="empty">
    <property name="ThemeName" type="string" value="{'Adwaita' if ctx['light'] else 'Adwaita-dark'}"/>
    <property name="IconThemeName" type="string" value="Adwaita"/>
  </property>
  <property name="Gtk" type="empty">
    <property name="FontName" type="string" value="{FONT}"/>
    <property name="CursorThemeName" type="string" value="Adwaita"/>
  </property>
</channel>
"""


def xfwm4_xml(ctx):
    theme = "AIMS-Light" if ctx["light"] else "AIMS-Dark"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfwm4" version="1.0">
  <property name="general" type="empty">
    <property name="theme" type="string" value="{theme}"/>
    <property name="title_font" type="string" value="{FONT}"/>
    <property name="title_alignment" type="string" value="left"/>
    <property name="button_layout" type="string" value="|HMC"/>
    <property name="use_compositing" type="bool" value="true"/>
    <property name="show_frame_shadow" type="bool" value="true"/>
    <property name="show_popup_shadow" type="bool" value="true"/>
    <property name="show_dock_shadow" type="bool" value="false"/>
    <property name="easy_click" type="string" value="Alt"/>
  </property>
</channel>
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def outputs():
    return [l.split()[0] for l in run("xrandr", "--query").splitlines() if " connected" in l]


def wallpaper_unset():
    for o in outputs():
        v = run("xfconf-query", "-c", "xfce4-desktop", "-p", f"/backdrop/screen0/monitor{o}/workspace0/last-image").strip()
        if not v or not Path(v).exists():
            return True
    return not outputs()


def restart_xfdesktop():
    """xfdesktop reads the wallpaper only at startup (--reload does not re-read it; confirmed on the iMac).
    If it is already running, restart it. If it is not running yet, it will read our setting when it starts."""
    import time
    if subprocess.run(["pgrep", "-x", "xfdesktop"], capture_output=True).returncode != 0:
        return
    run("xfdesktop", "--quit")
    time.sleep(1)
    subprocess.Popen(["xfdesktop"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def set_wallpaper(path):
    names = outputs() or ["0"]
    for o in names + (["0"] if "0" not in names else []):
        base = f"/backdrop/screen0/monitor{o}/workspace0"
        for key, typ, val in (("last-image", "string", path), ("image-style", "int", "5"), ("color-style", "int", "0")):
            run("xfconf-query", "-c", "xfce4-desktop", "-p", f"{base}/{key}", "-n", "-t", typ, "-s", val)
        # Debian's desktop-base also seeds monitor-level last-image / last-single-image; set those too.
        for key in ("last-image", "last-single-image"):
            run("xfconf-query", "-c", "xfce4-desktop", "-p", f"/backdrop/screen0/monitor{o}/{key}", "-n", "-t", "string", "-s", path)
    run("xfconf-query", "-c", "xfce4-desktop", "-p", "/backdrop/single-workspace-mode", "-n", "-t", "bool", "-s", "true")
    restart_xfdesktop()


def apply(ctx):
    t, mode, light = ctx["target"], ctx["mode"], ctx["light"]
    mark = f"{ctx['share']}/branding/aims-mark-{mode}.svg"

    # GTK 3 / 4 colours and settings
    write(t / ".config/gtk-3.0/gtk.css", gtk3_css(ctx))
    write(t / ".config/gtk-4.0/gtk.css", gtk4_css(ctx))
    write(t / ".config/gtk-3.0/settings.ini", settings_ini(ctx))
    write(t / ".config/gtk-4.0/settings.ini", settings_ini(ctx))

    # xfconf defaults for new users / next login
    write(t / XFCONF_DIR / "xsettings.xml", xsettings_xml(ctx))
    write(t / XFCONF_DIR / "xfwm4.xml", xfwm4_xml(ctx))
    panel = t / XFCONF_DIR / "xfce4-panel.xml"
    if panel.exists():
        txt = panel.read_text()
        panel.write_text(re.sub(r'(name="button-icon" type="string" value=")[^"]*(")', rf"\g<1>{mark}\g<2>", txt))

    if not ctx["reload"]:
        return

    # live session
    theme = "Adwaita" if light else "Adwaita-dark"
    run("xfconf-query", "-c", "xsettings", "-p", "/Net/ThemeName", "-n", "-t", "string", "-s", theme)
    run("xfconf-query", "-c", "xsettings", "-p", "/Net/IconThemeName", "-n", "-t", "string", "-s", "Adwaita")
    run("xfconf-query", "-c", "xfwm4", "-p", "/general/theme", "-n", "-t", "string", "-s", "AIMS-Light" if light else "AIMS-Dark")
    run("xfconf-query", "-c", "xfce4-panel", "-p", "/plugins/plugin-1/button-icon", "-n", "-t", "string", "-s", mark)
    run("gsettings", "set", "org.gnome.desktop.interface", "color-scheme", "'prefer-light'" if light else "'prefer-dark'")
    # First login always sets the AIMS wallpaper: Xfce's own default counts as "set", so
    # wallpaper_unset() alone leaves the stock mouse wallpaper in place.
    wall_mark = Path.home() / ".config/aims-os/wallpaper-initialized"
    if ctx["reset_wall"] or not wall_mark.exists() or wallpaper_unset():
        set_wallpaper(ctx["wall"])
        wall_mark.parent.mkdir(parents=True, exist_ok=True)
        wall_mark.write_text("1\n")

    gc = Path("/etc/lightdm/lightdm-gtk-greeter.conf")
    if gc.exists():
        txt = gc.read_text()
        txt = re.sub(r"(?m)^background=.*$", f"background={ctx['ring']}", txt)
        txt = re.sub(r"(?m)^theme-name=.*$", f"theme-name={theme}", txt)
        ctx["sudo_write"](gc, txt)
