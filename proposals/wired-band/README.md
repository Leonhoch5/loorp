# loorp

![loorp band, render](branding/renders/hero.jpg)

*Render from the CAD files, not a photo. No device has been built yet.*

**A wrist band without a screen that you can build and repair yourself.** It is designed to measure pulse, movement and skin temperature, store them, and send them to your own phone over Bluetooth. No subscription. All files are open, from the board to the pod.

> **Still under physical validation.** This is prototype 3.1: designed, simulated and checked on paper. It is not built, not measured, not certified and **not shown to be safe to wear or to charge**. The tests in [TESTS.md](TESTS.md) come before the first wearing and the first unwatched charge.

## What it is today

| | | |
|---|---|---|
| Pod | 45.1 x 25.1 x 10.25 mm, 10.55 at the raised symbol, 53.9 mm long with the strap bars | CAD |
| Pulse | three green lamps, one red, one infrared, two light sensors | D |
| Movement | 3-axis sensor MMA8452Q | D |
| Skin temperature | diode at the skin plate. Temperature of the plate, not of the body | A |
| Processor, radio | nRF52832, Bluetooth Low Energy | D |
| Memory | 16 MB, soldered by hand | D |
| Vibration motor, two small side lights | no screen, no button | |
| Cell | 402020, about 120 mAh, **not chosen yet** | A |
| Runtime | 8.5 to 17 days | C |
| Charging | off the wrist, magnetic head with USB-C, 25 to 33 mA, about 4 hours, up to 7 with a weak USB socket | C |
| Strap | 20 mm woven nylon, standard part | A |
| Water | **no claim.** Not tested | U |
| Boards | band 42 x 22 mm, 4 layers. Head 26 x 21 mm, 2 layers | |

Marks: **D** data sheet, **C** calculated, **S** simulated, **A** assumed, **U** untested.

| ![Skin side](branding/renders/underside.jpg) | ![Charging head](branding/renders/charging.jpg) |
|---|---|
| Skin side, strap laid open (render) | Charging head (render) |

More pictures, the logo and how they were made: [branding](branding/README.md).

## Files

The production files of the older band (`hardware/`, `firmware/`, `case/` in the main folder) are not touched.

| Wanted | File |
|---|---|
| **Last engineering gate: verdicts, close pairs, U8, mechanics** | [GATE.md](GATE.md) |
| Release audit: failures, cell, contacts, cost | [AUDIT.md](AUDIT.md) |
| **Order files and settings** | [order/README.md](order/README.md) |
| Safety, failures | [SAFETY.md](SAFETY.md), [simulation](sim_wear.txt), [worst cases](limits.txt), [heat](thermal.txt) |
| Test plan | [TESTS.md](TESTS.md) |
| Cell | [CELLS.md](CELLS.md) |
| Program | [firmware](firmware/README.md) |
| Schematics | [band](board/loorp_wired_band_schematic.pdf), [head](head/loorp_charging_head_schematic.pdf) |
| Boards | [band](board/loorp_wired_band.kicad_pcb), [head](head/loorp_charging_head.kicad_pcb), [measured clearances](board/verify.txt), [band and head together](board/pair_check.txt) |
| Pod, head, cover | [drawings](case/contact_and_head_drawings.pdf), `case/step`, `case/stl`, [collision check](case/fit.txt), [mechanics](case/mechanics.txt) |
| Cost | [cost.txt](cost.txt) |
| Versions | [CHANGELOG.md](CHANGELOG.md) |

## New in prototype 3.1

1. **A dead U8 no longer silences the heat and current trips.** Each of them has a second way that opens the charging switch directly (S). One hidden case is left: [GATE.md](GATE.md), section 4.
2. Copper and parts further from the board edge, on both boards.
3. Room for a real nylon strap under the bars.
4. The L on the lid.

## New in prototype 3

1. **Second current limit in the band.** It measures what really flows into the cell and cuts at 38 to 53 mA. Before, a broken charger chip could give the cell 160 mA; it allows 60.
2. Charging with 25 to 33 mA instead of 44 to 58.
3. **Shape against charging on the wrist:** the base of the head has to lie under the whole pod, where the arm is. With a very loose band this can still be forced, test C7.
4. Flat film sensors instead of beads that did not fit, pressed on by foam.
5. Room for the largest cell together with its wires.
6. The 13 tightest part pairs moved apart. 23 pairs, nearly all next to leadless chips, stay below JLCPCB's advice, none below its limits.

## Came with prototype 2

1. The head has **no processor**. It gives 5 V only while a dry, healthy band answers, 7 times a second, limits to 0.13 A, and locks after an overload or hot pins. No program, no second programmer.
2. A heat fault in the band is stored in hardware and cuts the head too. Before, a dead switch in the band could keep the charger on.
3. Heartbeat: a hanging processor ends the charge.
4. Swapped cell wires are blocked.
5. The charging program exists and passes its tests on a PC.
6. A cover closes the contacts while the band is worn. The band's own magnets hold it.
7. **Error found:** plus and minus of the old head board did not match the pod. It would never have charged. Corrected, and checked by the script from now on.

## Light path to the skin

| | Value | |
|---|---|---|
| Green light to each sensor | 4.25 mm, one sensor on either side | C |
| Top of the sensors to the skin | 1.7 mm | C |
| Top of the lamps to the skin | 2.1 mm | C |
| Windows | 4.0 x 5.0 mm over each sensor, 2.3 x 8.6 mm over the lamps | C |
| Window material | clear UV resin, poured flush and polished. No air gap, no edge | A |
| Walls between lamps and sensors | 0.52 mm black, up to 0.08 mm below the board | C |
| Direction of the sensors | cathode at the wide pad, marked K | D |

The last 0.08 mm leaks light: a line of black silicone on the wall closes it. The plate stands 0 mm out of the pod, so the strap must press it on: elastic strap, snug, no gap to daylight.
**Not known:** how good the pulse is while moving. That needs a wrist.

## Wearing

- Edges at the skin have radii of 0.5 to 0.7 mm, corners 6 mm. No metal towards the skin.
- Contacts sit in a pocket 0.3 mm below the surface, at 0 V when worn, behind the cover.
- Strap: 20 mm, elastic nylon, up to 1.5 mm thick. Each end goes up through its slot, over the bar and back onto itself. The lid stays free.
- Splash and sweat: plate and contacts glued all round, parts painted with conformal coating (not the antenna, sensors, lamps). **Not waterproof.** No claim before test C4.
- Skin temperature is the temperature of the plate, not of the body. Within about 0.5 °C only after calibration, at rest.
- Antenna: no foreign copper in its field, nearest magnet 5.7 mm, nearest contact 10.8 mm, motor 0.2 mm. It must be tuned in the closed pod on a wrist (C21, R7, C22 are ready for that).

## Build

Minus of the cell goes to J4 only, never to ground: the second current limit sits between them.

![Wires](images/wiring.png)

1. Boards from JLCPCB. Solder U4 (memory) by hand, [part A](TESTS.md) of the tests, then load `firmware/band_trial3.hex`.
2. Print shell, plate, head in black resin or PETG, the cover in TPU. Pour the windows, cure fully.
3. Contacts and magnets into the shell from inside, epoxy behind them: that is the seal. Watch the poles: the head must be pulled, turned round it must be pushed away.
4. Sensors and fuse on the cell as in [CELLS.md](CELLS.md). Tape over the cell side of the board.
5. Wires as in the picture. **Measure plus and minus of the cell first.** Cell last.
6. Close it without glue for tests B. Glue with skin-safe silicone only when they have passed.

Rebuild everything: `src/rebuild.sh` (band), `src/rebuild_head.sh` (head), `src/export_all.sh` (order files and checks), `src/all_checks.sh`, `case/wired_case.py`, `case/check_mechanics.py`, `case/drawings.py`, `sim_wear.py`, `limits.py`, `thermal.py`, `cost.py`.

Sources: [BQ21040](https://www.ti.com/lit/ds/symlink/bq21040.pdf), [TPS25200](https://www.ti.com/lit/gpn/tps25200), [TMP302](https://www.ti.com/lit/ds/symlink/tmp302.pdf), [SN74HCS74](https://www.ti.com/lit/gpn/sn74hcs74), [contact test of Umicore](https://mds.umicore.com/storage/ep/jot-ist-03-2021-long-lasting-mobile-devices-thanks-to-rhodium-en-20210901.pdf), [magnets](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-4mm-2mm_S-04-02-N), price list of 27 December 2026.
