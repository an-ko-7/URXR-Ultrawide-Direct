# Share a reproduction

Copy only the fields you are comfortable sharing. Skip raw logs, EDID blobs, identifiers, full screenshots and home paths.

- Glasses model, firmware if known, physical size preset and connection type
- Laptop model, GPU, OS, kernel, compositor and Mesa versions
- Panel on/off, mirror or extended, scaling and physical connector
- Original mode list as resolutions and refresh rates only
- Timing source, pixel clock, horizontal and vertical totals, front porch, sync width, polarities
- OS-reported mode vs actual view through the glasses
- Image stable for how long? Did four corners and a circle look correct?
- Did reconnect, suspend, lid change or mode restore alter the result?
- Curve off/on, pointer alignment, menus, screen share, text edges
- Same workload flat vs curved, sample duration and measurement method
- Failure, recovery and any isolated warning with identifiers removed

## Open questions for the vendor

1. Can firmware advertise the exact 198 MHz mode directly? Which other 2560 × 1080 timings are officially accepted?
2. Which factors determine acceptance among timing totals, blanking, link negotiation and re-enumeration?
3. Is a Linux interface planned for calibrated per-eye projection, tracking and native cylindrical layers?
4. Which tests would best distinguish a clean 64:27 presentation from internal rescaling?
