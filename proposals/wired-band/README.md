# loorp prototype 3: wearable band with magnetic charging contacts

**Designed to be worn. Not built, not measured, not shown to be safe.** The tests in [TESTS.md](TESTS.md) come before the first wearing and the first unwatched charge.
The production files of the older band (`hardware/`, `firmware/`, `case/`) are not touched.

Marks: **D** data sheet, **C** calculated, **S** simulated, **A** assumed, **U** untested.

![Pod and charging head](images/pod_and_head.png)

| Wanted | File |
|---|---|
| **Release audit: verdicts, failures, evidence, cost** | [AUDIT.md](AUDIT.md) |
| **Order files and settings** | [order/README.md](order/README.md) |
| Safety, failures | [SAFETY.md](SAFETY.md), [simulation](sim_wear.txt), [worst cases](limits.txt), [heat](thermal.txt) |
| Test plan | [TESTS.md](TESTS.md) |
| Cell | [CELLS.md](CELLS.md) |
| Program | [firmware](firmware/README.md) |
| Schematics | [band](board/loorp_wired_band_schematic.pdf), [head](head/loorp_charging_head_schematic.pdf) |
| Boards | [band](board/loorp_wired_band.kicad_pcb), [head](head/loorp_charging_head.kicad_pcb), [measured clearances](board/verify.txt) |
| Pod, head, cover | [drawings](case/contact_and_head_drawings.pdf), `case/step`, `case/stl`, [collision check](case/fit.txt) |
| Cost | [cost.txt](cost.txt) |

## Sizes

| | |
|---|---|
| Band board | 42 x 22 mm, 4 layers, 0.8 mm (was 40 x 22) |
| Head board | 26 x 21 mm, 2 layers, 1.0 mm (unchanged) |
| Pod | 45.1 x 25.1 x 10.25 mm, 53.9 mm with the strap bars (was 43.1 x 25.1 x 9.45) |
| Head | 29.4 x 25.8 x 15.3 mm, its base reaches 25 mm further under the pod |

Two millimetres more length and 0.8 mm more height pay for the wires of the cell, flat temperature sensors, the second current limit and wider gaps between the parts.

## New in prototype 3

1. **Second current limit in the band.** It measures what really flows into the cell and cuts at 38 to 53 mA. Before, a broken charger chip could give the cell 160 mA; it allows 60.
2. Charging with 25 to 33 mA instead of 44 to 58.
3. **No charging on the wrist, by shape:** the base of the head has to lie under the whole pod.
4. Flat film sensors instead of beads that did not fit, pressed on by foam.
5. Room for the largest cell together with its wires.
6. All part pairs that were tighter than JLCPCB advises moved apart.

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
- Strap: 20 mm, elastic nylon, through both slots and over the top.
- Splash and sweat: plate and contacts glued all round, parts painted with conformal coating (not the antenna, sensors, lamps). **Not waterproof.** No claim before test C4.
- Skin temperature is the temperature of the plate, not of the body. Within about 0.5 °C only after calibration, at rest.
- Antenna: no foreign copper in its field, nearest magnet 5.5 mm, nearest contact 10.4 mm. It must be tuned in the closed pod on a wrist (C21, R7, C22 are ready for that).

## Build

Minus of the cell goes to J4 only, never to ground: the second current limit sits between them.

![Wires](images/wiring.png)

1. Boards from JLCPCB. Solder U4 (memory) by hand, [part A](TESTS.md) of the tests, then load `firmware/band_trial3.hex`.
2. Print shell, plate, head in black resin or PETG, the cover in TPU. Pour the windows, cure fully.
3. Contacts and magnets into the shell from inside, epoxy behind them: that is the seal. Watch the poles: the head must be pulled, turned round it must be pushed away.
4. Sensors and fuse on the cell as in [CELLS.md](CELLS.md). Tape over the cell side of the board.
5. Wires as in the picture. **Measure plus and minus of the cell first.** Cell last.
6. Close it without glue for tests B. Glue with skin-safe silicone only when they have passed.

Rebuild everything: `src/rebuild.sh` (band), `src/rebuild_head.sh` (head), `src/export_all.sh` (order files and checks), `case/wired_case.py`, `case/drawings.py`, `sim_wear.py`, `limits.py`, `thermal.py`, `cost.py`.

Sources: [BQ21040](https://www.ti.com/lit/ds/symlink/bq21040.pdf), [TPS25200](https://www.ti.com/lit/gpn/tps25200), [TMP302](https://www.ti.com/lit/ds/symlink/tmp302.pdf), [SN74HCS74](https://www.ti.com/lit/gpn/sn74hcs74), [contact test of Umicore](https://mds.umicore.com/storage/ep/jot-ist-03-2021-long-lasting-mobile-devices-thanks-to-rhodium-en-20210901.pdf), [magnets](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-4mm-2mm_S-04-02-N), price list of 27 December 2026.
