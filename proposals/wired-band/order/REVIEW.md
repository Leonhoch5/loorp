# Review before ordering, 28 December 2026

Marks: **D** data sheet or shop page, **C** calculated or checked by computer, **S** simulated, **A** assumed, **U** untested. Nothing here was measured on hardware.

## Verdict

| Board | For what | Verdict |
|---|---|---|
| **Band board** | bench tests without a battery | **READY AFTER JLCPCB PREVIEW CONFIRMATION** |
| **Charging head** | bench tests without a battery | **READY AFTER JLCPCB PREVIEW CONFIRMATION** |
| Both | charging a cell, wearing | **NOT READY: BLOCKING ISSUES** (list below) |

Why not simply "ready to upload": the direction of LED5 has no proof, JLCPCB's library can have changed since the public copies were made, and 16 pairs of parts stand closer than JLCPCB recommends. Only the preview and JLCPCB's engineers can settle that.

## Changes against commit 1373a1b

| Change | Why | Kind |
|---|---|---|
| Angles in the band's CPL: **D2, PD1, PD2, U5, U7** (and Y2, no effect) | the old ones were guesses. D2 would have been backwards: no charging. PD1 and PD2: no pulse signal. U5 and U7: no motion sensor, no board heat cut-off | order file |
| J1 in the head's CPL moved by 1.25 mm | JLCPCB counts from another middle point | order file |
| C12, C15, C23, D3, R5, R8 moved by 0.03 to 0.09 mm, tracks follow | bodies stood 0.13 mm apart, now 0.20 mm | board |
| Text on the back in two lines | it was longer than the board, the warning would have been cut | board |

Circuit, parts list, sizes, contacts and safety limits: unchanged. The head's board is unchanged.

## Checks

| | Band | Charging head |
|---|---|---|
| ERC | 0 errors, 9 warnings | 0 errors, 1 warning |
| DRC | 0 errors, 0 open, board = schematic, 105 warnings | 0 errors, 0 open, board = schematic, 11 warnings |
| Gerber and drill read back without KiCad | 352 pads, 86 nets: no open, no short | 59 pads, 15 nets: no open, no short |
| Placement list read back with JLCPCB's part shapes | 37 parts pin by pin, 0 wrong; 69 without a direction; LED5 open | 6 parts, 0 wrong; 14 without a direction |
| Parts fitted | 107, one side | 20, one side |
| Pod with parts, cell, motor, contacts | 0 collisions (C) | 0 collisions (C) |

The placement check was also run on the old CPL. It finds D2, PD1, PD2, U5 and U7. Every warning: [WARNINGS.md](WARNINGS.md). Every direction: [ORIENTATION.md](ORIENTATION.md).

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
3. **A fault that draws 0.1 to 0.5 A is stopped by software only.** Critical. A test without a battery can show the gap, not close it. It needs a later hardware revision: a current limit of about 0.15 A in the head that works without the processor.
4. The contacts need rhodium-ruthenium instead of gold before they may get wet.
5. None of the tests A and B in [SAFETY.md](../SAFETY.md) is done.

**For a later hardware revision:** the current limit above, protection against swapped cell wires, a heat fault that stays locked without the processor, more distance between Q1 to Q4 and around U5.

Before wearing: also tests C and D there. No statement about safe wearing can be made now.

## What it costs, two of each (two sets)

All sums are estimates from price lists. The order page decides.

| | jlc.com (嘉立创), delivery in China | jlcpcb.com |
|---|---|---|
| Fabrication, both boards | ¥35 to 250 (sources differ a lot) | $4.00 |
| Assembly set-up | ¥100 | $16.36 + stencils $3.06 |
| Placing | about ¥8 | about $1.20 |
| Fees for 14 kinds of special parts | ¥280 | $42.98 |
| Parts, both boards | about ¥181, with spare pieces | $26.22, spare pieces not included |
| Shipping to Shanghai | advertised as free with boards; not checked in a cart | **delivery to mainland China not confirmed** |
| Taxes | in the price, no import | not known |
| **Together** | **about ¥605 to 820 = $90 to 122** (6.69 ¥ per $) | **$93.82 before shipping and tax** |

Can make jlc.com dearer: many small holes (band about 290,000 per m², the surcharge starts at 150,000), boards under 3 cm, lead-free surface, and any of the 14 "preferred" kinds that the Chinese shop counts as special (¥20 each).

**Cheapest sensible order: jlc.com, two order lines at the same time, Economic assembly, 2 of 5 boards fitted, everything optional off.**

Looked at and not done:
- **Cheaper parts.** The catalogue holds no fee-free part that does the same job in the same size for: charger with thermistor input, 50 °C switch, latch, comparator, thermistor, fuse, crystal, light sensor, infrared LED, both processors, motion sensor, USB-C.
- **Leaving out LED5** saves about $3 or ¥20 and costs blood oxygen.
- **Both boards in one file** saves one set-up but costs an extra fee for different designs, and the band is 0.8 mm with 4 layers, the head 1.0 mm with 2: not possible without a new design.
- No protection part was removed.

## Time

| Step | From the makers' pages |
|---|---|
| Band board, 4 layers | 2 to 5 days; the Chinese shop adds about 1 day for assembled samples now |
| Assembly, Economic | 1 to 3 days |
| Questions, preview | 0 to 1 day |
| Shipping inside China | not promised on a page I could read; the cart shows it |

Production alone is 3 to 9 days. An order on 29 December would leave the factory between about 1 and 7 January, then comes shipping; 1 to 3 January is a holiday. **Arrival before about 4 January is unlikely, and nobody has promised a date.** Give an address where someone can take or send on the parcel.

## Not verified

1. The order forms themselves: no account, nothing uploaded. No JLCPCB preview was seen.
2. Whether a foreign passport is enough to register at jlc.com, and whether a foreign card works there.
3. Stock in the Chinese shop. JLCPCB catalogue of 27 December: every part there; scarcest BPW34S-Z 1,355, MMA8452Q 2,326 (no longer made), BQ21040 2,627, ATtiny202 3,756.
4. LED5's direction.
5. Soldering, radio range, current use, heat: nothing measured.

## Special parts

Band: nRF52832, 32 MHz crystal, MMA8452Q, BPW34S-Z, infrared LED, fuse 0.2 A, BQ21040, TMP302A, thermistor 10k, LM393B, SN74HCS74. Head: USB-C socket, fuse 0.2 A, ATtiny202.
