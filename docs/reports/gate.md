# Engineering gate, prototype 3.1

29 December 2026. Starting point: prototype 3, commit `9da71be`. Older versions stay in git under their commits ([CHANGELOG.md](../../CHANGELOG.md)).
The full background (cell, contacts, failure table, cost) is in [AUDIT.md](audit.md). This page holds the last gate before an order.

Evidence: **N** read from the exported net lists, **G** read back from the exported files or the CAD, **C** calculated, **S** simulated, **D** data sheet or shop page. **Nothing here is measured on hardware.** A clean ERC and DRC shows that drawing and board agree. It does not prove electrical safety.

## 1. Verdicts

| | Verdict | Why, or what is missing |
|---|---|---|
| **Band board, manufacturing** | **READY TO ORDER, with risk noted** | 0 errors, files read back. 20 part pairs are closer than the shop recommends, none breaks a limit |
| **Charging head board, manufacturing** | **READY TO ORDER, with risk noted** | same, 3 pairs |
| **Electrical validation** | **NOT DONE** | needs built boards: [TESTS.md](../tests.md), part A |
| **Battery selection** | **NOT READY** | no cell found with a final data sheet, thickness tolerance and test reports |
| **Charging safety** | **NOT VERIFIED** | the protection exists in drawings and simulation only |
| **Mechanical wearable design** | **FITS IN CAD, NOT VERIFIED** | nothing printed, nothing worn |
| **Safe to wear** | **NO** | needs parts A to D and contacts with a proven plating |

## 2. What changed since prototype 3

| Change | Why | Size |
|---|---|---|
| Free half of U10 now switches the charger off directly, new R47 | one dead chip (U8) could silence every trip | 1 resistor |
| Copper pulled back from the edge to 0.30 mm on **both** boards, Q6 moved away from the round corner | the shop asks for more than 0.3 mm from the edge; copper stood at 0.23, Q6 at 0.10 | layout only |
| C42, R39, U3 moved by 0.1 to 0.5 mm | room at U8 and Q6 | layout only |
| Recess of 1.3 mm under the strap bars, rounded bar edges | a nylon strap had no room between bar and arm | pod shell |
| L symbol raised 0.3 mm on the lid | branding. No wall thinner, no board change | pod shell |
| Skin plate: collar 0.05 lower, pocket over U6, gap for thermal paste at the heat bridge | three places stood too close to the parts | skin plate |

The circuit of the head is unchanged. Its copper changed, so **its order files are new too**. Both boards carry the mark 3.1.

## 3. The close part pairs

Prototype 3 had 24 pairs below JLCPCB's table, now there are 23 (20 on the band, 3 on the head). Every pair with its exact pads, nets and distances: [order/WARNINGS.md](../../hardware/checks/warnings.md), section "Spacing between parts".

| | Value | Kind | We have |
|---|---|---|---|
| Pads of different nets | 0.15 mm | **hard limit** ([capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)) | 0.18 mm or more between parts, 0.24 in the 23 pairs |
| Pad to track | 0.10 mm | **hard limit** (same page) | 0.127 mm |
| Part to a leadless chip | 1.0 mm | recommendation ([table](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components)) | 0.32 to 0.98 mm, 22 pairs |
| Chip part to SOIC | 0.4 mm | recommendation | 0.38 mm, R21 / U3 on the head |
| Copper and parts to the edge | above 0.3 mm | advice ([FAQ](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2)) | copper 0.29 to 0.30 read back (accuracy 0.02), bodies 0.35. USB socket on purpose at the edge |
| Parts 2.5 mm from the edge, medium density | | terms of the assembly service ([page](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service)) | **not met.** The shop may ask, or refuse |

| Part of the circuit | Pairs | Closest | Class |
|---|---|---|---|
| **Protection**: latch and fault memory U8, band | 8 | R39 / U8, 0.61 mm | 4 acceptable with risk, 4 acceptable |
| **Protection**: latch U2 and wet check U3, head | 2 | C9 / U2, 0.47 mm | 1 with risk, 1 acceptable |
| Limiter U1 of the head | 1 | C2 / U1, 0.75 mm | with risk |
| Motion sensor U5 | 8 | C15 / U5, 0.32 mm | 6 with risk, 2 acceptable |
| Processor U1 | 4 | C13 / U1, 0.70 mm | 1 with risk, 3 acceptable |
| Charger U2, cell path | **0** | | |
| **Requiring correction** | **0** | | |

"With risk": a solder bridge is unlikely, but the joint is hard to see and to repair. A bridge at U8 could hide a trip. That is one more reason to test every trip on every board (A10 to A20). The shop's measuring rule is a picture that I could not read; I measured body to body.

## 4. U8, the chip that everything depended on

U8 holds two memories: the charge latch and the stored fault (N).

| Question | Prototype 3 | Prototype 3.1 |
|---|---|---|
| What needs U8? | **every** hardware trip: cell heat, skin heat, board heat, open sensor, too much current, heartbeat | the storing of a fault, the cut through the head, the heartbeat |
| U8 without power | outputs float, R23 holds the switch open: no charge (S) | same |
| Output stuck low | no charge (S) | same |
| **Output stuck high** | **a hot cell still got 29 mA (S)** | **0 mA from 10 ms after the trip (S)** |
| Can one failed U8 leave the charger on? | yes, hidden | not when a sensor trips. One case left, see below |
| **Release line of the memory stuck low** (C43 shorted, processor pin stuck) | **the fault was not stored: head cuts, tries again, without end. 9 mA on average into a hot cell (S)** | **0 mA (S)** |
| Trip while both U8 and charger U2 are dead | nothing in the band | the trip works again and again: 45 mA on average, 375 mA in short peaks (S) |

The release line was found while writing test A20. The simulation had missed it, because its model of U8 was wrong when both inputs are low at once. The model is corrected; all 64 cases pass.

**The new way:** trip line > second half of U10 > gate of Q8 > Q7 opens. No program, no clock, no memory in between. R47 lets U10 win against a U8 that is stuck high.

**What stays open:**
1. With U8 dead the fault is **not stored**. When the cell has cooled, charging can start again.
2. With U8 dead the head is not told, and a hanging processor is not noticed.
3. A short **inside** U8 from its trip input (pin 10) to 3.3 V would hold the trip line high and silence both ways. Tests A10 to A12 find it, nothing else does. The charger's own sensor still works.
4. U10 now carries two jobs: open sensor and the second way. If it dies, the first way through U8 is still there.

The program checks before every start that the charger is really off, and locks if not (tested on a PC only). It is not counted as protection here.

## 5. Band and head as one device

From the two exported net lists: [board/pair_check.txt](../../hardware/checks/pair_check.txt), 19 checks, all pass (N, C). From the CAD: [case/mechanics.txt](../../case/mechanics.txt), part 5 (G).

| Checked | Result |
|---|---|
| Pins and polarity | plus on plus, minus on minus: in the net lists, in the position on the boards and in the pod |
| Alignment | pins and contacts on the same axis. Pins pushed in 0.40 of 1.0 mm; with 0.25 mm of printing error 0.15 to 0.65 |
| Turned round | magnets push it away; D2 blocks |
| Presence | band shows 2.36 to 2.41 kOhm, the head surely accepts 1.94 to 6.51 |
| No band, coin, short | refused |
| Wet | film below 5.4 kOhm refused, above 10.7 not noticed (0 to 70 °C, worst parts) |
| Fault, band to head | band goes to 0.70 to 0.72 kOhm, the head surely refuses below 1.67. Off within 0.3 s (S) |
| Shutdown | band and head can each cut alone; both need a fresh "yes" to stay on |

Only two contacts exist, so supply, presence and faults share them. If a contact breaks, both sides switch off.

## 6. Mechanics

All from the CAD and the finished board file ([case/mechanics.txt](../../case/mechanics.txt), [case/fit.txt](../../case/fit.txt)): 0 collisions.

| | Result (mm) | Judgement |
|---|---|---|
| Board to wall | 0.25 all round | tight: board cut 0.2, resin 0.1 to 0.2. One edge may need a file |
| Parts to skin plate | 0.14 at the closest | tight, print and look before closing |
| Cell, largest 23.0 x 20.5 x 4.3 | lid 1.2, walls 1.0, motor 0.7, board 0.15 | room for swelling and foam. **Measure every cell** |
| Cell wires and fuse | 3.7 long, full width | enough on paper |
| Lamps and light sensors | centred in their windows, black walls between | light leak of 0.08 needs black silicone |
| Skin contact | plate stands 0 out of the pod | the strap must press it on. Not known on a real wrist |
| Motion sensor | in the middle third, Z axis into the arm | the program uses the length of the vector, no axis is mixed up |
| Antenna | magnet 5.7, cell 8.9, contact 10.8, **motor 0.2** away | costs range, tune in the closed pod (D5) |
| Strap bars | 2.2 x 6.5, 17 MPa at 50 N | factor 2 or more for tough resin, before aging. Test C5 |
| Contacts | 0.3 below the surface, cover on when worn | plating open. **Gold does not survive sweat** |
| Assembly | plate comes off as long as only tested | after gluing, the cell is reached only by cutting the silicone seam. Test pads lie under the motor: load the program first |

**Is "no charging while worn" credible?** On paper, yes. The base of the head is 6.1 mm thick and must lie where the arm is before the pins touch. A snug band: it would have to sink 6.2 mm into the arm. A band lifted by 3 mm and tilted: still 3.2 mm. **Flesh can give way by that much**, so a loose band and a hard push are not excluded. That is what test C7 is for: five wrists, snug and one hole looser. The pulse check in the program is a second step, not a protection. The rule stays: take it off to charge.

## 7. Files

| Check | Band | Head |
|---|---|---|
| ERC errors | 0 (10 warnings) | 0 (1 warning) |
| DRC errors, open nets, differences to the schematic | 0, 0, 0 (144 warnings) | 0, 0, 0 (15 warnings) |
| Exported files against the net list | no open, no short | no open, no short |
| Same with copper 0.04 mm thinner per side | no open, no short | no open, no short |
| Copper, mask, paste, outline against the board file | same shapes ([geometry_check.txt](../../hardware/checks/geometry_check.txt)) | same shapes |
| Outline, thickness | 42 x 22 mm, 1.0 mm (was 0.8, see [CHANGELOG.md](../../CHANGELOG.md)) | 26 x 21 mm, 1.0 mm |
| Parts in BOM and CPL | 130 in 60 kinds | 57 in 32 kinds |
| Direction, pin by pin against the shop's shapes | 44 parts, 0 wrong | 16 parts, 0 wrong |
| Substitutes | none | none |

Stock comes from the price list of 27 December. Scarcest: BPW34S-Z 1,355, infrared LED 2,082, MMA8452Q 2,326, BQ21040 2,627, all far above the 2 to 4 pieces needed. **Not checked today:** live stock, the shop's own preview, the cart. The upload page shows all three.

| Order file | |
|---|---|
| Band | `order/wired_band/loorp_wired_band_gerbers.zip`, `_BOM.csv`, `_CPL.csv` |
| Head | `order/charging_head/loorp_charging_head_gerbers.zip`, `_BOM.csv`, `_CPL.csv` |

Repeat everything: `src/rebuild.sh`, `src/rebuild_head.sh`, `src/export_all.sh`, `src/all_checks.sh`, `case/wired_case.py`, `case/check_mechanics.py`, `sim_wear.py`.

## 8. What only hardware can answer

1. **A10 to A20:** does every trip work, with and without U8.
2. **A16, A18:** real charge current, real second limit.
3. **B1, B4, B5:** the real cell, its papers, its heat, also under a blanket.
4. **C3, C5, C7:** sweat with voltage on the contacts, strap at 50 N, head on a worn band.
5. **D1 to D7:** skin temperature, materials, pulse while moving, radio on the wrist, one week of wear.
