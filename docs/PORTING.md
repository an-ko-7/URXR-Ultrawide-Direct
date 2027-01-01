# Porting URXR Ultrawide Direct

**If your computer already offers the exact ultrawide signal, a first working toggle could take hours.** Start by checking the modes your glasses actually receive. That check will tell you more about the size of the job than writing a menu or translating a shader.

## What we built in half an hour

On 30 December 2026, we went from the first recorded failed display trial to a working curved desktop in **29 minutes** on [one Kubuntu laptop](../logs/hardware.txt).

| Minutes elapsed | Milestone |
| ---: | --- |
| 0 | A black screen, even though KDE accepted the mode. The timer restored the desktop. |
| 11 | All four corner markers and the test circle at exactly 60 Hz. |
| 14 | A working ultrawide toggle pinned to the taskbar. |
| 29 | A live 1500R curve with the pointer aligned in the initial check. |

That was our first usable prototype. The clock starts at the first logged trial and excludes earlier preparation. Later sessions fixed a second pointer when mirroring, kept screenshots flat and improved reconnect handling. See the [trial sequence](../logs/observations.txt) and [follow-up checks](../logs/connection.txt).

## How long might a port take?

For comparable speed, plan on **a frontier coding model such as Astra 6.3 or Fable 5.2**, with access to the source, compiler and diagnostic output, plus a developer wearing the glasses and checking each result. A model can adapt the launcher, write tests and work through build errors while the developer checks what actually appears.

On a closely matched KDE system, we would now budget about an hour for the flat toggle where our [earlier estimate](https://github.com/an-ko-7/URXR-Ultrawide-Direct/blob/5585a0083bd1c83ab92c335446c1030e391ebb8c/docs/PORTING.md) allowed one to three days. That order-of-magnitude revision reflects both model assistance and the working code you can reuse. We did not benchmark models or time an unassisted build.

These are estimates of **hands-on time for one developer on one machine**, starting from this repository. Only the original KDE setup has been tested. Each column includes the work to its left.

| Target | Flat toggle with timed recovery | First live curve with pointer | Packaged beta on that setup |
| --- | ---: | ---: | ---: |
| Another KDE distribution, matching KWin and AMD stack | 30–90 min | 1–3 hours | 1–2 days |
| GNOME on Wayland | 2–6 hours | 1–3 days | 3–7 days |
| Windows 11 | 2–8 hours | 2–5 days | 1–3 weeks |
| macOS on Apple silicon | 3–8 hours | 2–5 days | 1–3 weeks |

The estimates assume a working build environment, an available display mode and a way to draw the desktop and pointer together. A missing mode can block even the flat toggle. Budget separately for a new driver, a custom compositor build or signing and distribution beyond the test machine. If the curve is blocked, the flat toggle is still useful.

## The first check on any platform

Compare the available signal with the [working timing](../logs/timing.txt). Look for **2560 × 1080 at 60.000 Hz**, a 198 MHz pixel clock, totals of 3000 × 1100 and positive syncs. A mode labeled “60 Hz” that actually ran at 59.978 Hz left the glasses black. If you cannot verify the timing, stop before switching.

Save the original layout and arm an independent 15-second rollback. Keep a separate recovery path available in case the graphics driver freezes. Let the first trial expire and confirm the original picture returns. Then check the corners and a circle through the glasses before keeping the mode.

## Where to start on each platform

### KDE Plasma

Reuse the [launcher](../launcher/urxr-wide) and [timing validator](../tools/timing.py). Check package names, permissions and plugin paths. Rebuild the [effect](../kwin/curve.cpp) against the exact KWin version. A different GPU driver needs its own display checks.

### GNOME

Use [Mutter DisplayConfig](https://github.com/GNOME/mutter/blob/main/data/dbus-interfaces/org.gnome.Mutter.DisplayConfig.xml) to read the current layout, supported scales and configuration serial. Verify a temporary layout before applying it. A Shell extension could host the toggle. Test whether fullscreen windows and the pointer follow the curve. If they bypass it, the port may require changes in Mutter.

### Windows 11

Save the active paths with [QueryDisplayConfig](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-querydisplayconfig) and validate the proposed layout with [SetDisplayConfig](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setdisplayconfig). If the mode is missing, assess [monitor driver overrides](https://learn.microsoft.com/en-us/windows-hardware/drivers/display/overriding-monitor-edids) separately. For the curve, one possible route is an [indirect display driver](https://learn.microsoft.com/en-us/windows-hardware/drivers/display/indirect-display-driver-model-overview) and a Direct3D presenter. Check latency, the hardware pointer and secure desktop transitions early.

### macOS

[List the modes](https://developer.apple.com/documentation/coregraphics/cgdisplaycopyalldisplaymodes%28_%3A_%3A%29) on the exact Mac and adapter before trying to [select one](https://developer.apple.com/documentation/coregraphics/cgdisplaysetdisplaymode%28_%3A_%3A_%3A%29). If the timing is missing, investigate that first. For the curve, try presenting a separate workspace through [ScreenCaptureKit](https://developer.apple.com/documentation/screencapturekit) and Metal. Check recording permissions, capture loops, protected content, pointer mapping and Spaces.

## Before sharing a beta

- Repeat the switch after a reboot and a reconnect. Test laptop mirroring and glasses-only use.
- Check for one pointer that hits small targets at every corner. Confirm screenshots and screen sharing stay flat.
- Verify setup, uninstall and recovery without changing unrelated displays. Stop on a link failure.
- [Report the setup and results](REPORTING.md), including anything you could only verify on one device.
