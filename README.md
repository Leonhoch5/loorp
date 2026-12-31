<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="branding/logo/lockup_white.svg"><img src="branding/logo/lockup_black.svg" alt="loorp" height="130"></picture></p>

![loorp, a black wrist band without a screen, render](branding/renders/hero.jpg)

**A wrist band without a screen that you can build and repair yourself.** It is designed to measure your pulse, movement and skin temperature all day and all night, and to tell you how you slept, how recovered you are and how hard you trained. No subscription. The data stays with you. Everything is open: boards, program, app and case.

> **Prototype, never built so far.** The boards were ordered in December 2026 and are on their way. Everything here is designed, calculated, simulated and tested on a computer. Nothing was measured on a real band. **It is not shown to be safe to charge or to wear**, and it is not a medical device. The pictures are renders, not photos.

| ![Charging contacts on the side](branding/renders/three_quarter.jpg) | ![Skin side with the light sensors](branding/renders/underside.jpg) |
|---|---|
| Two contacts on the side, for charging | Two light sensors and five lamps on the skin side |
| ![Charging head and pod](branding/renders/charging.jpg) | ![One complete set](branding/renders/complete.jpg) |
| Magnetic charging head with USB-C. Off the wrist only | One complete set |

## The app

![Today, recovery, sleep and VO2max, with made-up data](docs/images/app.jpg)

One file, no account, no server. It finds workouts by itself, shows your pulse live, and gives you recovery, effort, sleep score, VO2max, heart rate variability, resting pulse and the days left in the battery. It makes you a [training plan](docs/app.md#training-plan) that fits itself to your recovery, and can take over your [Strava workouts](docs/app.md#strava), swims too. Or you use it [only for the data](docs/app.md#main-app-or-only-the-data), and pass that on to Bevel, Claude or others. With the [loorp extension](connector/README.md) you can simply ask Claude about your data. [How every number is made, and what was checked](docs/app.md)

## What it is

| | |
|---|---|
| Pod | 45.1 x 25.1 x 10.45 mm, 20 mm nylon strap |
| Sensors | pulse (3 green lamps, red, infrared, 2 light sensors), movement, skin temperature |
| Processor and radio | nRF52832, Bluetooth Low Energy |
| Memory | 16 MB, about 70 days of minutes |
| Cell | 120 mAh, 8 to 17 days **calculated** |
| Charging | magnetic head with USB-C, 3.5 to 4.6 hours **calculated** |
| Alarm | vibration, a double tap stops it |
| Water | no claim, not tested |
| Cost | boards for two bands $105 to $128 at JLCPCB, before shipping and tax ([quote of 29 December 2026](hardware/README.md)), other parts about $23 a band, partly assumed ([list](docs/reports/cost.txt)) |

## Build one

![Charging head and band on one board, the version that was ordered](docs/images/boards.jpg)

1. [Order the board](hardware/README.md): charging head and band come as one piece, you saw it in two.
2. [Get the other parts, print the pod, put it together](docs/build.md)
3. [Load the program, open the app, first charge](docs/first_start.md)
4. [Test it](docs/tests.md), in this order and before anybody wears it. [What protects you, and what does not](docs/safety.md)

## Where is what

| | |
|---|---|
| [`hardware/`](hardware/README.md) | the ordered files in `order/`, KiCad 10 projects, parts lists, checks |
| [`firmware/`](firmware/README.md) | the band's program. Finished files in `ready-to-flash/` |
| [`app/`](app/loorp.html) | the app, `loorp.html`, for Chrome and Edge |
| [`connector/`](connector/README.md) | the extension for the Claude app |
| `case/` | STL for printing, STEP and CadQuery source for changes, [drawings](case/drawings.pdf) |
| `sim/` | charging circuit, worst cases, heat, battery life |
| [`branding/`](branding/README.md) | logo, renders and how they were made |
| `docs/` | guides, [the cell](docs/cell.md), [limits](docs/limits.md), [protocol](docs/protocol.md), [engineering reports](docs/reports/README.md) |
| [`CHANGELOG.md`](CHANGELOG.md) | what changed. The older wireless version is in commit [`1abd13c`](https://github.com/Leonhoch5/loorp/tree/1abd13cd59121a09b59439ee08543b353083a76e) |

## Where it comes from

loorp began as a redesign of [LOOPØ by Het Bhavsar](https://github.com/Het-Bhavsar/loop0). The Bluetooth protocol, the health algorithms and the app's connection code come from there and were changed where the hardware is different. Boards, charging, case, drivers and app are new.

Hardware and case: CERN-OHL-S v2. Firmware and app: Apache 2.0. The licence texts are in the folders.
