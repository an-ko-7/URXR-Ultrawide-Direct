#!/usr/bin/env python3
"""Emit a menu entry on stdout for a reviewed copy at ~/.local/bin/urxr-wide."""
from pathlib import Path
import re,sys
home=str(Path.home())
if not re.fullmatch(r"/[A-Za-z0-9_./-]+",home):sys.exit("Please write and quote your paths manually.")
cmd=home+"/.local/bin/urxr-wide"
print(f"""[Desktop Entry]
Type=Application
Name=URXR Ultrawide Direct (UUD)
Keywords=UUD;URXR;Ultrawide;Direct;
Comment=Toggle 1440p and ultrawide. Right-click to check the connection.
Icon={home}/.local/share/icons/urxr-wide.svg
Exec={cmd} toggle
Terminal=false
StartupNotify=false
Categories=Utility;
Actions=WideOnly;Restore;Connection;CurveOn;CurveOff;

[Desktop Action WideOnly]
Name=Switch to ultrawide without reconnecting
Exec={cmd} wide-only

[Desktop Action Restore]
Name=Restore normal display (1440p, 90 Hz)
Exec={cmd} restore

[Desktop Action Connection]
Name=Check URXR connection
Exec={cmd} connection

[Desktop Action CurveOn]
Name=Enable 1500R curve
Exec={cmd} curve-on

[Desktop Action CurveOff]
Name=Disable curve (keep ultrawide)
Exec={cmd} curve-off""")
