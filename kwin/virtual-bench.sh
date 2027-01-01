#!/bin/bash
# Optional. Run on a dedicated test system as an ordinary user.
set -euo pipefail
cd "$(dirname "$0")"
[[ $EUID -ne 0 ]] || { echo "Never run as root"; exit 1; }
if [[ ${1:-} != session ]]; then
    [[ ${1:-} == --virtual || ${1:-} == --capture ]] || { echo "Read README.md first. Pass --virtual to start the benchmark."; exit 0; }
    base=$(mktemp -d /tmp/urxr-lab.XXXXXXXX)
    mkdir -m700 "$base"/{runtime,home,config,cache,data,state}
    echo "Temporary lab at $base"
    exec env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$base/home" XDG_RUNTIME_DIR="$base/runtime" \
      XDG_CONFIG_HOME="$base/config" XDG_CACHE_HOME="$base/cache" XDG_DATA_HOME="$base/data" XDG_STATE_HOME="$base/state" \
      dbus-run-session --config-file="$PWD/isolated-bus.conf" -- bash "$PWD/virtual-bench.sh" session "$1"
fi
[[ "$XDG_RUNTIME_DIR" = /tmp/urxr-lab.*/runtime && "$XDG_CONFIG_HOME" = /tmp/urxr-lab.*/config ]]
[[ -f build/plugins/kwin/effects/plugins/urxrtext.so && -r /sys/class/drm/card1/device/gpu_busy_percent ]]
[[ $(busctl --user call org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus ListActivatableNames) = 'as 1 "org.freedesktop.DBus"' ]]
export QT_QPA_PLATFORM=offscreen QT_PLUGIN_PATH="$PWD/build/plugins" URXR_ISOLATED_TEST=1
export XDG_MENU_PREFIX=plasma- XDG_CURRENT_DESKTOP=KDE
if [[ ${2:-} == --capture ]]; then kbuildsycoca6 --noincremental; fi
kwin_wayland --virtual --width 2560 --height 1080 --no-kactivities --no-global-shortcuts --socket urxr-test >"$XDG_RUNTIME_DIR/virtual.log" 2>&1 &
pid=$!
panel=
finish(){
    if [[ -n "$panel" ]]; then kill -TERM "$panel" 2>/dev/null || true; wait "$panel" || true; fi
    kill -TERM "$pid" 2>/dev/null || true
    wait "$pid" || true
}
trap finish EXIT
for i in {1..50}; do
    if busctl --user --auto-start=no get-property org.kde.KWin /Effects org.kde.kwin.Effects loadedEffects >/dev/null 2>&1; then break; fi
    sleep .1
done
busctl --user get-property org.kde.KWin /Effects org.kde.kwin.Effects listOfEffects |grep -q urxrtext
export WAYLAND_DISPLAY=urxr-test
/usr/bin/python3 -I -B benchmark.py panel &
panel=$!
sleep 1
kill -0 "$panel"
if [[ ${2:-} == --capture ]]; then
    /usr/bin/python3 -I -B capture-check.py
else
    /usr/bin/python3 -I -B benchmark.py "$pid"
fi
kill -0 "$panel"
