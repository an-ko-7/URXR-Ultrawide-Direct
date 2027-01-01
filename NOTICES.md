# URXR Ultrawide Direct (UUD)

## Licensing

- The [MIT License](LICENSE) covers the original standalone launcher, setup tools, scripts, checks, documentation and diagrams. This includes the independent [reconstruction shader](kwin/reconstruction.h) and [offscreen renderer](kwin/filter-check.cpp). Keep the required notices when reusing the MIT material.
- The optional KWin integration ([effect](kwin/curve.cpp) and [plugin metadata](kwin/curve.json)) remains under [GPL-2.0-or-later](kwin/COPYING). Distribute the combined plugin under those terms and retain the MIT notice for the included shader. The flat toggle works independently of the plugin.
- The [product illustration](docs/assets/urxr-one.webp) and [desktop preview](docs/assets/desktop.webp) are excluded from the software license. Third-party material retains its existing rights. License texts retain their own terms.

## Sources and further reading

- [URXR ONE FAQ](https://www.unseen-reality.com/faq) describes Direct mode and the companion experience. The 70° span and 1 m distance are modeling choices. Screen presets have no measured calibration here.
- [Linux kernel EDID documentation](https://docs.kernel.org/admin-guide/edid.html) describes EDID substitution. The specific port, firmware filename, timing and cleanup behavior here come from the host test.
- [KWin 6.6.7 Zoom source](https://github.com/KDE/kwin/blob/v6.6.7/src/plugins/zoom/zoom.cpp) informed the offscreen rendering and software cursor implementation. The curved projection and matching pointer use the same normalized map. Zoom is GPL-2.0-or-later, with copyright notices for Lubos Lunak (2006), Sebastian Sauer (2010) and Vlad Zahorodnii (2025) in the linked source. See also [KWin workspace rendering](https://github.com/KDE/kwin/blob/v6.6.7/src/scene/workspacescene.cpp) and [the effect loader](https://github.com/KDE/kwin/blob/v6.6.7/src/effect/effectloader.cpp).
- [Samsung curvature guide](https://www.samsung.com/us/monitors/monitor-buying-guide/curved-vs-flat/) explains radius notation. A 1500R reference corresponds to 1500 mm.
- Timing reference from the local edid-decode --vic 90 output and a decoded working descriptor. This project does not include any manufacturer's EDID file or firmware.

The scripts describe an independent experiment. Hardware names and trademarks belong to their respective owners. No vendor software or SDK is included.

## Artwork

[Unseen Reality’s URXR One illustration](https://www.unseen-reality.com/images/laptop%20new.png) appears at the top of the README, converted to WebP at its original dimensions. It links to the manufacturer’s [Introducing URXR One](https://www.youtube.com/watch?v=026BI2QdKoo) video. UUD is an independent community project.

The desktop preview is a reconstructed capture supplied by the tester. It contains third-party application interfaces, icons, content and wallpaper. It illustrates the display effect. The code license does not grant rights to the third-party artwork. The two layout diagrams are original illustrations.
