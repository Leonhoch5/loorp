# Charging and wearing safety, prototype 2

**Nothing here has been measured on hardware.** S = simulated ([sim_wear.txt](sim_wear.txt)), C = calculated from data sheet limits ([limits.txt](limits.txt)), P = tested program on a PC, U = untested.

## 1. How the current flows

```
USB-C > fuse F1 0.5 A > limiter U1 0.13 A, cuts above 7.6 V > switch Q1 > pin | contact > fuse F1 0.2 A > diode D2 > switch Q7 > charger U2 > Q9 > fuse in the wire > cell
                                                        ^                                                  ^                                   ^
              head, no processor: window check 7 x a second,                      band: latch, only while the processor gives a heartbeat     blocks a swapped cell
              clock, memory for overload and hot pins                             band: memory for every heat fault
```

Both ends must agree, and both can cut alone. **Default is off** on both sides.

## 2. What was asked, and what does it now

| Wanted | Solution | Works without a program | Evidence |
|---|---|---|---|
| Off by default | Q7 needs a set latch, Q1 needs a fresh "dry band" answer | yes | S |
| Independent overcurrent protection | U1 in the head: 80 to 164 mA. Overload for 5 to 12 ms: off and locked, or the next check finds the short | yes | S, C |
| Cell temperature | two beads on the cell: comparator U9 (34.7 to 37.7 °C) and charger U2 (37.5 to 44.3 °C) | yes | S, C |
| Bead open, shorted, disconnected | open: U10. Shorted: U9. Second bead: charger U2 stops for both | yes | S |
| Swapped cell wires | Q9 | yes | S |
| Short circuit | limiter, F1 on both sides; on the cell side the protection board (3 to 5 A) and a 0.5 A fuse in the red wire | yes | S; fuse U |
| Contact lost | supply of the trips falls, latch clears in 6 ms | yes | S |
| Wet contacts | window check in the head before the start and 7 times a second while charging: 5.9 kOhm or less is always refused | yes | S, C |
| Heat at cell, board, contacts | cell see above, skin side 41 °C, board 50 °C (U7), pins of the head 57 °C | yes | S, C |
| Fault memory | second half of U8 in the band, second half of U2 in the head | yes | S |
| Band processor hangs | heartbeat: off after 0.5 to 2.4 s | yes | S, C |
| Head hangs | it has no processor. If its clock stops: off after 0.2 to 1.7 s | yes | S, C |
| Band and head lose each other | head: next check fails. Band: contact lost | yes | S |
| Defective head | band has its own fuse, surge part, diode, trips and charger limits (30 V input) | yes | C |
| Firmware missing | band never charges. The heat trips still cut the head | yes | S |

**A heat trip in the band also cuts the head.** The band pulls its contacts down (Q10, R37), the head takes that for "wet" and switches off within 0.3 s. So a dead switch Q7 no longer leaves the charger on (S).

## 3. What only the program does

- Longest charge 5 h (the charger itself stops after 10 h).
- Stop at 34 °C on the cell, before the hardware trips.
- Both beads must agree within 5 °C. A bead that hangs in the air is found this way only.
- **No charging while a pulse is seen.** The hardware cannot forbid charging on the wrist. Rule for the user: take it off.
- Release of a stored fault: only after a confirmation in the app and when the band is cool.

[Program](firmware/charge.c), [its test](firmware/test_charge.c): 35 cases pass on a PC (P). It has never run on the board (U).

## 4. What if one part fails

| Part | Effect | What is left | Found? |
|---|---|---|---|
| Q7 shorted | charger always has power | trips cut the head; charger U2 with its own bead | before every start |
| Q8 or latch half of U8 stuck on | same | same | before every start |
| **U8 dead as a whole** | latch and fault memory gone | charger U2 with its bead, limiter, program | **hidden**, medium |
| U2 shorted from input to output | cell sees up to 4.7 V | protection board of the cell at 4.28 V, trips, program at 4.3 V | by the program |
| U9 dead | no cell and skin trip | charger U2, U7, program | **hidden** |
| U10 dead | no heartbeat, open bead not seen | program, charger U2 | **hidden** |
| D2 shorted | contacts could carry cell voltage if U2 fails too | Q7, R4 | **hidden** |
| Q9 shorted | swapped wires not blocked | - | only matters when a cell is soldered |
| Q1 in the head shorted | 5 V always on the pins | limiter, wells around the pins, band trips Q7 | light stays green or 5 V without band: test at build |
| U1 in the head shorted | no limit | both fuses, 7 checks a second | **hidden**, test at build |
| Any chip of the head's logic | clock or window dead | no fresh answer: off | does not charge |
| Protection board of the cell missing | no last step | U2 | test each cell |
| **Cell damaged inside** | heat without any current | **nothing in the electronics** | buy well, no pressure, room to swell |

Hidden faults wait for a second fault. Test every trip once after building ([TESTS.md](TESTS.md), part A).

## 5. Limits that stay

1. A water film between about 6 and 10 kOhm may pass. It carries up to 0.8 mA at 5 V and eats the contacts slowly.
2. A fault that takes less than about 80 mA stays below every current limit. It makes up to 0.4 W, about +17 °C on a table (C). The heat trips must end it.
3. **Plain gold contacts are not good enough for sweat.** Wanted: rhodium-ruthenium. Gold only for dry tests.
4. In a room above about 28 °C the program will often stop the charge. That is on purpose.
5. With a cell below about 3.3 V the 1 ms checks may restart the charger's own 30 min and 10 h timers. The program stops after 30 min below 3.0 V and after 5 h (P).
6. The skin side trip can be as high as 43.1 °C (C). For hours on skin that is too warm: one more reason to charge off the wrist only.
