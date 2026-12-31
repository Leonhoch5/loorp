# Test plan, prototype 3.1

Three kinds of numbers, never mixed: **S** simulated, **C** calculated or from a data sheet, **M** measured. Every M is empty today.
**Nobody wears or charges the band unwatched before parts A to D have passed.** Stop at the first failure.

The boards come in one piece. Do A0 before you [saw them apart](../hardware/README.md), everything else after. Parts of the head carry + 100 in their names on the joined board: F1 of the head is F101. The program has to be 0.4 or newer: older ones never start to charge.

## A. Table, no cell (bench supply, resistors, warm air)

| No. | Test | How | Pass | S / C | M |
|---|---|---|---|---|---|
| **A0** | **Both fuses, before any power** | F1 on the band, F1 on the head. No cell, no supply, no cable. Magnifier, then the meter across the two metal ends of the fuse, minus the reading with the tips held together | solder on both ends, nothing metallic between the pads. Band 0.5 to 4.5 ohm, head 0.1 to 0.85 ohm | same (D) | |
| A1 | Shorts | BAT to minus, 3V3 to minus, contact + to minus | above 1 k, 1 k, 2.0 to 2.6 k | - | |
| A2 | First power | 3.8 V, limit 50 mA, on J3/J4 (J4 is not ground: R42 lies between) | 3.2 to 3.4 V on 3V3 | - | |
| A3 | Swapped cell | -3.8 V, limit 20 mA, on J3/J4 | below 1 mA, 0 V inside | 0 V (S) | |
| A4 | Head alone | USB supply, limit 200 mA, no band | pins: 5 V behind 47 kOhm, no light | S | |
| A5 | Window | resistor on the pins: 2.4 k, 2.0 k, 1.5 k, 1 k, 10 k, 1 ohm | light only with 2.4 k and 2.0 k | lower limit 1.71 to 1.92 k (C) | |
| A6 | Wet check while charging | 5.6 k across live contacts, then 20 k | off within 0.3 s; stays on | 0.16 s (S) | |
| A7 | Overcurrent | 100, 47, 33, 15, 1 ohm across live contacts | never above 170 mA after 1 ms, off within 0.3 s | 80 to 164 mA (C) | |
| A8 | Limiter alone | as A7 with Q1 bridged | never above 170 mA | 126 mA (S) | |
| A9 | Wrong source | 9 V and 12 V on USB, limit 0.3 A | 0 V on the pins | S | |
| A10 | Heat trips | decade resistor instead of sensor 1; warm air on TH3, U7, TH1 | 34.7 to 37.7, 39.7 to 43.1, 48 to 52, 55.5 to 59.2 °C | C | |
| A11 | Sensors | each one open, shorted, wire pulled off while charging | off within 10 ms. Sensor 1: locked. Sensor 2: starts again when it is back | 62 µs (S) | |
| A11b | Sensor off the cell | sensor 1, then 2, in a cup of 20 °C, the other at 30 °C, program running | program stops within 5 s | 5 °C apart (P) | |
| A12 | Fault memory | after each trip: wait 24 h, head off and on, processor in reset | stays off | S | |
| A13 | Second way out | bridge Q7, trip a sensor | head off within 0.3 s | 0.07 s (S) | |
| A14 | Heartbeat | stop the program with the pin low, then high | charger off within 0.4 to 2.5 s | 0.9, 1.9 s (S) | |
| A15 | Head's clock | hold OSC low, then high | 5 V off within 1.8 s | 0.1 ms, 0.2 s (S) | |
| A16 | Charger | load instead of a cell, 3.0 to 4.2 V | 25.1 to 33.0 mA, never above 4.24 V | C | |
| **A18** | **Second current limit** | cell model (supply 3.8 V with 68 ohm across it) on J3/J4. While charging bridge TP8 to J3 with 33 ohm, then 15 ohm; meter in the wire to J4 | trips between 38.1 and 52.6 mA, within 10 ms, locked, head off | 45.1 mA, below 1 ms (C, S) | |
| A19 | Short behind the cell | 0.5 ohm from J3 to ground with a real protection board and the fuse in the wire, bench supply 4.2 V, 5 A | protection board or fuse opens, R42 and D10 below 80 °C | - | |
| **A20** | **Second way, without the memory in U8** | 5 V, limit 60 mA, on the contacts instead of the head. While charging join pad 1 of C43 to ground: U8 can no longer clear its latch. Then trip each sensor; oscilloscope at TP10 (gate of Q8), meter in the wire to J4 | TP10 below 0.5 V and cell current 0 within 10 ms, for cell, skin, board and current trip | 0 mA (S) | |
| A17 | Comparators while the supply rises and falls | 1000 times | never on, no false fault that stays | - | |

**Why A0.** A fuse that is bridged, or the wrong one, works like a good one. No later test finds it, only the first real short does.
- **Bridge:** the two pads are 0.9 mm apart under the part. The head fuse can have only 0.1 ohm, so a cheap meter cannot tell it from a bridge: there the magnifier decides.
- **Wrong fuse:** band below 0.5 ohm or head above 0.85 ohm. Between 0.5 and 0.85 ohm both would fit: compare the print on the two parts too. I have not verified what is printed on them.
- **Open:** no charging. Annoying, not dangerous.
- **If A0 fails: no power on that board.** After a fuse has tripped it reads higher for a while. Let it cool and measure again.
- Values: JLCPCB part list of 27 December 2026. Band C516070, JK-SMD0805-020-30V: holds 0.2 A, trips at 0.5 A, 30 V. Head C910822, BSMD0805-050-24V: holds 0.5 A, trips at 1 A, 24 V.

## B. With a cell, watched, on a stone plate

| No. | Test | Pass | C | M |
|---|---|---|---|---|
| B1 | Incoming cell: size, voltage, capacity, protection at 4.28 V and against a short | 23.0 x 20.5 x 4.3 mm at most, 110 mAh or more | - | |
| B2 | Current drawn: asleep, measuring, radio, lights, motor | 262 µA on average | 262 µA | |
| B3 | Runtime, three full runs | 8 days or more | 8.5 to 17 days | |
| B4 | 20 charges at 15, 25 and 30 °C, both film sensors against thermocouples on cell, U2, D2, F1, contacts, skin plate | cell below 38 °C, no stop at 25 °C, sensors within 2 °C of the thermocouple | +2 to 5 °C | |
| B5 | The same under a blanket | trips or stays below 45 °C | +9 °C | |
| B6 | Empty cells at 0, 2.5 and 3.0 V | charges gently or refuses | S | |
| B7 | 70 ohm across the contacts inside the pod (a hidden fault of 70 mA) | outside below 60 °C, trip | +17 °C | |

## C. Pod, contacts, water

| No. | Test | Pass | M |
|---|---|---|---|
| C1 | 1,000 times head on and off | pull force above 70 %, contact below 0.1 ohm | |
| C2 | Coin, key, paper clip, steel wool on the live head for 1 h | below 45 °C, no spark | |
| C3 | Artificial sweat: 48 h bare with the cover on, then 100 charges started wet | no visible attack, never 5 V on wet contacts | |
| C4 | Weighed, 30 min under 10 cm of water, weighed again, opened | dry inside. Allows the words "splash proof", nothing more | |
| **C7** | **Head on a worn band:** five wrists, strap as worn, try to push the head on from every side; then one hole looser | pins never touch (no green light). Calculated: base would have to sink 6.2 mm into the arm (C) | |
| C5 | Drop from 1 m on wood, six sides; strap bars pulled with 50 N; strap closed and opened 200 times | no crack, still tight, bar edges do not cut the nylon | |
| C6 | Finger along every edge and over the raised symbol, inside of a wet arm for 8 h with an empty pod | no mark | |

## D. Before skin contact with electronics

| No. | Test | Pass | M |
|---|---|---|---|
| D1 | Skin plate in every fault of part A that can happen while worn | below 41 °C | |
| D2 | Papers of resin, glue, contact plating (nickel) | skin contact allowed | |
| D3 | Pulse against a chest strap: sitting, walking, running, typing; light and dark skin; tight and loose strap | sitting: within 3 beats 95 % of the time. Moving: written down, not promised | |
| D4 | Light leak: band on black cloth, on white paper, in the sun | dark reading below 5 % of full scale | |
| D5 | Radio inside the closed pod, on the wrist, phone in the other pocket | 3 m without gaps. If not: note on D5 | |
| D6 | Skin temperature against a thermometer | after calibration within 0.5 °C at rest. It is the temperature of the plate, not of the body | |
| D7 | One week worn, charged only off the wrist, skin looked at every day | no redness | |

**Note on D5: the antenna on the 1.0 mm board. Nothing here is measured.**
- The antenna is TI's printed one, SWRA117D. TI's own board has 0.25 + 0.50 + 0.25 = **1.0 mm** of FR-4 (readme 1.3 of the CC2511 USB dongle design, [swrc062c](https://www.ti.com/tool/download/SWRC062), file `CC2511_USB_Dongle_Reference_Design_readme_1_3.txt`, read in a [copy](https://github.com/amberhailin/wifi_test/tree/master/CC2530_BasicRF/docs/English_Docs/CC2531%20USB%20Dongle/swrc062c_CC2511_USB_Dongle_sch)). TI's [note](https://www.ti.com/lit/pdf/swra117) wants the same thickness and material.
- **So 1.0 mm is closer to TI's board than 0.8 mm was.** Without copper and mask our 1.0 mm board has 0.2104 + 0.45 + 0.2104 = 0.87 mm of FR-4, the 0.8 mm board would have 0.67 (C).
- **Pod, motor and wrist pull the antenna down, nobody knows how far.** Expect to lose some range. TI states about 250 MHz of bandwidth in free air and about 100 MHz with its stick in a laptop. Bluetooth needs 80.
- The feed line stays as it is: the layer under it is 0.2104 mm in both stacks, only the core is thicker, 0.45 instead of 0.25 mm ([JLCPCB](https://cart.jlcpcb.com/client/template/placeOrder/impedance.html)).
- As delivered: C21 and C22 empty, R7 0 ohm. Good values can only be found by measuring, in the closed pod on a wrist.
- **These three parts correct the match, not the frequency.** If the antenna sits far too low, only a shorter antenna helps. That is new copper and new Gerber files: decide it first, do not try it with parts.
