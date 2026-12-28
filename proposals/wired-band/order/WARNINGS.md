# Every warning of the checks

KiCad 10, 28 December 2026. Classes: Harmless and justified, Manufacturing concern, Electrical concern, Mechanical concern, Requires correction. Made by `src/warning_list.py` from the reports. Gaps are measured between the part bodies in the drawings; real parts vary by about 0.1 mm.

## Summary

| Board | Message | Number | Class |
|---|---|---|---|
| Band | Courtyards overlap | 79 | Harmless and justified |
| Band | Courtyards overlap | 16 | Manufacturing concern |
| Band | Narrow copper | 2 | Harmless and justified |
| Band | Ground pad with one spoke | 8 | Harmless and justified |
| Head | Courtyards overlap | 7 | Harmless and justified |
| Head | Ground pad with one spoke | 4 | Harmless and justified |
| Band | Two-way pin on a supply | 3 | Harmless and justified |
| Band | Symbol differs from the library | 6 | Harmless and justified |
| Head | Symbol differs from the library | 1 | Harmless and justified |

## Band: courtyards overlap

JLCPCB recommends 0.3 mm between bodies. Below that: Manufacturing concern.

| Parts | Body gap | Class |
|---|---|---|
| C23 / U5 | 0.20 mm | Manufacturing concern |
| Q1 / Q2 | 0.20 mm | Manufacturing concern |
| Q2 / Q3 | 0.20 mm | Manufacturing concern |
| Q3 / Q4 | 0.20 mm | Manufacturing concern |
| Q7 / R22 | 0.20 mm | Manufacturing concern |
| D8 / R24 | 0.21 mm | Manufacturing concern |
| D7 / TH3 | 0.22 mm | Manufacturing concern |
| C15 / U5 | 0.22 mm | Manufacturing concern |
| Q7 / R26 | 0.23 mm | Manufacturing concern |
| D6 / R8 | 0.25 mm | Manufacturing concern |
| Q6 / U3 | 0.26 mm | Manufacturing concern |
| R5 / R6 | 0.26 mm | Manufacturing concern |
| C12 / C15 | 0.28 mm | Manufacturing concern |
| C26 / R13 | 0.28 mm | Manufacturing concern |
| C26 / R20 | 0.28 mm | Manufacturing concern |
| D3 / R5 | 0.28 mm | Manufacturing concern |
| C1 / D3 | 0.30 mm | Harmless and justified |
| C18 / C19 | 0.32 mm | Harmless and justified |
| D6 / TH3 | 0.33 mm | Harmless and justified |
| C7 / R6 | 0.33 mm | Harmless and justified |
| C22 / R7 | 0.36 mm | Harmless and justified |
| R1 / R2 | 0.36 mm | Harmless and justified |
| R3 / R4 | 0.36 mm | Harmless and justified |
| C36 / R32 | 0.38 mm | Harmless and justified |
| C11 / C14 | 0.40 mm | Harmless and justified |
| C25 / U6 | 0.40 mm | Harmless and justified |
| C27 / U6 | 0.40 mm | Harmless and justified |
| C35 / C37 | 0.40 mm | Harmless and justified |
| LED7 / U5 | 0.40 mm | Harmless and justified |
| LED7 / R10 | 0.43 mm | Harmless and justified |
| C28 / R36 | 0.48 mm | Harmless and justified |
| C30 / R10 | 0.48 mm | Harmless and justified |
| C39 / Y2 | 0.48 mm | Harmless and justified |
| C24 / U5 | 0.55 mm | Harmless and justified |
| LED1 / LED5 | 0.55 mm | Harmless and justified |
| LED3 / LED4 | 0.55 mm | Harmless and justified |
| C16 / Y1 | 0.60 mm | Harmless and justified |
| C24 / D8 | 0.62 mm | Harmless and justified |
| C30 / D7 | 0.65 mm | Harmless and justified |
| LED1 / LED2 | 0.65 mm | Harmless and justified |
| LED2 / LED3 | 0.65 mm | Harmless and justified |
| C20 / R7 | 0.68 mm | Harmless and justified |
| PD2 / R14 | 0.68 mm | Harmless and justified |
| C17 / Y1 | 0.70 mm | Harmless and justified |
| D8 / PD1 | 0.70 mm | Harmless and justified |
| C14 / Y2 | 0.71 mm | Harmless and justified |
| C39 / C8 | 0.72 mm | Harmless and justified |
| LED6 / R10 | 0.74 mm | Harmless and justified |
| C13 / R6 | 0.75 mm | Harmless and justified |
| R21 / U5 | 0.76 mm | Harmless and justified |
| C4 / R13 | 0.78 mm | Harmless and justified |
| C18 / Y2 | 0.80 mm | Harmless and justified |
| R14 / R15 | 0.80 mm | Harmless and justified |
| R24 / R28 | 0.80 mm | Harmless and justified |
| C26 / C4 | 0.84 mm | Harmless and justified |
| C9 / U1 | 0.85 mm | Harmless and justified |
| C15 / D7 | 0.87 mm | Harmless and justified |
| L1 / U1 | 0.95 mm | Harmless and justified |
| D8 / U9 | 1.01 mm | Harmless and justified |
| D6 / R9 | 1.02 mm | Harmless and justified |
| R25 / U2 | 1.10 mm | Harmless and justified |
| LED6 / LED7 | 1.20 mm | Harmless and justified |
| Q5 / Q8 | 1.25 mm | Harmless and justified |
| Q4 / R19 | 1.28 mm | Harmless and justified |
| C28 / Q1 | 1.40 mm | Harmless and justified |
| PD2 / Q3 | 1.40 mm | Harmless and justified |
| PD2 / Q4 | 1.40 mm | Harmless and justified |
| R17 / U3 | 1.43 mm | Harmless and justified |
| PD2 / R17 | 1.78 mm | Harmless and justified |
| PD2 / Q2 | 2.13 mm | Harmless and justified |
| J1 / J2 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J1 / J5 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J2 / J3 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J2 / J6 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J3 / J4 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J3 / J7 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J3 / J8 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J4 / J8 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J4 / J9 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J5 / J6 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J5 / TP8 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J6 / J7 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J6 / TP9 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J7 / J8 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J8 / J9 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| TP1 / TP2 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| TP1 / TP8 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| TP10 / TP3 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| TP10 / TP5 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| TP10 / TP9 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| TP2 / TP3 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| TP2 / TP9 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| TP3 / TP4 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| TP4 / TP5 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| TP8 / TP9 | no body on one side: contact pad for a wire or a test point | Harmless and justified |

## Band: ground pads with one spoke, and narrow copper

| Message | Where | Why | Class |
|---|---|---|---|
| narrow copper 0.05 mm | C11, ground side | a notch between a pad and the 0.25 mm track beside it. The track carries the current; if the notch is etched away, nothing opens | Harmless and justified |
| narrow copper 0.05 mm | C11, ground side | a notch between a pad and the 0.25 mm track beside it. The track carries the current; if the notch is etched away, nothing opens | Harmless and justified |
| one spoke instead of two | C28 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | LED7 pin 1 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C12 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C8 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C36 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C27 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C5 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | U5 pin 5 | has its own track to a ground via as well | Harmless and justified |

## Head: courtyards overlap

JLCPCB recommends 0.3 mm between bodies. Below that: Manufacturing concern.

| Parts | Body gap | Class |
|---|---|---|
| D1 / D2 | 1.00 mm | Harmless and justified |
| D2 / F1 | 1.03 mm | Harmless and justified |
| Q1 / Q2 | 1.93 mm | Harmless and justified |
| J2 / Q1 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J2 / R6 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J3 / R6 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J3 / R8 | no body on one side: contact pad for a wire or a test point | Harmless and justified |

## Head: ground pads with one spoke, and narrow copper

| Message | Where | Why | Class |
|---|---|---|---|
| one spoke instead of two | J1 pin SH | ground of the USB socket: the second ground pin and three more shell legs carry the current too (under 0.12 A) | Harmless and justified |
| one spoke instead of two | Q2 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C2 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | J1 pin A12 | ground of the USB socket: the second ground pin and three more shell legs carry the current too (under 0.12 A) | Harmless and justified |

## Circuit checks (ERC)

| Board | Message | Where | Why | Class |
|---|---|---|---|---|
| Band | two-way pin on a supply | U1 pin 6 | P0.04 feeds the supply of the light amplifier on purpose; the marker says "this is a supply" | Harmless and justified |
| Band | two-way pin on a supply | U4 pin 3 | write protect of the memory chip tied to 3.3 V on purpose | Harmless and justified |
| Band | two-way pin on a supply | U4 pin 7 | hold pin of the memory chip tied to 3.3 V on purpose | Harmless and justified |
| Band | symbol differs from the library | Q5 | the drawing was copied; pins 1 gate, 2 source, 3 drain are the same | Harmless and justified |
| Band | symbol differs from the library | Q1 | the drawing was copied; pins 1 gate, 2 source, 3 drain are the same | Harmless and justified |
| Band | symbol differs from the library | Q2 | the drawing was copied; pins 1 gate, 2 source, 3 drain are the same | Harmless and justified |
| Band | symbol differs from the library | Q3 | the drawing was copied; pins 1 gate, 2 source, 3 drain are the same | Harmless and justified |
| Band | symbol differs from the library | Q4 | the drawing was copied; pins 1 gate, 2 source, 3 drain are the same | Harmless and justified |
| Band | symbol differs from the library | Q8 | the drawing was copied; pins 1 gate, 2 source, 3 drain are the same | Harmless and justified |
| Head | symbol differs from the library | Q2 | the drawing was copied; pins 1 gate, 2 source, 3 drain are the same | Harmless and justified |

## Checks that are switched off in the project

They were switched on once in a copy, so nothing is hidden:

| Message | Band | Head | Meaning | Class |
|---|---|---|---|---|
| Prints overlap | 62 | 1 | outlines of close parts touch each other in the white print | Harmless and justified |
| Print over a pad | 25 | 2 | the export cuts the print away from the pads; pin 1 marks were looked at one by one | Harmless and justified |
| Print at the board edge | 2 | 2 | band: line of Q6; head: outline of the USB socket, which hangs over the edge | Harmless and justified |
| Track not in the middle of a via | 1 | 0 | both still overlap; the read-back finds no open net | Harmless and justified |
| Library not found | 1 | 0 | the shape of U5 is stored in the board itself | Harmless and justified |

This turned up one real fault: the text "BENCH TEST ONLY, NOT FOR WEARING" on the back was 0.55 mm longer than the board and would have been cut. **Requires correction: corrected** (two lines now, 6 mm away from the edge).

## The 0.13 mm spacing

The old files had bodies 0.13 mm apart (C15 and U5). Six parts moved by 0.03 to 0.09 mm (C12, C15, C23, D3, R5, R8). Smallest gap now: **0.20 mm**. 16 pairs stay below 0.3 mm:

C23/U5 0.20, Q1/Q2 0.20, Q2/Q3 0.20, Q3/Q4 0.20, Q7/R22 0.20, D8/R24 0.21, D7/TH3 0.22, C15/U5 0.22, Q7/R26 0.23, D6/R8 0.25, Q6/U3 0.26, R5/R6 0.26, C12/C15 0.28, C26/R13 0.28, C26/R20 0.28, D3/R5 0.28.

Copper: smallest gap between the pads of two parts 0.14 mm, above the 0.127 mm design rule. No electrical concern. Risks: the machine or JLCPCB's engineer may complain, a solder bridge is more likely than usual, and hand repair is hard. More distance is not possible on 38 x 22 mm without a new layout.

## Nothing found of these classes

Electrical concern: none among the warnings (the open protection between 0.1 and 0.5 A is a design limit, see [REVIEW.md](REVIEW.md)). Mechanical concern: none; the pod with all parts shows 0 collisions.
