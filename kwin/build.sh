#!/bin/bash
# Ubuntu amd64, KWin 6.6.7. No installation.
set -euo pipefail
cd "$(dirname "$0")"
base=$PWD/build
mkdir -p "$base/plugins/kwin/effects/plugins"
i=$(realpath "${INCLUDE_ROOT:-/usr/include}")
qt=$i/x86_64-linux-gnu/qt6
grep -Fqx '#define KWIN_PLUGIN_VERSION_STRING "6.6.7"' "$i/kwin/config-kwin.h" || { echo "Need KWin 6.6.7 headers"; exit 1; }
[[ $(dpkg-query -W -f='${Version}' libkwin6) == *:6.6.7-* ]] || { echo "Need KWin 6.6.7 runtime"; exit 1; }
inc=(-I"$i" -I"$i/kwin" -I"$base" -I"$qt")
for path in "$qt"/Qt{Core,Gui,DBus,Quick,Network,Qml,Widgets,OpenGL} "$i"/KF6/*; do inc+=("-I$path"); done
/usr/lib/qt6/libexec/moc "${inc[@]}" curve.cpp -o "$base/curve.moc"
g++ -std=c++23 -shared -fPIC -O2 -Wall -fvisibility=hidden -Wl,-z,defs,-z,relro,-z,now "${inc[@]}" curve.cpp -o "$base/plugins/kwin/effects/plugins/urxrtext.so" -l:libkwin.so.6 -l:libQt6Gui.so.6 -l:libQt6Core.so.6 -l:libKF6CoreAddons.so.6 -l:libepoxy.so.0
sha256sum "$base/plugins/kwin/effects/plugins/urxrtext.so"
