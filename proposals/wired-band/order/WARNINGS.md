# Every warning of the checks

KiCad 10, 28 December 2026. Classes: Harmless and justified, Manufacturing concern, Electrical concern, Mechanical concern, Requires correction. Made by `src/warning_list.py` from the reports. Gaps are measured between the part bodies in the drawings; real parts vary by about 0.1 mm.

## Summary

| Board | Message | Number | Class |
|---|---|---|---|
| Band | Courtyards overlap | 105 | Harmless and justified |
| Band | Courtyards overlap | 13 | Manufacturing concern |
| Band | Narrow copper | 3 | Harmless and justified |
| Band | Ground pad with one spoke | 9 | Harmless and justified |
| Head | Courtyards overlap | 12 | Harmless and justified |
| Head | Ground pad with one spoke | 3 | Harmless and justified |
| Band | Symbol differs from the library | 7 | Harmless and justified |
| Band | Two-way pin on a supply | 3 | Harmless and justified |
| Head | Symbol differs from the library | 1 | Harmless and justified |

## Band: courtyards overlap

JLCPCB recommends 0.3 mm between bodies. Below that: Manufacturing concern.

| Parts | Body gap | Class |
|---|---|---|
| C23 / U5 | 0.20 mm | Manufacturing concern |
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
| C37 / R32 | 0.30 mm | Harmless and justified |
| Q1 / Q2 | 0.30 mm | Harmless and justified |
| Q2 / Q3 | 0.30 mm | Harmless and justified |
| C18 / C19 | 0.32 mm | Harmless and justified |
| C35 / C36 | 0.32 mm | Harmless and justified |
| D6 / TH3 | 0.33 mm | Harmless and justified |
| C7 / R6 | 0.33 mm | Harmless and justified |
| C41 / C43 | 0.35 mm | Harmless and justified |
| Q3 / Q4 | 0.35 mm | Harmless and justified |
| C22 / R7 | 0.36 mm | Harmless and justified |
| R1 / R2 | 0.36 mm | Harmless and justified |
| R37 / R4 | 0.36 mm | Harmless and justified |
| R15 / R18 | 0.37 mm | Harmless and justified |
| C28 / R38 | 0.38 mm | Harmless and justified |
| Q4 / R16 | 0.40 mm | Harmless and justified |
| C11 / C14 | 0.40 mm | Harmless and justified |
| C25 / U6 | 0.40 mm | Harmless and justified |
| C27 / U6 | 0.40 mm | Harmless and justified |
| C28 / C38 | 0.40 mm | Harmless and justified |
| LED7 / U5 | 0.40 mm | Harmless and justified |
| LED7 / R10 | 0.43 mm | Harmless and justified |
| Q10 / R41 | 0.48 mm | Harmless and justified |
| C30 / R10 | 0.48 mm | Harmless and justified |
| C39 / Y2 | 0.48 mm | Harmless and justified |
| R32 / R36 | 0.53 mm | Harmless and justified |
| R16 / R18 | 0.54 mm | Harmless and justified |
| C24 / U5 | 0.55 mm | Harmless and justified |
| LED1 / LED5 | 0.55 mm | Harmless and justified |
| LED3 / LED4 | 0.55 mm | Harmless and justified |
| C41 / R41 | 0.58 mm | Harmless and justified |
| C43 / R41 | 0.58 mm | Harmless and justified |
| C16 / Y1 | 0.60 mm | Harmless and justified |
| C24 / D8 | 0.62 mm | Harmless and justified |
| C30 / D7 | 0.65 mm | Harmless and justified |
| C42 / U8 | 0.65 mm | Harmless and justified |
| LED1 / LED2 | 0.65 mm | Harmless and justified |
| LED2 / LED3 | 0.65 mm | Harmless and justified |
| C20 / R7 | 0.68 mm | Harmless and justified |
| C38 / R38 | 0.68 mm | Harmless and justified |
| PD2 / R14 | 0.68 mm | Harmless and justified |
| R38 / U8 | 0.68 mm | Harmless and justified |
| C17 / Y1 | 0.70 mm | Harmless and justified |
| D8 / PD1 | 0.70 mm | Harmless and justified |
| C14 / Y2 | 0.71 mm | Harmless and justified |
| C39 / C8 | 0.72 mm | Harmless and justified |
| C42 / R39 | 0.72 mm | Harmless and justified |
| LED6 / R10 | 0.74 mm | Harmless and justified |
| C13 / R6 | 0.75 mm | Harmless and justified |
| R21 / U5 | 0.76 mm | Harmless and justified |
| C37 / R36 | 0.77 mm | Harmless and justified |
| C36 / R32 | 0.78 mm | Harmless and justified |
| C4 / R13 | 0.78 mm | Harmless and justified |
| C40 / R38 | 0.78 mm | Harmless and justified |
| R14 / R18 | 0.80 mm | Harmless and justified |
| C18 / Y2 | 0.80 mm | Harmless and justified |
| C35 / C37 | 0.80 mm | Harmless and justified |
| R14 / R15 | 0.80 mm | Harmless and justified |
| R24 / R28 | 0.80 mm | Harmless and justified |
| C35 / R32 | 0.83 mm | Harmless and justified |
| C26 / C4 | 0.84 mm | Harmless and justified |
| C9 / U1 | 0.85 mm | Harmless and justified |
| C36 / C37 | 0.86 mm | Harmless and justified |
| C15 / D7 | 0.87 mm | Harmless and justified |
| R17 / R18 | 0.94 mm | Harmless and justified |
| L1 / U1 | 0.95 mm | Harmless and justified |
| D8 / U9 | 1.01 mm | Harmless and justified |
| D6 / R9 | 1.02 mm | Harmless and justified |
| R25 / U2 | 1.10 mm | Harmless and justified |
| Q6 / Q9 | 1.15 mm | Harmless and justified |
| LED6 / LED7 | 1.20 mm | Harmless and justified |
| Q5 / Q8 | 1.25 mm | Harmless and justified |
| R32 / U10 | 1.33 mm | Harmless and justified |
| C36 / U10 | 1.35 mm | Harmless and justified |
| R18 / U3 | 1.37 mm | Harmless and justified |
| C38 / Q1 | 1.50 mm | Harmless and justified |
| PD2 / R23 | 1.68 mm | Harmless and justified |
| C42 / PD2 | 1.70 mm | Harmless and justified |
| PD2 / R17 | 1.73 mm | Harmless and justified |
| PD2 / R36 | 1.86 mm | Harmless and justified |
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
| narrow copper | U7, ground side | a notch where pad, track and via meet. Checked in the exported files: with all copper 0.04 mm thinner on every side every net still hangs together | Harmless and justified |
| narrow copper | C14, ground side | a notch where pad, track and via meet. Checked in the exported files: with all copper 0.04 mm thinner on every side every net still hangs together | Harmless and justified |
| narrow copper | C11, ground side | a notch where pad, track and via meet. Checked in the exported files: with all copper 0.04 mm thinner on every side every net still hangs together | Harmless and justified |
| one spoke instead of two | LED7 pin 1 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | R24 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | D9 pin 1 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | Q10 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C43 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | U5 pin 5 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C12 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | U9 pin 4 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C4 pin 2 | has its own track to a ground via as well | Harmless and justified |

## Head: courtyards overlap

JLCPCB recommends 0.3 mm between bodies. Below that: Manufacturing concern.

| Parts | Body gap | Class |
|---|---|---|
| R21 / U3 | 0.38 mm | Harmless and justified |
| C8 / U3 | 0.40 mm | Harmless and justified |
| D4 / D7 | 0.40 mm | Harmless and justified |
| C12 / D7 | 0.45 mm | Harmless and justified |
| C9 / U2 | 0.47 mm | Harmless and justified |
| C6 / D7 | 0.80 mm | Harmless and justified |
| C6 / D4 | 0.97 mm | Harmless and justified |
| J1 / R19 | 1.00 mm | Harmless and justified |
| R22 / U3 | 1.93 mm | Harmless and justified |
| Q1 / Q2 | 2.02 mm | Harmless and justified |
| J1 / U4 | 2.58 mm | Harmless and justified |
| J3 / Q1 | no body on one side: contact pad for a wire or a test point | Harmless and justified |

## Head: ground pads with one spoke, and narrow copper

| Message | Where | Why | Class |
|---|---|---|---|
| one spoke instead of two | C7 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | J1 pin B12 | ground of the USB socket: the second ground pin and the four shell legs carry the current too (under 0.17 A) | Harmless and justified |
| one spoke instead of two | C8 pin 2 | has its own track to a ground via as well | Harmless and justified |

## Circuit checks (ERC)

| Board | Message | Where | Why | Class |
|---|---|---|---|---|
| Band | symbol differs from the library | Q10 | the drawing was copied; pins 1 gate, 2 source, 3 drain are the same | Harmless and justified |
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
| Prints overlap | 57 | 2 | outlines of close parts touch each other in the white print | Harmless and justified |
| Print over a pad | 28 | 6 | the export cuts the print away from the pads; pin 1 marks were looked at one by one | Harmless and justified |
| Print at the board edge | 2 | 2 | band: line of Q6; head: outline of the USB socket, which hangs over the edge | Harmless and justified |
| Track not in the middle of a via | 3 | 0 | both still overlap; the read-back finds no open net | Harmless and justified |
| Library not found | 1 | 0 | the shape of U5 is stored in the board itself | Harmless and justified |

## Spacing between parts

Smallest gap between two bodies: **0.20 mm** on the band, 0.38 mm on the head. JLCPCB recommends 0.3 mm. 13 pairs of the band are closer:

C23/U5 0.20, Q7/R22 0.20, D8/R24 0.21, D7/TH3 0.22, C15/U5 0.22, Q7/R26 0.23, D6/R8 0.25, Q6/U3 0.26, R5/R6 0.26, C12/C15 0.28, C26/R13 0.28, C26/R20 0.28, D3/R5 0.28.

The board grew from 38 to 40 mm, so Q1 to Q4, U9, U10 and the new parts have more room than before. The pairs that remain are chips beside 0402 parts around the motion sensor and the charger. No electrical concern: pads of different nets stay 0.127 mm apart or more. Risk: a question from the engineer of JLCPCB, a solder bridge, hard repair by hand.

## Classes without an entry

Electrical concern: none among the warnings. Mechanical concern: none; the pod with all parts shows 0 collisions. Requires correction: none left.
