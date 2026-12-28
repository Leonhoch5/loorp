# Review before ordering, 28 December 2026

Marks: **D** data sheet or shop page, **C** calculated or checked by computer, **S** simulated, **A** assumed, **U** untested. Nothing here was measured on hardware.

## Verdict

| Board | For what | Verdict |
|---|---|---|
| **Band board** | bench tests without a battery | **READY FOR MANUFACTURING REVIEW** |
| **Charging head** | bench tests without a battery | **READY FOR MANUFACTURING REVIEW** |
| Both | charging a cell, wearing | **NOT READY: BLOCKING ISSUES REMAIN** (list below) |

"Manufacturing review" means: JLCPCB's preview and its engineers' questions come next. The part directions there are the biggest open risk.

## What was wrong and is fixed now

1. **A broken or torn-off cell bead was found by firmware only.** Now the unused half of U8 and one diode (D8) switch the charger off without the processor. Simulated: 0.3 ms. No extra part fee. [Worst cases](../bead_cutoff.txt).
2. **C15 stood 0.02 mm from the motion sensor**, C23, TH3/D7 and U3/Q6 were tight too. KiCad only calls this "courtyard". Moved: no two part bodies are closer than 0.13 mm now. Today's production board has the same fault (C15, and D2/D4 touch): not changed there.
3. **Light sensor:** BPW34S-Z, the part the footprint was drawn for, instead of a part whose drawing could not be read.
4. Marks for pin 1 of U6 and U8 were partly cut off: extra dots. "K" printed at the cathodes of PD1 and PD2.
5. A rule for the head's program could not work: 0.4 mA over 1 ohm is less than one step of its converter. The head finds a missing band with its test every 2 s instead.

## Checks

| | Band | Charging head |
|---|---|---|
| Size, layers | 38 x 22 mm, 4 layers, 0.8 mm | 22 x 13 mm, 2 layers, 1.0 mm |
| ERC | 0 errors, 9 warnings | 0 errors, 1 warning |
| DRC | 0 errors, 0 open, board = schematic, 103 warnings | 0 errors, 0 open, board = schematic, 11 warnings |
| Files read back without KiCad | 352 pads, 86 nets: no open, no short | 59 pads, 15 nets: no open, no short |
| Parts fitted by JLCPCB | 107, one side | 20, one side |
| Pod with parts, cell, motor, contacts | 0 collisions (C) | 0 collisions (C) |

[Result of the read-back](gerber_check.txt). The reader was also tried with a wrong net list: it complains.

### Every warning

| Warning | Number | Meaning |
|---|---|---|
| Symbol 2N7002 differs from the library | 6 + 1 | drawing only, same pins. Accepted |
| Bidirectional pin on a supply | 3 | U1 pin 6 feeds the light amplifier on purpose; pins 3 and 7 of the memory chip are tied to 3.3 V on purpose. Accepted |
| Courtyards overlap | 94 + 7 | parts stand closer than KiCad's comfortable distance. Measured: bodies 0.13 mm or more, pads 0.14 mm or more. Hard to repair by hand, and JLCPCB may ask |
| Thermal relief with one spoke | 7 + 4 | each of these ground pads also has its own track to a via. Accepted |
| Narrow copper 0.05 mm | 2 | a notch beside a 0.25 mm track at C11. The track carries the current. Accepted |

KiCad's checks for printing over copper and for footprints that differ from the library are switched off in this project, as on today's board.

### Pins and cases compared with the makers' data sheets

U2 BQ21040, U7 TMP302A (50 °C with both pins at ground), U8 SN74HCS74 BQA, U9 LM393B DDF: pin lists and pads agree (D). All other parts: case name in JLCPCB's catalogue agrees with the footprint (D). **Not compared drawing by drawing:** transistors, diodes, crystals, USB socket, motion sensor.

## Charging safety, point by point

| Point | State |
|---|---|
| Off by default | hardware (S) |
| Independent cut-off | hardware: three trips plus the charger's own thermistor (S, C) |
| Two cell thermistors | hardware |
| Thermistor open or shorted | hardware for both cell sensors, **new** for the open bead (S). TH3 on the board open: not noticed |
| Contact lost | hardware, latch clears (S) |
| Heat fault stays locked | hardware until the processor arms again; the memory of the fault is **firmware, not written** |
| Processor hangs | trips go on working; charging ends by the charger's own rules |
| Plus and minus swapped at the contacts | hardware (S) |
| Plus and minus swapped at the **cell wires** | **no protection** |
| Wet contacts | only the head's program, **not written** |
| Overcurrent | charger 58 mA, fuses trip at 0.5 A. **Between 0.1 and 0.5 A only the head's program protects** |
| Head stuck on | band guards itself; contacts can corrode; see the line above |
| Time limit | the charger has 10 h. With a very empty cell its 30 minute limit may start again at each test of the head (A, U): a rule for 5 h in both programs, not written |

## Blocking issues before a cell is charged

1. The charging program of the band and the program of the head do not exist.
2. No cell is chosen: size, thermistor and papers are open.
3. A fault that draws 0.1 to 0.5 A is stopped by software only.
4. The contacts need rhodium-ruthenium instead of gold before they may get wet.
5. None of the tests A and B in [SAFETY.md](../SAFETY.md) is done.

Before wearing: also tests C and D there. No statement about safe wearing can be made now.

## Cost

| For two devices | |
|---|---|
| Band board, JLCPCB | $69.95 |
| Charging head, JLCPCB | $23.87 |
| **Together, before shipping and tax** | **about $94** |
| Two complete devices delivered in Germany | about $239, between $203 and $275 (A) |

$43 of the $94 are fees for 14 kinds of special parts ($3.07 each). For none of them does the catalogue hold a fee-free part that does the same job: charger with thermistor input, 50 °C switch, latch, comparator in this size, thermistor, fuse, crystal, light sensor, infrared LED, processors, motion sensor, USB-C.
- Leaving out LED5 (infrared) saves $3.13 and costs blood oxygen.
- Both boards in one file would save the second set-up, but JLCPCB charges extra for different designs, the amount is unknown, and it can delay the order. Not done.
- No safety part was removed.

## Stock and time

Catalogue of 27 December: every part is there. Scarcest: BPW34S-Z 1,355, MMA8452Q 2,326 (no longer made), BQ21040 2,627, ATtiny202 3,756. The cart shows today's numbers.
Time (JLCPCB's pages): 4-layer board 2 to 5 days, simple assembly 1 to 3 days, then shipping. About 3 to 8 days until it leaves the factory.

## Special parts ($3.07 each)

Band: nRF52832, 32 MHz crystal, MMA8452Q, BPW34S-Z, infrared LED, fuse 0.2 A, BQ21040, TMP302A, thermistor 10k, LM393B, SN74HCS74. Head: USB-C socket, fuse 0.2 A, ATtiny202. Not available: none on 27 December.
