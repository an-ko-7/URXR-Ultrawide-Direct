# What would it take to port URXR Wide?

The quickest useful port is a flat toggle. First prove that the operating system can send **2560 × 1080 at exactly 60 Hz with the working timing** and restore the old desktop. Adding curvature is a separate project. The current effect runs inside KDE's window manager, where it can draw the desktop and pointer together.

## Planning estimates

These are rough engineering estimates for one experienced developer with the hardware in hand and one target OS build. They assume the exact display mode can be made available safely. A prototype switches between two known modes, verifies the result and has timed recovery. A beta adds a user interface, setup, reconnect handling, the optional curve, pointer alignment, capture checks and packaging. Beta times include the prototype. No ports have been validated.

| Target | Flat prototype | Beta with curve | Main uncertainty |
| --- | ---: | ---: | --- |
| Another KDE distribution, same KWin version and AMD driver | 1–3 days | 1–3 weeks | Package paths, matching private headers and permissions |
| GNOME on Linux, Wayland | 3–7 days | 4–10 weeks | Applying the layout through Mutter and integrating the effect safely |
| Windows 11 | 3–7 days | 6–12+ weeks | Whether the GPU exposes the exact mode, pointer handling and driver distribution |
| macOS on Apple silicon | 4–10 days | 8–16+ weeks | Whether the mode can be exposed at all and whether capture latency is acceptable |

A different GPU, a required signed driver, a compositor fork, multiple OS releases or an unavailable vendor interface could push these estimates much higher. If an OS cannot expose the exact timing, the native direct-display approach may be blocked. A virtual canvas inside a normal signal would be a different result.

## Linux

**KDE.** Reuse the Python launcher and timing validator. Replace Ubuntu-specific package checks, plugin directories and library names. Rebuild the effect against the exact KWin API. Start with the same AMD GPU family. Treat support for another graphics driver as its own hardware qualification.

**GNOME.** Replace KScreen and KDE dialogs with a GNOME front end. Read available modes, allowed scales and configuration serials from [Mutter DisplayConfig](https://github.com/GNOME/mutter/blob/main/data/dbus-interfaces/org.gnome.Mutter.DisplayConfig.xml). Try verification first, then a temporary layout with rollback. Check that the selected scale is actually supported. A shell extension could provide the menu. A full desktop warp may need Mutter changes, especially for the cursor, fullscreen bypass and screen sharing. Keep the system helper independent of the shell. [Linux EDID documentation](https://docs.kernel.org/admin-guide/edid.html)

## Windows

Enumerate the current display paths with [QueryDisplayConfig](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-querydisplayconfig) and validate a candidate with [SetDisplayConfig](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setdisplayconfig). Preserve the previous topology. A [monitor INF override](https://learn.microsoft.com/en-us/windows-hardware/drivers/display/overriding-monitor-edids) introduces driver installation and removal work. A separate [indirect display driver](https://learn.microsoft.com/en-us/windows-hardware/drivers/display/indirect-display-driver-model-overview) and Direct3D presenter might implement a curved workspace. Validate latency, the hardware pointer, secure desktop transitions and protected content before treating that as equivalent to the KDE effect.

## macOS

Start with the modes Core Graphics reports and [CGDisplaySetDisplayMode](https://developer.apple.com/documentation/coregraphics/cgdisplaysetdisplaymode%28_%3A_%3A_%3A%29). Selecting a listed mode does not guarantee a way to add a missing one. For a curve, explore a separate workspace presented with Metal and [ScreenCaptureKit](https://developer.apple.com/documentation/screencapturekit). Account for screen recording permissions, input mapping, recursion, protected surfaces and Spaces. Check timing availability on the exact Mac and adapter before investing in rendering.

## Acceptance criteria

Verify all four corners, text proportions and pointer hit targets through the glasses. Repeat with the lid open, closed and after a reconnect. Confirm the original display returns when the user does nothing. Check warm and cold starts separately. Stop on a link failure. The [timing notes](../logs/timing.txt) explain why a matching resolution label alone is insufficient.
