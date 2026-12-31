# loorp

A cheap, WHOOP-style wrist band without a screen. It is worn all day, measures pulse, pulse variability, sleep, steps and skin temperature, and is charged on the wrist by a small battery pack that slides over it.

![loorp with its pack](docs/images/band_with_pack.png)

**Version 0.2.2, an untested prototype. Do not order the boards yet:** the charger and the light sensor are not settled, see [charging safety](docs/v0.2/CHARGING_SAFETY.md). Do not use the firmware of 0.2.0 or 0.2.1: their heat stop never reached the pack. Boards, firmware, app and case were checked by computer only. Nobody has built one yet. **Do not charge it on the wrist** before the charging tests have passed. It is not a medical device.

## What it costs

| | |
|---|---|
| Boards at JLCPCB: 5 band boards (2 assembled) and 5 bare pack boards | **$47.99** |
| Material for one complete device, if you build two | **about $49** |
| A first order in Germany for two devices, with parts, shipping, duty and VAT | **about $150 to $170** |

The first line keeps the $50 limit for the boards. The other two are the honest ones: [cost report](docs/v0.2/COST.md).

## Start here

1. [Order the boards and parts](docs/1_order.md)
2. [Print the case, wind the coils, put it together](docs/2_build.md)
3. [First start, app and safety](docs/3_first_start.md)
4. [Test plan with pass and fail](docs/v0.2/TESTS.md)

## New in version 0.3

The band recognises movement, and the new app finds workouts by itself, shows your pulse live and how long the battery will last: [how it works, what was checked and what was not](docs/v0.3/WORKOUTS.md). With the [loorp extension](connector/README.md) Claude always has your newest values. Only programs changed, no board.

## Reports of version 0.2

[Charging safety](docs/v0.2/CHARGING_SAFETY.md), [review of our own work](docs/v0.2/REVIEW.md), [audit](docs/v0.2/AUDIT.md), [battery](docs/v0.2/BATTERY.md), [cost](docs/v0.2/COST.md), [known limits](docs/v0.2/LIMITS.md), [every changed file](docs/v0.2/CHANGES.md), [protocol](docs/v0.2/PROTOCOL.md), [iPhone app](docs/v0.2/IOS.md)

## What it can do

| | loorp | WHOOP 5.0 |
|---|---|---|
| Pod | 39 x 25 x 10.0 mm, 48 mm with the strap bars | 34.7 x 24 x 10.6 mm |
| Screen | none | none |
| Charging | pack slides on while you wear it, wireless | pack slides on while you wear it |
| Battery | 8 to 20 days, calculated. Plan with 8. The app shows the level and the days left, measured from your own use | 14 days, stated by the maker |
| Pulse, variability, sleep, steps | yes, unproven. Unclear readings are left out | yes |
| Skin temperature | trend only | yes |
| Workouts | found without a button: run, ride, walk, strength, or "type not clear". Tested only with other people's recordings | found without a button |
| VO2max | running, bike and from the pulse, estimated, with a range | not compared |
| Effort | 0 to 100 from the pulse, own scale, not validated | strain, 0 to 21 |
| Recovery | 1 to 99, compared with your own nights, with reasons, not validated | score |
| Blood oxygen | rough estimate, not calibrated | yes |
| Buzzing alarm | yes, a double tap stops it | yes |
| ECG | no | only the MG model |
| Water | splashes at best, untested | waterproof |
| Data | stays with you, no subscription | subscription |

![The app, with made-up data](docs/images/app_v03.png)

## What is in the folders

- `hardware/` KiCad 10 projects, schematics as PDF, and the files for JLCPCB in `production/`
- `firmware/` source for both boards, tests, and finished files in `ready-to-flash/`
- `case/` STL for printing, STEP for changing, and the CadQuery source
- `app/loorp.html` the app: one file, several people, all data stays in the browser. Chrome or Edge
- `sim/` the calculations for the coils and the light sensor

The scripts in `hardware/src` built the boards. They contain paths of the machine they ran on. For changes, simply open the KiCad files.

## Where it comes from

loorp is a redesign of [LOOPØ by Het Bhavsar](https://github.com/Het-Bhavsar/loop0). The Bluetooth protocol, the health algorithms and the app's connection code come from there and were changed where the hardware is different. Boards, charging, case and drivers are new. LOOPØ's own phone app should find loorp too, because it speaks the same protocol. That has not been tried.

Hardware and case: CERN-OHL-S v2. Firmware and app: Apache 2.0. loorp has nothing to do with WHOOP; the name is only used for comparison.
