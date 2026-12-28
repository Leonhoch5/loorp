# Test plan, prototype 2

Three kinds of numbers, never mixed: **S** simulated, **C** calculated or from a data sheet, **M** measured. Every M is empty today.
**Nobody wears or charges the band unwatched before parts A to D have passed.** Stop at the first failure.

## A. Table, no cell (bench supply, resistors, warm air)

| No. | Test | How | Pass | S / C | M |
|---|---|---|---|---|---|
| A1 | Shorts | BAT to minus, 3V3 to minus, contact + to minus | above 1 k, 1 k, 2.0 to 2.6 k | - | |
| A2 | First power | 3.8 V, limit 50 mA, on J3/J4 | 3.2 to 3.4 V on 3V3 | - | |
| A3 | Swapped cell | -3.8 V, limit 20 mA, on J3/J4 | below 1 mA, 0 V inside | 0 V (S) | |
| A4 | Head alone | USB supply, limit 200 mA, no band | pins: 5 V behind 47 kOhm, no light | S | |
| A5 | Window | resistor on the pins: 2.4 k, 2.0 k, 1.5 k, 1 k, 10 k, 1 ohm | light only with 2.4 k and 2.0 k | lower limit 1.71 to 1.92 k (C) | |
| A6 | Wet check while charging | 5.6 k across live contacts, then 20 k | off within 0.3 s; stays on | 0.16 s (S) | |
| A7 | Overcurrent | 100, 47, 33, 15, 1 ohm across live contacts | never above 170 mA after 1 ms, off within 0.3 s | 80 to 164 mA (C) | |
| A8 | Limiter alone | as A7 with Q1 bridged | never above 170 mA | 126 mA (S) | |
| A9 | Wrong source | 9 V and 12 V on USB, limit 0.3 A | 0 V on the pins | S | |
| A10 | Heat trips | decade resistor instead of bead 1; warm air on TH3, U7, TH1 | 34.7 to 37.7, 39.7 to 43.1, 48 to 52, 55.5 to 59.2 °C | C | |
| A11 | Beads | each one open, shorted, pulled off while charging | off within 10 ms, locked | 62 µs (S) | |
| A12 | Fault memory | after each trip: wait 24 h, head off and on, processor in reset | stays off | S | |
| A13 | Second way out | bridge Q7, trip a sensor | head off within 0.3 s | 0.07 s (S) | |
| A14 | Heartbeat | stop the program with the pin low, then high | charger off within 0.4 to 2.5 s | 0.9, 1.9 s (S) | |
| A15 | Head's clock | hold OSC low, then high | 5 V off within 1.8 s | 0.1 ms, 0.2 s (S) | |
| A16 | Charger | load instead of a cell, 3.0 to 4.2 V | 44 to 58 mA, never above 4.24 V | C | |
| A17 | Comparators while the supply rises and falls | 1000 times | never on, no false fault that stays | - | |

## B. With a cell, watched, on a stone plate

| No. | Test | Pass | C | M |
|---|---|---|---|---|
| B1 | Incoming cell: size, voltage, capacity, protection at 4.28 V and against a short | 23.0 x 20.5 x 4.3 mm at most, 110 mAh or more | - | |
| B2 | Current drawn: asleep, measuring, radio, lights, motor | 262 µA on average | 262 µA | |
| B3 | Runtime, three full runs | 8 days or more | 8.5 to 17 days | |
| B4 | 20 charges at 15, 25 and 30 °C, thermocouples on cell, U2, D2, F1, contacts, skin plate | cell below 38 °C, no stop at 25 °C | +3 to 7 °C | |
| B5 | The same under a blanket | trips or stays below 45 °C | +13 °C | |
| B6 | Empty cells at 0, 2.5 and 3.0 V | charges gently or refuses | S | |
| B7 | 70 ohm across the contacts inside the pod (a hidden fault of 70 mA) | outside below 60 °C, trip | +17 °C | |

## C. Pod, contacts, water

| No. | Test | Pass | M |
|---|---|---|---|
| C1 | 1,000 times head on and off | pull force above 70 %, contact below 0.1 ohm | |
| C2 | Coin, key, paper clip, steel wool on the live head for 1 h | below 45 °C, no spark | |
| C3 | Artificial sweat: 48 h bare with the cover on, then 100 charges started wet | no visible attack, never 5 V on wet contacts | |
| C4 | Weighed, 30 min under 10 cm of water, weighed again, opened | dry inside. Allows the words "splash proof", nothing more | |
| C5 | Drop from 1 m on wood, six sides; strap bars pulled with 50 N | no crack, still tight | |
| C6 | Finger along every edge, inside of a wet arm for 8 h with an empty pod | no mark | |

## D. Before skin contact with electronics

| No. | Test | Pass | M |
|---|---|---|---|
| D1 | Skin plate in every fault of part A that can happen while worn | below 41 °C | |
| D2 | Papers of resin, glue, contact plating (nickel) | skin contact allowed | |
| D3 | Pulse against a chest strap: sitting, walking, running, typing; light and dark skin; tight and loose strap | sitting: within 3 beats 95 % of the time. Moving: written down, not promised | |
| D4 | Light leak: band on black cloth, on white paper, in the sun | dark reading below 5 % of full scale | |
| D5 | Radio inside the closed pod, on the wrist, phone in the other pocket | 3 m without gaps. Tune C21, R7, C22 if not | |
| D6 | Skin temperature against a thermometer | after calibration within 0.5 °C at rest. It is the temperature of the plate, not of the body | |
| D7 | One week worn, charged only off the wrist, skin looked at every day | no redness | |
