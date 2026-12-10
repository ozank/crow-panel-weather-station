# CrowPanel E-Paper Weather Station

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PlatformIO](https://img.shields.io/badge/built%20with-PlatformIO-orange.svg)](https://platformio.org)
![Platform](https://img.shields.io/badge/MCU-ESP32--S3-green.svg)

<table>
  <tr>
    <td width="50%"><img src="case/v3/out/render_v3_fridge.png" alt="Render of the weather station in its v3 wooden case on a fridge door"></td>
    <td width="50%"><img src="docs/photo_fridge.jpg" alt="Photo of the finished weather station on a fridge door"></td>
  </tr>
  <tr>
    <td align="center"><em>Render of the v3 wooden case</em></td>
    <td align="center"><em>The finished build on the fridge</em></td>
  </tr>
</table>

## The idea

This is a small weather display for the place you pass every morning. Stick it on the fridge or by the
front door, and one glance before you head out tells you whether you need a coat, an umbrella or
sunglasses. It shows the weather now and over the next 24 hours, all in large, easy-to-read type.

It's made to be forgotten about. There are no cables, no app, no account and nothing to charge
every week: one battery lasts about a year, and the forecast updates itself in the background. The
e-paper screen looks like printed paper, so it doesn't glow at night or light up a dark kitchen. The
wooden case holds onto any steel surface with hidden magnets, so there's nothing to drill or screw.
It suits a family kitchen, a holiday home, a boat or a workshop: anywhere with Wi-Fi where the weather matters and a
phone isn't always to hand.

## What it is

Firmware that turns the **Elecrow CrowPanel ESP32-S3 2.13" e-paper** board into a battery-powered weather
station. It uses the board's built-in Wi-Fi to download a forecast from [Open-Meteo](https://open-meteo.com)
(free, no API key), draws it on the e-paper panel and spends almost all of its time in deep sleep.
It runs for about a year on a single 18650 cell (estimated).

No extra electronics are needed: just the board, a battery and a USB-C cable. There's also an optional
[wooden case](case/v3/), milled on a small hobby CNC, that holds onto a fridge with hidden magnets.

![Screen layout](docs/preview.png)

## Features

- **Now:** a big weather icon and the current temperature with feels-like, so one glance on the way out is enough
- **Next 24 hours:** the high, low and highest chance of rain for the coming day
- **Through the day:** six slots on a 4-hour grid, with the chance of rain when it is 20 % or more
- **Day and night icons:** sun, moon, cloud, rain, drizzle, snow, fog and thunder, drawn at any size
- **Designed for battery power:** hourly redraws without Wi-Fi, a handful of scheduled downloads a day,
  no wake-ups at night, and no refresh when nothing has changed
- **Works offline:** keeps the screen up to date from its cached forecast for about a day if Wi-Fi drops
- **Refresh on demand:** press **MENU** or push the **dial** to download a new forecast right away

---

## Hardware

### What you need

| Item | Notes |
|---|---|
| [CrowPanel ESP32 2.13" E-Paper HMI Display](https://www.elecrow.com/crowpanel-esp32-2-13-e-paper-hmi-display-with-122-250-resolution-black-white-color-driven-by-spi-interface.html) | The board this firmware is written for |
| 18650 Li-ion cell + holder | The board's `BAT` socket is a 2-pin **JST SH 1.0 mm**. Most holders have bare leads, so join them to a JST SH pigtail (solder, crimp or a small screw connector) |
| USB-C cable | For flashing and charging |

Any single-cell 3.7 V Li-ion or LiPo battery works; battery life scales with its capacity.

> **Check the battery polarity before plugging it in.** Battery leads don't follow a standard wire colour
> for this connector. Match + and − to the markings on the board, because a reversed battery can damage it.

### Board overview

| Part | Details |
|---|---|
| MCU | ESP32-S3, 240 MHz, Wi-Fi + Bluetooth LE, 8 MB flash, 8 MB PSRAM |
| Display | 2.13" black/white e-paper, 122 × 250 px, SPI; SSD1680 controller |
| USB | USB-C through a CH340K USB-serial bridge |
| Power | 4054-type Li-ion charger (~330 mA), RY3420 3.3 V buck regulator, 2-pin SH 1.0 battery socket |
| Controls | MENU and EXIT buttons, 3-way dial (up / down / press), RESET and BOOT buttons |
| Expansion | GPIO header (IO40, IO41), UART header |

Schematics, datasheets and 3D files are in Elecrow's
[hardware repository](https://github.com/Elecrow-RD/CrowPanel-ESP32-2.13-E-paper-HMI-Display-with-122-250).

### Case

The current case is **[v3](case/v3/)**: a compact block of solid wood, **90.5 × 45 × 30.7 mm**, milled
from three 10 mm blanks on a small CNC (written for a Proxxon MF70 running GRBL). The 18650 sits right
behind the screen, and only 1.5 mm of wood is left in front of it.

- **A (front)** holds the board behind the window, and **B1 (ring)** is glued to it.
- **B2 (back block)** stays on the fridge. Magnet stacks in blind pockets hold it to the steel through a
  1 mm back wall, so its back face is plain wood.
- To swap the battery, pull A + B1 off B2. Magnets hold the two halves together and two dowel pins line
  them up.

[`case/v3/`](case/v3/) has the Python scripts that generate the drawings (SVG/DXF), G-code, STEP models
and renders, plus the milling order and assembly steps.

![v3 side sections](case/v3/out/sections_v3.png)

Earlier versions are kept for reference:

| Version | Build | Size | Notes |
|---|---|---|---|
| [v1](case/) | Laser-cut, 9 layers of 3 mm plywood | 94.7 × 76.5 × 27 mm | Battery below the screen, separate mount plate |
| [v2](case/v2/) | CNC-milled wood + 3 mm plywood mount plate | 90.5 × 45 × 33.2 mm | Battery behind the screen, 4 parts |
| **[v3](case/v3/)** | CNC-milled wood | **90.5 × 45 × 30.7 mm** | Mount plate merged into the back block, 3 parts |

### Pinout used by the firmware

| Function | GPIO | Notes |
|---|---|---|
| Panel power | 7 | High = panel powered |
| SPI SCK / MOSI | 12 / 11 | |
| Panel CS / DC / RST / BUSY | 14 / 13 / 10 / 9 | |
| LED | 19 | On while awake |
| MENU / EXIT | 2 / 1 | Active low; MENU wakes the board |
| Dial up / down / press | 6 / 4 / 5 | Active low; press wakes the board |

### Battery life

These are estimates for an 18650 cell (~3000 mAh, ~2500 mAh usable), not measurements:

| | Per day |
|---|---|
| 5–6 Wi-Fi downloads | ~0.5 mAh |
| ~12 hourly redraws without Wi-Fi | ~0.15 mAh |
| Board current while asleep (~100 µA expected) | ~2.4 mAh |
| Li-ion self-discharge (~2 %/month) | ~2 mAh |
| **Total** | **~5 mAh → about 13–16 months per charge** |

After these changes, the largest remaining drain is the board's own current while asleep. The regulator's
feedback divider alone draws about 60 µA. To check your board, put a meter in series with the battery
while it's asleep. A full charge over USB-C takes about 10 hours.

---

## Quick start

### 1. Install the tools

Install [VS Code](https://code.visualstudio.com) and the
[PlatformIO extension](https://platformio.org/install/ide?install=vscode), or just the
[PlatformIO CLI](https://docs.platformio.org/en/latest/core/installation/index.html).
PlatformIO downloads the ESP32 toolchain and libraries the first time you build.

On some systems you also need the
[CH340 USB driver](https://www.wch-ic.com/downloads/CH341SER_ZIP.html) (Windows, older macOS).

### 2. Get the code

```sh
git clone https://github.com/ozank/crow-panel-weather-station.git
cd crow-panel-weather-station
```

### 3. Add your Wi-Fi details

```sh
cp include/secrets.example.h include/secrets.h
```

Edit `include/secrets.h`:

```c
#define WIFI_SSID     "your-network"
#define WIFI_PASSWORD "your-password"
```

`secrets.h` is in `.gitignore`, so your password stays out of git. The ESP32 supports 2.4 GHz networks
only.

### 4. Set your location

In `include/config.h`:

```c
#define LOCATION_NAME   "ODTU, Ankara"
#define LATITUDE        39.8914f
#define LONGITUDE       32.7847f
```

To look up coordinates, use
`https://geocoding-api.open-meteo.com/v1/search?name=YourCity&count=1` or right-click a spot in any map app.
Times and dates are shown in local time for that location automatically.

### 5. Flash

Connect the board over USB-C and run:

```sh
pio run -t upload
pio device monitor        # optional, 115200 baud
```

In VS Code, use the PlatformIO **Upload** and **Monitor** buttons in the status bar.

If the upload can't connect, hold **BOOT**, tap **RESET**, release **BOOT** and try again.

### 6. Check that it works

Within about 10 seconds the panel flashes a few times and shows the forecast. The serial monitor shows
something like:

```
[main] wake cause 0, fetch yes
[wx] 23.6 C code 2, 48 h / 4 days cached
[epd] controller: SSD1680 (GxEPD2)
[main] awake 3120 ms
[main] sleeping 1223 s
```

After that the board sleeps and the serial port goes quiet. It wakes by itself shortly after each hour.
Press **MENU** to wake it and reconnect the serial monitor.

### 7. Go wireless

Unplug USB and connect the battery (check the polarity). The battery charges
whenever USB-C is connected.

### Troubleshooting

| Symptom | What to try |
|---|---|
| Screen shows **No Wi-Fi** | Check the network name and password in `secrets.h`, and that the network is 2.4 GHz. It retries by itself; press MENU to retry now. |
| Screen shows **No data** | Wi-Fi works but the forecast download failed. Check that the network allows `api.open-meteo.com`. |
| Nothing appears on the panel | Pass `115200` as the first argument of `g_display.init()` in `src/epd.cpp` to log the BUSY timing, and try `examples/hello_epd`, a minimal screen test. |
| Image is upside down | Set `ROTATE_180 1` in `include/config.h`. |
| Upload fails, port not found | Install the CH340 driver and use a USB-C cable that carries data. |

---

## Software

### How it works

```
      ┌────────────── deep sleep (~1 h, 7 h at night, or MENU / dial) ◄───────┐
      ▼                                                                       │
    wake ──► download due? ──yes──► Wi-Fi on ─► Open-Meteo ─► cache + clock   │
                  │ no                                            │           │
                  ▼                                               ▼           │
           build screen from cache ◄──────────────── Wi-Fi off ◄──┘           │
                  │                                                           │
        same picture as last time? ──yes─────────────────────────────────────┤
                  │ no                                                        │
                  ▼                                                           │
      panel refresh ─────────────────────► panel off ─► schedule next wake ─┘
```

- **Forecast cache:** each download holds 48 hourly and 4 daily entries. These are kept in RTC memory,
  which survives deep sleep, so hourly wakes need only a few hundred milliseconds of CPU time and no radio.
- **Clock:** the time comes from the `Date` header of the forecast download and the ESP32's RTC keeps it
  during sleep, so no NTP server is needed. Any drift is corrected at each download.
- **Refresh skipping:** the frame is hashed, and if it matches what's on the panel, the panel isn't touched.
- **Download schedule:** forecasts are fetched at fixed local hours, so a fresh one is always there at
  07:00 before leaving the house. If a download hour is missed, the next wake catches up.
- **Retry back-off:** a failed download retries after 5, 10, 20 and 40 minutes, then every hour, but
  not during the quiet hours.
- **Fast reconnect:** the access point's channel and BSSID are remembered, which skips the Wi-Fi scan.
- **Panel driver:** [GxEPD2](https://github.com/ZinggJM/GxEPD2) with the GDEY0213B74 (SSD1680) panel
  class. The screen is drawn into an Adafruit GFX canvas, then sent to the panel as one full refresh.

### Configuration

All options are in `include/config.h`:

| Option | Default | Meaning |
|---|---|---|
| `LOCATION_NAME`, `LATITUDE`, `LONGITUDE` | ODTU, Ankara | Forecast location (the name is not shown on screen) |
| `QUIET_START_H`, `QUIET_END_H` | 0, 7 | No wake-ups between these hours |
| `FETCH_HOURS_WEEKDAY` | 7, 12, 16, 19, 22 | Download hours Monday to Friday |
| `FETCH_HOURS_WEEKEND` | 7, 10, 13, 16, 19, 22 | Download hours on Saturday and Sunday |
| `WAKE_OFFSET_S` | 90 | Seconds after the hour to wake (allows for clock drift) |
| `RETRY_MINUTES`, `RETRY_MAX_MINUTES` | 5, 60 | Retry back-off after a failed download |
| `OFFLINE_AFTER_HOURS` | 6 | Show the update time inverted (white on black) once the data is this old |
| `WIFI_TIMEOUT_MS`, `HTTP_TIMEOUT_MS` | 15000, 10000 | Network timeouts |
| `ROTATE_180` | 0 | Flip the image |

### Project layout

```
include/
  config.h            location, timings, pins
  secrets.example.h   template for your Wi-Fi details (copy to secrets.h)
src/
  main.cpp            wake cycle: download if due, draw, sleep
  weather.cpp/.h      Open-Meteo download, forecast cache, screen data
  ui.cpp/.h           screen layout and weather icons (Adafruit GFX)
  epd.cpp/.h          panel output through GxEPD2
  clock.cpp/.h        wall clock kept by the RTC
  schedule.cpp/.h     download hours, quiet hours and next wake time
examples/
  hello_epd/          minimal screen test (frame and text)
case/
  v3/                 current case: milled wood, drawings, G-code, STEP, renders
  v2/                 previous milled case with a separate mount plate
  case.py, out/       v1 laser-cut plywood case
  screen_texture.png  screen image used in the renders
docs/
  preview.png         screen preview
platformio.ini        build settings and libraries
```

Dependencies (installed by PlatformIO): [Adafruit GFX](https://github.com/adafruit/Adafruit-GFX-Library)
and [ArduinoJson](https://arduinojson.org), on the Arduino core for ESP32.

### Project status

The firmware has been checked in a desktop simulation: a 30-hour run with a Wi-Fi outage and a button
press, on both panel controllers. It is still being tested on real boards. If you try it, please open an
issue with the controller your board reports (`[epd] controller: ...`) and anything that looks wrong. Sleep
current measurements are especially welcome.

## Contributing

Issues and pull requests are welcome. Ideas that would fit well:

- Setting up Wi-Fi from a phone (captive portal) instead of `secrets.h`
- °F / mph units
- Pages you can switch with the dial
- Partial refresh for faster updates

## License

[MIT](LICENSE) © 2026 [Ozan Keysan](https://keysan.me)

## Credits

- E-paper driver: [GxEPD2](https://github.com/ZinggJM/GxEPD2) by Jean-Marc Zingg
- Weather data by [Open-Meteo.com](https://open-meteo.com), licensed
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
