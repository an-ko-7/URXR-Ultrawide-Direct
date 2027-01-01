# Install UUD on KDE Plasma

This is a source release for experienced Linux users. **Start with the flat toggle.** The curve is optional and runs inside the desktop compositor.

The launcher keeps the command name `urxr-wide` so existing shortcuts and settings continue to work.

## Before you begin

- Match the [reference hardware and software](../logs/hardware.txt) as closely as possible. The display helper checks for one directly attached URXR One with a specific list of modes and the AMD display driver. It refuses incompatible profiles.
- Have a working laptop panel and another way to recover locally. Save your work. Disconnect other external monitors and start in normal 2560 × 1440 at 90 Hz. An extended layout will need to become a mirror. Restoring normal mode keeps laptop-first mirroring.
- Work from the repository root in your logged-in KDE session as a normal user. Review the [helper](../tools/temporary_edid.py), [launcher](../launcher/urxr-wide) and [recovery steps](#recovery). The helper requires administrator approval. Never run the whole desktop utility as root.
- You need Python 3, KScreen's `kscreen-doctor`, `kdialog`, `notify-send`, `pkexec`, `desktop-file-validate`, `kbuildsycoca6`, a working systemd user session with `busctl` and the standard KDE apps menu. Before updating, back up any existing user files listed below. The user install commands replace them.

Run the checks without changing the display.

```sh
python3 -IB -m unittest discover -s tests
python3 -ISB tools/temporary_edid.py --check
```

The second command expects an active factory profile. An already prepared connection can report “Already patched”. Stop if the model, port count or timings do not match. Do not select a similar refresh rate by hand.

## Install the components

```sh
python3 -ISB tools/install_helper.py
install -Dm700 launcher/urxr-wide "$HOME/.local/bin/urxr-wide"
install -Dm600 tools/timing.py "$HOME/.local/lib/urxr-wide/timing.py"
install -Dm644 launcher/urxr-wide.svg "$HOME/.local/share/icons/urxr-wide.svg"
mkdir -p "$HOME/.local/share/applications"
python3 -IB launcher/launcher.py > "$HOME/.local/share/applications/urxr-wide.desktop"
desktop-file-validate "$HOME/.local/share/applications/urxr-wide.desktop"
kbuildsycoca6
```

Find **URXR Ultrawide Direct (UUD)** in the KDE application menu, pin it to the taskbar and open **Check URXR connection** from its context menu. Click the icon to switch. When prompted, reconnect only the same glasses within 90 seconds to the same port. Wait for setup cleanup before using that port for any other monitor. Choose **Keep wide** within 15 seconds if the picture looks right.

## Optional layout watcher

This user service refreshes the curve preference after display changes. With only the glasses active, it can also repair the old 112.5% scaling on a factory 1440p90 reconnect. It never requests a reconnect.

```sh
mkdir -p "$HOME/.config/systemd/user"
install -m644 launcher/urxr-wide-sync.* "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user enable --now urxr-wide-sync.path
```

## Optional 1500R effect

For the supplied build script use **KWin 6.6.7 on Ubuntu amd64** with a C++23 compiler, matching KWin private headers, Qt 6 development tools including moc, KF6, epoxy, Wayland and DRM development headers. If you have extracted matching headers separately, set `INCLUDE_ROOT` to that include directory. See [the build notes](ENGINEERING.md#build-and-test).

```sh
bash kwin/build.sh
```

Review the code and build output, then run the following in Bash. Paste just the reviewed 64-character SHA-256 printed by the build. The installer refuses an existing plugin. Do not overwrite a loaded plugin.

```bash
read -r -p "Reviewed SHA-256: " REVIEWED_SHA256
python3 -ISB tools/install_effect.py "$REVIEWED_SHA256"
```

While already in wide mode, right-click **Enable 1500R curve**. The preference persists. After a KWin upgrade, leave the effect off until it is rebuilt and checked against the new version. The supplied version check deliberately refuses other builds.

## Recovery

Run `~/.local/bin/urxr-wide restore` for the tested normal layout or
`~/.local/bin/urxr-wide curve-off` for a flat desktop. If necessary use
Display Configuration to select the preferred 1440p90 display. Disable the
watcher with `systemctl --user disable --now urxr-wide-sync.path`.
The effect is disabled by default in KWin. Its installed filename is
`urxrtext.so` in the KWin effects plugin directory. Unload before
moving that file aside. Remove only files installed by this project.

The system helper at `/usr/local/libexec/urxr-wide-adaptive` requires normal
administrator approval. It refuses to overwrite a competing assignment.
An independent system timer at 110 seconds cleans up the matching temporary
DisplayPort parameter and uniquely named firmware file if interrupted. Wait for
cleanup before connecting any other monitor. Check
`/sys/module/drm/parameters/edid_firmware` if interrupted. Never clear
somebody else's assignment. A reconnect after cleanup restores the factory
mode list. Keep raw EDIDs, desktop configuration, screenshots and logs
private when reporting an issue.
