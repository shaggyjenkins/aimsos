"""Window Maker applier (legacy variant)."""
import os, re, signal, subprocess
from pathlib import Path


def apply(ctx):
    c, light, target = ctx["colors"], ctx["light"], ctx["target"]
    wm = target / "GNUstep/Defaults/WindowMaker"
    wall_line = None
    if not ctx["reset_wall"] and wm.exists():
        for line in wm.read_text().splitlines():
            if "WorkspaceBack" in line and "pixmap" in line:
                wall_line = line.strip(); break
    if wall_line is None:
        wall_line = f'WorkspaceBack = (mpixmap, "{ctx["wall"]}", "{c["bg"]}");'
    menu_back = "#d8dde6" if light else "#2f2f32"
    menu_text = "#111827" if light else c["text"]
    menu_dis = "#8a94a6" if light else "#6a6a70"
    icon_back = "#c9d1de" if light else "#3a3a3e"
    resize = "#c0c8d6" if light else "#2f2f32"
    font = "DejaVu Sans"
    defaults = f'''{{
  {wall_line}
  FTitleBack = (solid, "#000000");
  UTitleBack = (solid, "#1a1a1d");
  PTitleBack = (solid, "{c['winsel']}");
  FTitleColor = "#ffffff";
  UTitleColor = "#a4a4aa";
  PTitleColor = "#ffffff";
  MenuTitleBack = (solid, "#000000");
  MenuTitleColor = "#ffffff";
  MenuTextBack = (solid, "{menu_back}");
  MenuTextColor = "{menu_text}";
  MenuDisabledColor = "{menu_dis}";
  HighlightColor = "{c['base']}";
  HighlightTextColor = "#ffffff";
  IconBack = (solid, "{icon_back}");
  IconTitleBack = "#000000";
  IconTitleColor = "#e8e8ea";
  ClipTitleColor = "{c['bright']}";
  CClipTitleColor = "{c['hi'] if not light else '#000000'}";
  ResizebarBack = (solid, "{resize}");
  WindowTitleFont = "{font}:pixelsize=12";
  MenuTitleFont = "{font}:pixelsize=12:bold";
  MenuTextFont = "{font}:pixelsize=12";
  IconTitleFont = "{font}:pixelsize=9";
  ClipTitleFont = "{font}:pixelsize=10:bold";
  DisplayFont = "{font}:pixelsize=12";
}}
'''
    wm.parent.mkdir(parents=True, exist_ok=True)
    wm.write_text(defaults)
    if ctx["reload"]:
        gc = Path("/etc/lightdm/lightdm-gtk-greeter.conf")
        if gc.exists():
            t = gc.read_text()
            t = re.sub(r"(?m)^background=.*$", f"background={ctx['ring']}", t)
            t = re.sub(r"(?m)^theme-name=.*$", "theme-name=" + ("Adwaita" if light else "Adwaita-dark"), t)
            ctx["sudo_write"](gc, t)
        for pid in subprocess.run(["pidof", "wmaker"], capture_output=True, text=True).stdout.split():
            os.kill(int(pid), signal.SIGUSR2)
