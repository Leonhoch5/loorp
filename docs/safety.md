# Charging and wearing safety, prototype 3.1

**Nothing here has been measured on hardware.** S = simulated ([charging.txt](../sim/charging.txt)), C = calculated from data sheet limits ([limits.txt](../sim/limits.txt)), P = tested program on a PC, U = untested.

## 1. How the current flows

```
USB-C > fuse F1 0.5 A > limiter U1 0.13 A, cuts above 7.6 V > switch Q1 > pin | contact > fuse F1 0.2 A > diode D2 > switch Q7 > charger U2 > Q9 > fuse in the wire > cell > R42 1 ohm > ground
                                                        ^                                                  ^                                   ^
              head, no processor: window check 7 x a second,                      band: latch, only while the processor gives a heartbeat     blocks a swapped cell
              clock, memory for overload and hot pins                             band: memory for every heat fault, and for too much current into the cell (U11 at R42)
```

Both ends must agree, and both can cut alone. **Default is off** on both sides.

Inside the band a trip now takes **two ways**: through U8, which stores it and tells the head, and past U8 through the second half of U10, which opens Q7 directly.

## 2. What was asked, and what does it now

| Wanted | Solution | Works without a program | Evidence |
|---|---|---|---|
| Off by default | Q7 needs a set latch, Q1 needs a fresh "dry band" answer | yes | S |
| Limit for cable, contacts, board | U1 in the head: 80 to 164 mA. Overload for 5 to 12 ms: off and locked, or the next check finds the short. **This does not protect the cell** (60 mA) | yes | S, C |
| **Limit for the cell** | charger U2 gives 25.1 to 33.0 mA. A second circuit, U11 with R42, measures the current into the cell itself and trips at 38.1 to 52.6 mA: charger off, head off, stored | yes | S, C |
| Cell temperature | two film sensors on the cell, two separate circuits: comparator U9 (34.7 to 37.7 °C, stored) and charger U2 (37.5 to 44.3 °C, not stored) | yes | S, C |
| Sensor open, shorted, wire off | first: open U10, shorted U9. Second: charger U2 stops for both | yes | S |
| Sensor lost its contact to the cell | **not detected in hardware.** Foam presses both sensors onto the cell; the program compares them (5 °C) | no | P |
| Charging on the wrist | the base of the head reaches under the whole pod: the pins cannot touch while 6 mm of plastic would have to be where the wrist is | yes, no electronics | C |
| Swapped cell wires | Q9 | yes | S |
| Short circuit | limiter, F1 on both sides; on the cell side the protection board (3 to 5 A) and a 0.5 A fuse in the red wire. D10 leads this current past R42, so that the protection board still sees the short | yes | S; fuse, D10 U |
| Contact lost | supply of the trips falls, latch clears in 6 ms | yes | S |
| Wet contacts | window check in the head before the start and 7 times a second while charging: 5.9 kOhm or less is always refused (5.4 at 0 or 70 °C) | yes | S, C |
| Heat at cell, board, contacts | cell see above, skin side 41 °C, board 50 °C (U7), pins of the head 57 °C | yes | S, C |
| Fault memory | second half of U8 in the band, second half of U2 in the head | yes | S |
| Band processor hangs | heartbeat: off after 0.5 to 2.4 s | yes | S, C |
| Head hangs | it has no processor. If its clock stops: off after 0.2 to 1.7 s | yes | S, C |
| Band and head lose each other | head: next check fails. Band: contact lost | yes | S |
| Defective head | band has its own fuse, surge part, diode, trips and charger limits (30 V input) | yes | C |
| Firmware missing | band never charges. The heat trips still cut the head | yes | S |

**A heat trip in the band also cuts the head.** The band pulls its contacts down (Q10, R37), the head takes that for "wet" and switches off within 0.3 s. So a dead switch Q7 no longer leaves the charger on (S).

## 3. What only the program does

- Longest charge 6 h (the charger itself stops after 10 h).
- Stop at 34 °C on the cell, before the hardware trips.
- Both sensors must agree within 5 °C. A sensor that lost its contact is found this way only.
- No charging while a pulse is seen. This is now the second line; the first is the shape of the head.
- Release of a stored fault: only after a confirmation in the app and when the band is cool.

The charger's readings must be wrong for 0.2 s in a row before the program believes them, because the head takes its voltage away for 1 ms, 7 times a second. The hardware trips do not wait.

[Program](../firmware/band/src/charge.c). Tests on a PC (P): [36 checks of the decisions](../firmware/tests/test_charge.c) and [16 cases with the real measuring thread on a made-up board](../firmware/tests/test_wired.c). It has never run on the board (U).

## 4. What if one part fails

| Part | Effect | What is left | Found? |
|---|---|---|---|
| Q7 shorted | charger always has power | trips cut the head; charger U2 with its own sensor | before every start |
| Q8 shorted | same | same | before every start |
| Latch half of U8 stuck on | a trip still opens Q7 through U10 (S); the head is told as well | all trips; no heartbeat | before every start |
| **U8 dead as a whole**, outputs stuck on | latch, fault memory and heartbeat gone. **Every trip still opens Q7 through U10** within 10 ms (S). Not stored: charging can start again when the cell is cool | trips through U10, charger U2 with its sensor, limiter | latch part before every start, memory part **hidden**: test A20 |
| C43 shorted, or the processor holds its release pin low | a trip is not stored and does not clear the latch. In prototype 3 the cell then went on charging in pulses, 9 mA on average (S). Now Q7 opens through U10: 0 mA (S) | U10, head, U2 | **hidden**, test A12 |
| U8 dead **and** U2 shorted (two faults) | trips again and again: 45 mA on average, 375 mA in peaks (S) | U11 through U10 | - |
| Short inside U8 from its trip input to 3.3 V | trip line held high: **no trip works**, not even through U10 | charger U2 with its own sensor, limiter, program | **hidden**, tests A10 to A12 |
| **U2 shorted from input to output**, or R25 too small | more than 60 mA would flow | U11 trips within about 1 ms, stored, head off | yes, locked |
| D3 or Q6 shorted: a way round U2 and Q7 | up to 0.16 A into the cell | U11 reports, the head cuts within 0.3 s. Voltage: only the protection board of the cell | yes, locked |
| U2 no longer stops at 4.2 V, current normal | cell rises above 4.2 V | protection board of the cell at 4.28 V, program at 4.3 V. **No third step** | by the program |
| U11 dead, R42 or D10 shorted | no second current limit; with U11 no heartbeat either | U2, program, processor watchdog | **hidden**, tests A14, A18 |
| R42 open | cell has no way to ground | trips, never charges | yes |
| U9 dead | no first cell trip and no skin trip | charger U2, U7, program | **hidden** |
| U10 dead | open sensor 1 not seen, no second way past U8 | first way through U8, program, charger U2 | **hidden**, tests A11, A20 |
| D2 shorted | contacts could carry cell voltage if U2 fails too | Q7, R4 | **hidden** |
| Q9 shorted | swapped wires not blocked | - | only matters when a cell is soldered |
| Q1 in the head shorted | 5 V always on the pins | limiter, wells around the pins, band trips Q7 | light stays green or 5 V without band: test at build |
| U1 in the head shorted | no limit | both fuses, 7 checks a second | **hidden**, test at build |
| Any chip of the head's logic | clock or window dead | no fresh answer: off | does not charge |
| Protection board of the cell missing | no last step | U2 | test each cell |
| **Cell damaged inside** | heat without any current | **nothing in the electronics** | buy well, no pressure, room to swell |

Hidden faults wait for a second fault. Test every trip once after building ([tests.md](tests.md), part A).

## 5. Limits that stay

1. A water film between about 6 and 10 kOhm may pass. It carries up to 0.8 mA at 5 V and eats the contacts slowly.
2. A fault that takes less than about 80 mA stays below every current limit. It makes up to 0.4 W, about +17 °C on a table (C). The heat trips must end it.
3. **Plain gold contacts are not good enough for sweat.** Wanted: rhodium-ruthenium. Gold only for dry tests.
4. In a room above about 28 °C the program will often stop the charge. That is on purpose.
5. With a cell below about 3.3 V the 1 ms checks may restart the charger's own 30 min and 10 h timers. The program stops after 30 min below 3.0 V and after 6 h (P).
6. The skin side trip can be as high as 43.1 °C (C). For hours on skin that is too warm: one more reason to charge off the wrist only.
7. The base of the head does not stop somebody who lifts a very loose band off the arm and pushes the head under it. With 3 mm of lift and some tilt the base must still sink 3.2 mm into the arm (C). Soft flesh can give way by that much. Rule: take the band off.
