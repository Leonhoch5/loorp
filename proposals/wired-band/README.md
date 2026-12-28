# loorp with magnetic charging contacts: trial design

**Trial only, 28 December 2026.** Nothing is built, nothing is measured, nothing is ordered. No production file is changed. Order files for bench prototypes without a battery: [order](order/README.md).
**This design is not shown to be safe for wearing.** The tests in [SAFETY.md](SAFETY.md) come first.

Marks: **D** data sheet or shop page, **C** calculated, **S** simulated, **A** assumed, **U** untested.

![Pod and charging head](images/pod_and_head.png)

| Wanted | File |
|---|---|
| Trial board | [KiCad board](board/loorp_wired_band.kicad_pcb), [the four layers](images/band_layers.png), [measured clearances](board/verify.txt) |
| Complete schematic | [band](board/loorp_wired_band_schematic.pdf), [charging head](head/loorp_charging_head_schematic.pdf), [simulation](sim.txt) |
| Mechanical drawings | [contacts, head, pod](case/contact_and_head_drawings.pdf), STEP files in `case/step`, [collision check](case/fit.txt) |
| Parts and cost | [band](bom_band.csv), [head](bom_head.csv), [whole cost](cost.txt) |
| Heat, efficiency, trip points, charges per year | [thermal.txt](thermal.txt) |
| Safety, failures, tests | [SAFETY.md](SAFETY.md) |
| Cells | [CELLS.md](CELLS.md) |
| **Order files, review, verdict** | [order/REVIEW.md](order/REVIEW.md), [order/README.md](order/README.md) |

## What came out

| Question | Answer |
|---|---|
| Does it fit on 36 x 22 mm? | **No.** 38 x 22 mm does. The first study was wrong here |
| Pod | 41.1 x 25.1 mm, 26.4 mm at the contacts, 9.45 mm thick (today 9.95) |
| Efficiency, USB to stored in the cell | **69 to 72 %** (C). Not 75 %: that left out diode, fuse, cable and electronics |
| Heat in the band | 65 mW on average, 140 mW in the hottest moment (C) |
| Charging time | 2.0 to 2.6 h (C). With a weak 4.75 V charger or old fuses 4 to 6 h |
| Charges per year | **46** with the careful 8 days per charge. The 21 belong to 17 days |
| Material per device, two built | **$70 with everything fitted by JLCPCB. The $50 target is missed by $20** |
| Two devices, delivered in Germany | about $239, between $203 and $275 (A) |

## The board

![Skin side](images/band_top.png)

- 38 x 22 mm, 4 layers, fully routed. KiCad's rule check: **0 errors, 0 open connections, board and schematic agree.** 105 warnings, nearly all parts that stand close together; every single one is listed in [order/WARNINGS.md](order/WARNINGS.md).
- All parts sit on the skin side, except the memory chip, which moved next to the motor and is soldered by hand.
- **Antenna:** no foreign copper in its field. Nearest magnet 5.5 mm, nearest contact 10.4 mm. The memory chip is now 1.8 mm away, and the motor touches the edge of the antenna area as it does today. **Must be measured and tuned again** (U).
- **Cell:** no parts and no bare pads under it. 150 covered vias lie there, so one layer of polyimide tape is needed. Room for a cell up to 22.0 x 20.5 mm, height 4.7 mm.
- **Assembly:** smallest gap between two parts 0.20 mm (bodies; JLCPCB recommends 0.3) and 0.14 mm (pads). JLCPCB fits everything except the memory chip, and the cheap assembly line can do that because all its parts are on one side.

## The contacts

- Two raised contacts in a pocket, 0.3 mm **below** the surface. The nose of the head has one well per contact, and its pins lie 0.5 mm inside. A flat coin reaches neither.
- Magnets behind closed plastic, about 4.9 N together, 2.9 to 3.7 N after the springs (C). Turned round, the head is pushed away.
- **Ordinary gold plating is not good enough.** In a maker's test 0.75 µm of gold on nickel was gone after 2.5 minutes at 5 V in salt water. Wanted: rhodium-ruthenium. Gold only for dry tests on the table.
- For that reason the 5 V must never meet a wet contact. The **charging head** checks this: a small board with a USB-C socket that gives 5 V only when a dry band answers.

## The head

![Head board](images/head_top.png)

22 x 13 mm, two layers, fully routed, 0 errors. Any USB-C cable fits. Its small program is **not written yet**; the rules are on its circuit plan.

## What I had to correct in the first study

1. Board size: 38 x 22 instead of 36 x 22 mm.
2. The first cut-off forgot its fault when the head was taken off or lost contact. Now it is off by default, every loss of contact switches it off, and only the processor can switch it on.
3. The first circuit had one part that could have put cell voltage on the contacts when it fails. Now two parts would have to fail.
4. "Hard gold" as the contact material, 75 % efficiency, 21 charges a year, $50 per device.

## Open

- **Firmware:** the locks, the comparison of the two cell sensors and the program of the head are rules on paper. Until they exist the band does not charge at all (it is off by default).
- **Cell:** no cell is chosen. See [CELLS.md](CELLS.md).
- Price and delivery of rhodium-ruthenium contacts.
- The comparator while its supply rises. The packages of U8 and U9 were compared with TI's drawings on 28 December 2026 and fit.

Rebuild: `src/rebuild.sh` (board), `src/go_head.sh` (head), `case/wired_case.py`, `case/drawings.py`, `thermal.py`, `cost.py`, `sim.py`.

## Sources

[BQ21040](https://www.ti.com/lit/ds/symlink/bq21040.pdf), [TMP302](https://www.ti.com/lit/ds/symlink/tmp302.pdf), [SN74HCS74](https://www.ti.com/lit/gpn/sn74hcs74), [contact test of Umicore](https://mds.umicore.com/storage/ep/jot-ist-03-2021-long-lasting-mobile-devices-thanks-to-rhodium-en-20210901.pdf), [contacts from 5 sets](https://www.johotypro.com/product/magnetic-pogo-pin-connector/), [magnet 4 x 2](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-4mm-2mm_S-04-02-N), [customs rules](https://www.dhl.com/de-en/home/important-information/2026/new-customs-rules.html), price list of 27 December 2026.
