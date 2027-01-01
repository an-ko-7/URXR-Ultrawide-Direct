# Measurements and field notes

All hardware observations come from [one configuration](hardware.txt). These are selected, sanitized measurements, with summaries where raw output contained private information. The files omit account details, hostnames, raw device identifiers, desktop contents and full system journals. The desktop preview is a separate, authorized illustration.

| Question | Data |
| --- | --- |
| Which signal worked? | [Exact timings and descriptor change](timing.txt) |
| What did the wearer see? | [Early observations](observations.txt) and [additional display and recovery notes](connection.txt) |
| What did the original curve cost? | [Flat and curved samples](benchmarks.csv), including virtual and live measurements |
| What was verified for the source release? | [Offline suite](offline-checks.txt) and [build notes](../docs/ENGINEERING.md) |

## Text and rendering

### Pixels per letter

At the [tested KDE settings](hardware.txt), the same logical text height uses 112.5% / 150% = 75% as many vertical pixels in flat ultrawide as in normal mode. The [1500R projection](sampling-first.txt) compresses the center vertically by a further factor of 0.87056. A letter 24 pixels tall in normal mode therefore spans about 18 pixels in flat ultrawide and 16 at the center of the curve. These are geometric estimates before font rounding and the glasses’ optics.

### Included sharpening filter

The 1.5 shader was compared with the earlier cubic filter using synthetic Noto Sans text in seven regions. Median RMS error against a high-resolution reference fell by 12.65% for 12–24 px light text on dark and 4.96% for 10–16 px dark text on light. The center changed by 3.65% and 1.24% respectively. Median draw time rose from 1.06 to 1.38 ms. These are isolated projection costs. They do not measure perceived sharpness.

### Separate supersampling experiment

These additional logs document an experiment excluded from the shipping effect. The physical output stayed at 2560 × 1080. The virtual session used a full-screen Wayland client with animated text and a moving rectangle. In the matched runs the buffer format was RGBA16F at every density, with 5 s motion and 2.3 s idle windows after settling.

| Internal scale | Motion samples | Frames/s | CPU cores, client + KWin | Curve buffer | Whole GPU busy | APU power |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Standard | 4 | 60.0 | 0.38 | 21.1 MiB | 24.9% | 12.8 W |
| 1.5× | 2 | 60.1 | 0.67 | 47.5 MiB | 26.5% | 18.2 W |
| 2× | 4 | 59.1 | 1.10 | 84.4 MiB | 32.5% | 21.7 W |

The [wearer comparison](observations.txt) showed only a slight benefit at 2×. Across the four motion samples per setting, average CPU use rose from 0.3785 to 1.1045 cores (2.92×). The curve buffer alone grew from 21.1 to 84.4 MiB (4×). The offline draw timer below excludes the extra work of redrawing the app and compositing its larger frames.

Short intervals can count slightly above 60 frames/s. No idle projection frames were counted. Device-wide busy and power readings include background work. They cannot establish battery cost. Enlarging an existing low-resolution buffer made the synthetic result worse.

- [Offline pixel comparison](sampling-first.txt). First block light on dark, second block dark on light. Positive percentages indicate lower RMS error. Filters 0, 1 and 2 are the production cubic shader, a four-tap experimental resolve and bilinear sampling.
- Matched motion runs [two densities](sampling-fair.txt) and [three densities](sampling-three.txt). The latter reverses the order on its second pass.
- Exploratory runs [initial](sampling-initial-virtual.txt), [virtual](sampling-virtual.txt) and [scaled](sampling-scaled.txt) are retained for transparency and excluded from the table. They include different scale or texture settings and a failed virtual output name lookup.

See [how to report a reproduction](../docs/REPORTING.md).
