#!/usr/bin/env python3
from pathlib import Path
import json,os,re,subprocess
from crimson_theme import apply_if_enabled
from paths import ROOT as root
try:
    c=apply_if_enabled(json.loads(os.environ["SCHEME_COLOURS"]))
    vals={k:c[k] for k in ["surface","onSurface","primary","surfaceContainerHigh"]}
    if not all(re.fullmatch(r"[a-fA-F0-9]{6}",v) for v in vals.values()): raise ValueError("Invalid colors")
    css=("window { background-color: #%(surface)s; border: 1px solid #%(primary)s; border-radius: 12px; color: #%(onSurface)s; font-family: 'Noto Sans'; font-size: 14px; }\n"
         "#outer-box { padding: 12px; }\n#input { background-color: #%(surfaceContainerHigh)s; color: #%(onSurface)s; border: none; border-radius: 8px; margin-bottom: 8px; padding: 10px; }\n"
         "#entry { padding: 9px; border-radius: 8px; }\n#entry:selected { background-color: #%(surfaceContainerHigh)s; }\n#text:selected { color: #%(primary)s; }\n") % vals
    if c.get("primary") == "ff5c5c":
        css = css.replace("window {", "window { background-image: linear-gradient(145deg, #0c0909, #481010);")
    (root/"menu.css").write_text(css)
    if os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        subprocess.run(["hyprctl","reload"],capture_output=True,timeout=10)
except (KeyError,ValueError,OSError,subprocess.SubprocessError):
    pass
