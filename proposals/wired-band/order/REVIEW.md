# Review, prototype 2, 28 December 2026

Marks: **D** data sheet or shop page, **C** calculated, **S** simulated, **P** program test on a PC, **A** assumed, **U** untested. No number here was measured on hardware.

## Verdict

| | Verdict |
|---|---|
| **Band board** | **READY FOR WEARABLE PROTOTYPE MANUFACTURING** |
| **Charging head board** | **READY FOR WEARABLE PROTOTYPE MANUFACTURING** |
| **Complete device** | **DESIGNED FOR WEARABLE USE, VALIDATION PENDING** |

The first two mean: circuit, layout and files are complete, and every check that is possible without hardware has passed. The last step before paying is your look at the preview of the shop. Nobody has built this. A first build can still show faults.

## Blockers found, and what was done

| Blocker | Solution on the boards | Evidence |
|---|---|---|
| Fault of 0.1 to 0.5 A stopped by a program only | limiter TPS25200 in the head, 80 to 164 mA | S, C |
| Wet contacts checked by a program only | window comparator, 7 times a second | S, C |
| Head needed a program that did not exist | processor removed. Clock, window, latches in hardware | S |
| Nothing noticed a hanging processor | heartbeat in the band (U10, D9), store C12 in the head | S, C |
| Heat fault not stored in hardware | second half of U8 | S |
| One dead switch kept the charger on | band reports a fault over the contacts, head cuts too | S |
| Swapped cell wires | Q9 | S |
| Contact temperature unknown | thermistor between the pins of the head, 57 °C | C |
| No cell with a proven thermistor | two beads on any documented cell, room for 23.0 x 20.5 x 4.3 mm | C |
| Charging program missing | written, 35 cases pass, builds | P |
| Contacts open while worn | cover held by the magnets | C |
| **Plus and minus of the head did not match the pod** | pads exchanged, checked by a script | C |
| Direction of LED5 not provable | same light from another maker, shape proven | D |

## Checks

| | Band | Charging head |
|---|---|---|
| ERC | 0 errors, 10 warnings | 0 errors, 1 warning |
| DRC | 0 errors, 0 open, board = schematic, 130 warnings | 0 errors, 0 open, board = schematic, 15 warnings |
| Files read back without KiCad | no open, no short | no open, no short |
| Same with copper 0.04 mm thinner on each side | still no open net | still no open net |
| Parts checked pin by pin against the shop's shapes | 42, 0 wrong. 77 have no direction | 16, 0 wrong. 41 have no direction |
| Parts fitted | 119, one side | 57, one side |
| Smallest gap between parts | 0.20 mm (13 pairs under the advised 0.3 mm) | 0.38 mm |
| Fault cases simulated | 41 for both together, all pass | |
| Pod, cell, motor, contacts, cover, head | 0 collisions, polarity matches | |

[WARNINGS.md](WARNINGS.md): 13 warnings of the band are a manufacturing concern (tight parts), the others are harmless. [ORIENTATION.md](ORIENTATION.md): every direction is proven.
The circuits were also read net by net from the exported net lists. That showed a missing filter capacitor (C38), added since.

## Parts and fees

| | Basic | Preferred | Extended |
|---|---|---|---|
| Band, 56 kinds | 30 | 15 | **11** |
| Head, 32 kinds | 22 | 5 | **5** |

Extended, band: nRF52832, 32 MHz crystal, MMA8452Q, BPW34S-Z, infrared LED, fuse 0.2 A, BQ21040, TMP302A, thermistor, LM393B, SN74HCS74.
Extended, head: USB-C socket, fuse 0.5 A, TPS25200, thermistor, SN74HCS74.
Changed parts were checked for data sheet, pins, case, ratings and stock: B16WS (D2, leaks less), BAT54SW, BAT54AW, LM393, TPS25200, E6C0603IRAC1UDA, fuse 0.5 A. Scarcest on 27 December: BPW34S-Z 1,355, infrared LED 2,082, MMA8452Q 2,326 (no longer made), BQ21040 2,627.

## Cost

From price lists and fee tables, **not from a cart**. 6.69 yuan per dollar.

| Boards for two sets | jlc.com, delivery in China | jlcpcb.com |
|---|---|---|
| Making the boards | ¥35 to 250 | $4.00 |
| Assembly set-up | ¥100 | $19.42 with stencils |
| Placing | ¥10 | $1.61 |
| Fees for special parts, 16 | ¥320 | $49.12 |
| Parts | ¥191 | $27.29 |
| Shipping to Shanghai | advertised as free | not confirmed |
| Tax | in the price | unknown |
| **Together** | **¥656 to 871 = $98 to 130** | **$101 before shipping and tax** |

About ¥50 more than the last version: that is the price of the protections. Can be more: small-board fee, many small holes (about 300,000 per m²; the surcharge starts at 150,000), lead-free surface, and "preferred" parts that the Chinese shop may count as special (¥20 each).

| Two complete devices | |
|---|---|
| Boards, jlc.com | $98 to 130 |
| 5 cells (smallest order), 4 beads, 2 memory chips | about $32 (A) |
| Motors, pins, magnets, printing, glue, straps, cables | about $30 (A) |
| Small shipments in China | about $5 (A) |
| **Together** | **about $165 to 200** |
| Not in there | programmer about $12; contacts with rhodium-ruthenium $60 to 150 once |

## Time to Shanghai

| Step | |
|---|---|
| 4-layer boards | 2 to 5 days (D) |
| Economic assembly | 1 to 3 days (D), about 1 day more now for assembled samples in China |
| Shipping in China | no promise found |

Leaves the factory about 3 to 9 days after payment. 1 to 3 January is a holiday. **Arrival before about 4 January is unlikely.** Only the cart shows a date.
The cell is the other clock: neither maker states a delivery time.

## Not verified

1. The preview, the price and the date in the shop. Whether jlc.com accepts a foreign passport and card.
2. The cell: price, delivery, thickness tolerance, test reports.
3. A source for sweat-proof contact plating.
4. Everything that needs hardware: pulse while moving, radio in the closed pod, current use, heat, sweat, all trips. [TESTS.md](../TESTS.md).
5. The simulation uses simple models. It shows logic and timing, not that the hardware is safe.
6. Hidden single faults (SAFETY.md, part 4) are found only by the tests after building.
