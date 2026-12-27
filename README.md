# loorp

A cheap, WHOOP-style wrist band without a screen. It is worn all day, measures pulse, pulse variability, sleep, steps and skin temperature, and is charged on the wrist by a small battery pack that slides over it.

![loorp with its pack](docs/images/band_with_pack.png)

**This is an untested first prototype.** Boards, firmware and case were checked by computer only. Nobody has built one yet. Order it to experiment with. It is not a medical device.

## What the boards cost at JLCPCB

| | |
|---|---|
| Band board: 5 boards, 2 of them assembled | $45.97 |
| Pack board: 5 bare boards | $2.00 |
| **Together** | **$47.97** |

Prices of 22 to 27 December 2026. JLCPCB also bills a few spare parts, about $1. **Shipping and import VAT come on top.** So do the parts below.

To stay under $50, two things are left for you to solder: the pack board (large parts) and one 8-pin memory chip on the band. If JLCPCB fits the memory chip too, the total is $53.12. If it also assembles the pack, it is about $74.

## Start here

1. [Order the boards and parts](docs/1_order.md)
2. [Print the case, wind the coils, put it together](docs/2_build.md)
3. [First start, safety, what is still open](docs/3_first_start.md)

## What it can do

| | loorp | WHOOP 5.0 |
|---|---|---|
| Pod | 39 x 25 x 10.0 mm, 48 mm with the strap bars | 34.7 x 24 x 10.6 mm |
| Screen | none | none |
| Charging | pack slides on while you wear it, wireless | pack slides on while you wear it |
| Battery | about 10 days, calculated | 14 days, stated by the maker |
| Pulse, variability, sleep, skin temperature, steps | yes | yes |
| Blood oxygen | rough estimate, not calibrated | yes |
| Buzzing alarm | yes, a double tap stops it | yes |
| ECG | no | only the MG model |
| Water | splashes at best, untested | waterproof |
| Data | stays with you, no subscription | subscription |

## What is in the folders

- `hardware/` KiCad 10 projects, schematics as PDF, and the files for JLCPCB in `production/`
- `firmware/` source for both boards, tests, and finished files in `ready-to-flash/`
- `case/` STL for printing, STEP for changing, and the CadQuery source
- `app/loorp.html` the app: one file, runs in Chrome or Edge on a computer or Android
- `sim/` the calculations for the coils and the light sensor

The scripts in `hardware/src` built the boards. They contain paths of the machine they ran on. For changes, simply open the KiCad files.

## Where it comes from

loorp is a redesign of [LOOPØ by Het Bhavsar](https://github.com/Het-Bhavsar/loop0). The Bluetooth protocol, the health algorithms and the app's connection code come from there and were changed where the hardware is different. Boards, charging, case and drivers are new. LOOPØ's own phone app should find loorp too, because it speaks the same protocol. That has not been tried.

Hardware and case: CERN-OHL-S v2. Firmware and app: Apache 2.0. loorp has nothing to do with WHOOP; the name is only used for comparison.
