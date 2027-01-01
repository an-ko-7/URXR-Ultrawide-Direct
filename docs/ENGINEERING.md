# How URXR Wide works

The launcher chooses the exact display timing and scaling. The optional KWin effect reshapes the final desktop and moves the pointer through the same map. It uses a 1 m reference distance, a 70° span and a 1.5 m radius. These are software parameters. No calibration of the lenses is implied.

KWin offscreen views bypass the effect so Spectacle region selection and saved images stay flat. The [README preview](assets/desktop.webp) was reconstructed offline by passing a single sanitized flat screenshot through the same 512-segment mesh and [production shader](../kwin/reconstruction.h) with a 16-bit floating-point target, then encoding to WebP. Actual color management and the view through the glasses can differ.

See [setup](INSTALL.md) and [the measurement index](../logs/INDEX.md).

## Reference configuration and risk

Tested on Kubuntu amd64, Plasma Wayland, KWin 6.6.7 and AMD graphics,
with a single directly connected URXR ONE and an optional eDP-1 panel.
The active DP connector is discovered from the connected display and
validated against its EDID. DP-1 and DP-2 have been observed on this host.
Disconnect other external monitors before preparing a timing.
This is experimental software. Start with a working laptop panel and a
separate recovery path. A mirror can go black on both outputs. A timer
cannot recover a hung GPU, kernel or compositor. Do not try this procedure
on a machine you cannot recover locally.

The [profile validator](../tools/timing.py) accepts a specific EDID 1.4
base block and three detailed timings. It replaces the secondary 1080p90
descriptor with CTA VIC 90 at 198 MHz, totals 3000×1100 and positive syncs.
The preferred 1440p90 mode stays available. A KScreen-generated 59.978 Hz
mode and a 90 Hz custom mode both produced black screens on this hardware.
Do not substitute them. The firmware file is a temporary host-side copy.
No firmware is flashed to the glasses.

## Build and test

The launcher uses Python 3, kscreen-doctor, kdialog, notify-send, busctl,
systemd-run and systemctl. The optional administrator helper uses pkexec.
Review all code before installation. Run these checks from the project root.

```sh
python3 -IB -m unittest discover tests
python3 -IB tools/timing.py
python3 -ISB tools/build_helper.py
bash kwin/build.sh
```

The native plugin uses private KWin APIs. Rebuild and retest after upgrades.
The reference build needs matching KWin, Qt 6, KF6, epoxy, Wayland and DRM
development headers. Set INCLUDE_ROOT if using an extracted include tree.
The build script checks the exact KWin version and prints a SHA256 digest.
On a dedicated test machine use `bash kwin/virtual-bench.sh --capture` for
a synthetic Spectacle comparison with PyQt6 and Pillow, or `--virtual` for
a flat, curved and flat benchmark. The tests use a private runtime, a bus
without service activation and the KWin virtual backend.

## Curve clarity

The 1.5 effect uses bounded Catmull–Rom interpolation on desktop OpenGL
3.1 or later. A directional detail adjustment reuses the same texture samples.
It fades at pixel centers and increases toward the stretched sides.
Clamping to the four central samples limits halos on text. The 1500R mesh,
cursor transform and render target dimensions stay unchanged. Unsupported
shader contexts fall back to linear sampling. Check for `filter=cubic detail=1`
in `urxr-wide curve-status` while curved. Do not mix projection plugins.

Run `python3 -IB tools/clarity.py` with NumPy, Pillow and Noto Sans for
a baseline comparison of linear and cubic interpolation without the new
detail adjustment. Use the GPU check below to test the installed algorithm. This measures interpolation error only. Real optics, application
font rendering and the final headset reprojection will affect readability.

For an optional offscreen GPU check, use a Mesa surfaceless EGL 1.5
desktop OpenGL context with GL timer queries and the same Python packages.
From the project directory with development headers installed, run

```sh
mkdir -p kwin/build
g++ -std=c++20 -Wall -O2 kwin/filter-check.cpp -lEGL -lOpenGL -o kwin/build/filter-check-gl
env -u DISPLAY -u WAYLAND_DISPLAY EGL_PLATFORM=surfaceless python3 -IB tools/gpu_check.py
```

The test feeds synthetic glyphs and sinusoidal patterns to a standalone
copy of the 512-segment mesh with the actual fragment shader in a 16-bit
float framebuffer. It compares linear and cubic output against 8×8
subpixel coverage at seven positions. The draw timer excludes application
rendering, composition, scanout and the headset. On a Radeon 780M, the
median reduction in text RMS error against linear was 34.65% across seven
regions. Against 1.4, RMS error fell 3.65% in the center and 12.5–14.1%
in the other six regions. Three-pixel line contrast rose from 0.7901
to 0.8252. No sampled pixel exceeded its local bounds by 1/255.
The median draw took 1.38 ms versus 1.06 ms for 1.4 and 0.29 ms for linear. These results
apply to one system. The test cannot measure perceived optical clarity.

Avoid experimental 3440×1440 signals. One reduced-blanking trial at
59.973 Hz lost the DisplayPort link during rollback. The original factory
modes returned. The user also observed unstable tracking and a blue camera
view until a physical reconnect. Keep the laptop display available for
recovery. A software timer cannot recover a failed link or a frozen GPU.
