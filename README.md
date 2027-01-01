# URXR Ultrawide Direct (UUD)

**One click to switch between a normal and an ultrawide Linux desktop in your glasses.** Runs in Direct mode on KDE Plasma. No SDK, URXR Connect app or external ultrawide monitor required.

[![Unseen Reality illustration of a person wearing URXR One glasses at a laptop, with email, a video call and a chat window in view](docs/assets/urxr-one.webp)](https://www.youtube.com/watch?v=026BI2QdKoo)

*[Product illustration by Unseen Reality](https://www.unseen-reality.com/images/laptop%20new.png)* · [**▶ Watch Introducing URXR One on YouTube**](https://www.youtube.com/watch?v=026BI2QdKoo)

**[Public beta · v0.9.0-beta.1](https://github.com/an-ko-7/URXR-Ultrawide-Direct/releases/tag/v0.9.0-beta.1)** · [Download source ZIP](https://github.com/an-ko-7/URXR-Ultrawide-Direct/archive/refs/tags/v0.9.0-beta.1.zip)

**Daily-driver tested on a single hardware configuration.** Live mode switching and the optional desktop curve are in regular use. We’re still evaluating installation reliability and compatibility with other setups.

## What UUD adds

[URXR One](https://www.unseen-reality.com/faq) glasses plug into a computer over USB-C. In Direct mode, you see one large virtual screen. The illustration above shows the manufacturer’s multi-window experience.

UUD lets you change the shape of **one KDE desktop** from the taskbar. Spread your editor, browser and notes across an ultrawide workspace, then switch back for larger text or smoother video.

![A curved KDE desktop with a system monitor on the left and a video editor on the right](docs/assets/desktop.webp)

*Reconstructed preview. We applied the actual 1500R effect to a sanitized desktop screenshot. The image shows the software curve, without the lenses or camera passthrough.*

[**Install on KDE**](docs/INSTALL.md) · [**Restore normal mode**](docs/INSTALL.md#recovery) · [**GNOME, macOS and Windows estimates**](docs/PORTING.md)

## Two layouts, one button

![Illustration comparing the 2560 × 1440 90 Hz normal desktop and the 2560 × 1080 60 Hz ultrawide desktop](docs/assets/modes.svg)

Ultrawide fits about **one third more workspace across** at the supplied settings. Choose normal mode when you want the sharpest small text.

1. **Plug in the glasses** directly and pin **UUD** to your taskbar. Right-click → **Check URXR connection** to see whether both modes are ready.
2. **Click to switch.** On a prepared connection the desktop switches immediately, without launching a companion app. The picture may blink briefly.
3. **Choose Keep wide within 15 seconds.** Otherwise the utility requests normal mode again. Click the button once more to return to normal whenever you like.

> **First connection or after a reboot?** If the extra mode is missing, choose **Start setup**, approve the administrator prompt and wait for the message before reconnecting the glasses once to the same port. To skip setup entirely, right-click → **Switch to ultrawide without reconnecting**. If the connection is unprepared, that action leaves it alone.

## Prefer a curve?

![Illustration of the same workspace and pointer on a flat desktop and with the 1500R curve](docs/assets/curve.svg)

Right-click → **Enable 1500R curve**. The optional effect bends the desktop and pointer together. Turn it off to keep the same wide workspace flat. This is one continuous desktop. The glasses handle tracking themselves.

## How sharp is small text?

Both modes send 2,560 pixels across. Ultrawide drops from 1,440 to 1,080 rows and scales the interface down to fit more on screen. That leaves fewer pixels to draw each letter, so fine text can look a little softer, especially near the center of the curve.

The curve includes a lightweight sharpening filter. We left **2× supersampling** out because it made text only slightly easier to read through the glasses. During motion, the test app and KWin together used almost three times as much CPU, and the curve needed four times as much buffer memory. [See the clarity and performance measurements](logs/INDEX.md#text-and-rendering).

## Will it work on my setup?

**Tested setup.** One pair of URXR One glasses and a Lenovo Yoga with Radeon 780M graphics. The owner confirmed the latest firmware as of January 2027, but the exact build was not recorded. The only verified setup runs Kubuntu 26.04.1, Linux 7.0.0-56 and a customized KDE Plasma 6.6.7 Wayland desktop. The curve requires a matching KWin build. [Full configuration](logs/hardware.txt)

Use a computer you can recover locally. Setup temporarily changes the display modes Linux offers for one port. It leaves the glasses’ firmware alone. An open laptop can mirror the glasses. With the lid closed the picture disappears during a reconnect. A timer cannot restore a frozen graphics driver.

[How it works](docs/ENGINEERING.md) · [Field notes and measurements](logs/INDEX.md) · [Report a problem](docs/REPORTING.md)

## License

All UUD source code, including the optional [KWin plugin](kwin/curve.cpp), is available under the [MIT License](LICENSE). Keep the copyright and license notices with copies or substantial portions. See [third-party credits](NOTICES.md) for KDE dependencies and artwork.

*Co-developed with Codex GPT-6.3 Astra.*
