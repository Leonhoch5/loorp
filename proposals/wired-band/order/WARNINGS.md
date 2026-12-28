# Every warning of the checks

KiCad 10, 28 December 2026. Classes: Harmless and justified, Manufacturing concern, Electrical concern, Mechanical concern, Requires correction. Made by `src/warning_list.py` from the reports. Gaps are measured between the part bodies in the drawings; real parts vary by about 0.1 mm.

## Summary

| Board | Message | Number | Class |
|---|---|---|---|
| Band | Courtyards overlap | 128 | Harmless and justified |
| Band | Narrow copper | 4 | Harmless and justified |
| Band | Ground pad with one spoke | 9 | Harmless and justified |
| Head | Courtyards overlap | 12 | Harmless and justified |
| Head | Ground pad with one spoke | 3 | Harmless and justified |
| Band | Symbol differs from the library | 7 | Harmless and justified |
| Band | Two-way pin on a supply | 3 | Harmless and justified |
| Head | Symbol differs from the library | 1 | Harmless and justified |
| Band | Closer than the shop table advises | 21 | Manufacturing concern |
| Head | Closer than the shop table advises | 3 | Manufacturing concern |

## Band: courtyards overlap

JLCPCB recommends 0.3 mm between bodies. Below that: Manufacturing concern.

| Parts | Body gap | Class |
|---|---|---|
| C1 / D3 | 0.30 mm | Harmless and justified |
| C37 / R32 | 0.30 mm | Harmless and justified |
| C41 / Q10 | 0.30 mm | Harmless and justified |
| R5 / R6 | 0.30 mm | Harmless and justified |
| Q7 / R22 | 0.31 mm | Harmless and justified |
| C26 / R13 | 0.31 mm | Harmless and justified |
| C26 / R20 | 0.31 mm | Harmless and justified |
| D6 / R8 | 0.31 mm | Harmless and justified |
| D7 / TH3 | 0.31 mm | Harmless and justified |
| Q7 / R26 | 0.31 mm | Harmless and justified |
| C15 / U5 | 0.32 mm | Harmless and justified |
| C18 / C19 | 0.32 mm | Harmless and justified |
| C35 / C36 | 0.32 mm | Harmless and justified |
| C7 / R6 | 0.32 mm | Harmless and justified |
| D6 / TH3 | 0.33 mm | Harmless and justified |
| C12 / C15 | 0.33 mm | Harmless and justified |
| C41 / C43 | 0.35 mm | Harmless and justified |
| C22 / R7 | 0.36 mm | Harmless and justified |
| R1 / R2 | 0.36 mm | Harmless and justified |
| R37 / R4 | 0.36 mm | Harmless and justified |
| R44 / R46 | 0.36 mm | Harmless and justified |
| R15 / R18 | 0.37 mm | Harmless and justified |
| C19 / R22 | 0.37 mm | Harmless and justified |
| C28 / R38 | 0.38 mm | Harmless and justified |
| C44 / R45 | 0.38 mm | Harmless and justified |
| C45 / R44 | 0.38 mm | Harmless and justified |
| C45 / R45 | 0.38 mm | Harmless and justified |
| C11 / C14 | 0.40 mm | Harmless and justified |
| C25 / U6 | 0.40 mm | Harmless and justified |
| C27 / U6 | 0.40 mm | Harmless and justified |
| C28 / C38 | 0.40 mm | Harmless and justified |
| LED7 / U5 | 0.40 mm | Harmless and justified |
| Q1 / Q2 | 0.40 mm | Harmless and justified |
| Q2 / Q3 | 0.40 mm | Harmless and justified |
| Q3 / Q4 | 0.40 mm | Harmless and justified |
| Q5 / R8 | 0.40 mm | Harmless and justified |
| Q6 / U3 | 0.40 mm | Harmless and justified |
| Q10 / R41 | 0.43 mm | Harmless and justified |
| LED7 / R10 | 0.43 mm | Harmless and justified |
| C39 / Y2 | 0.48 mm | Harmless and justified |
| C42 / D9 | 0.48 mm | Harmless and justified |
| R32 / R36 | 0.53 mm | Harmless and justified |
| C30 / R10 | 0.53 mm | Harmless and justified |
| C24 / U5 | 0.55 mm | Harmless and justified |
| LED1 / LED5 | 0.55 mm | Harmless and justified |
| LED3 / LED4 | 0.55 mm | Harmless and justified |
| C41 / R41 | 0.58 mm | Harmless and justified |
| C43 / R41 | 0.58 mm | Harmless and justified |
| C16 / Y1 | 0.60 mm | Harmless and justified |
| D10 / R18 | 0.60 mm | Harmless and justified |
| C42 / U8 | 0.65 mm | Harmless and justified |
| LED1 / LED2 | 0.65 mm | Harmless and justified |
| LED2 / LED3 | 0.65 mm | Harmless and justified |
| C20 / R7 | 0.68 mm | Harmless and justified |
| C38 / R38 | 0.68 mm | Harmless and justified |
| PD2 / R14 | 0.68 mm | Harmless and justified |
| R38 / U8 | 0.68 mm | Harmless and justified |
| C17 / Y1 | 0.70 mm | Harmless and justified |
| C14 / Y2 | 0.71 mm | Harmless and justified |
| C39 / C8 | 0.72 mm | Harmless and justified |
| C13 / R6 | 0.72 mm | Harmless and justified |
| C42 / R39 | 0.72 mm | Harmless and justified |
| D8 / R46 | 0.73 mm | Harmless and justified |
| LED6 / R10 | 0.74 mm | Harmless and justified |
| C30 / D7 | 0.75 mm | Harmless and justified |
| R21 / U5 | 0.76 mm | Harmless and justified |
| C37 / R36 | 0.77 mm | Harmless and justified |
| C36 / R32 | 0.78 mm | Harmless and justified |
| C4 / R13 | 0.78 mm | Harmless and justified |
| C40 / R38 | 0.78 mm | Harmless and justified |
| C15 / D7 | 0.78 mm | Harmless and justified |
| R14 / R18 | 0.80 mm | Harmless and justified |
| C18 / Y2 | 0.80 mm | Harmless and justified |
| C35 / C37 | 0.80 mm | Harmless and justified |
| R14 / R15 | 0.80 mm | Harmless and justified |
| R24 / R28 | 0.80 mm | Harmless and justified |
| U11 / U8 | 0.82 mm | Harmless and justified |
| D8 / R16 | 0.83 mm | Harmless and justified |
| C35 / R32 | 0.83 mm | Harmless and justified |
| C26 / C4 | 0.84 mm | Harmless and justified |
| C9 / U1 | 0.85 mm | Harmless and justified |
| C36 / C37 | 0.86 mm | Harmless and justified |
| R16 / R18 | 0.90 mm | Harmless and justified |
| R17 / R18 | 0.94 mm | Harmless and justified |
| L1 / U1 | 0.95 mm | Harmless and justified |
| D6 / R9 | 1.02 mm | Harmless and justified |
| Q1 / U11 | 1.03 mm | Harmless and justified |
| C23 / LED7 | 1.05 mm | Harmless and justified |
| LED6 / LED7 | 1.20 mm | Harmless and justified |
| Q5 / Q8 | 1.25 mm | Harmless and justified |
| R39 / U11 | 1.26 mm | Harmless and justified |
| R32 / U10 | 1.33 mm | Harmless and justified |
| C36 / U10 | 1.35 mm | Harmless and justified |
| Q2 / U11 | 1.38 mm | Harmless and justified |
| Q6 / R42 | 1.44 mm | Harmless and justified |
| C38 / U11 | 1.45 mm | Harmless and justified |
| C46 / U11 | 1.45 mm | Harmless and justified |
| Q1 / R43 | 1.50 mm | Harmless and justified |
| C46 / Q1 | 1.53 mm | Harmless and justified |
| Q3 / R44 | 1.62 mm | Harmless and justified |
| Q3 / R45 | 1.62 mm | Harmless and justified |
| Q3 / R46 | 1.62 mm | Harmless and justified |
| Q4 / R46 | 1.62 mm | Harmless and justified |
| C44 / Q2 | 1.65 mm | Harmless and justified |
| C45 / Q3 | 1.65 mm | Harmless and justified |
| C42 / PD2 | 1.70 mm | Harmless and justified |
| PD2 / R23 | 1.71 mm | Harmless and justified |
| PD2 / R17 | 1.73 mm | Harmless and justified |
| PD2 / R36 | 1.86 mm | Harmless and justified |
| J1 / J2 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J1 / J5 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
| J2 / J6 | no body on one side: contact pad for a wire or a test point | Harmless and justified |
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
| narrow copper | C14, ground side | a notch where pad, track and via meet. Checked in the exported files: with all copper 0.04 mm thinner on every side every net still hangs together | Harmless and justified |
| narrow copper | C11, ground side | a notch where pad, track and via meet. Checked in the exported files: with all copper 0.04 mm thinner on every side every net still hangs together | Harmless and justified |
| narrow copper | C45, ground side | a notch where pad, track and via meet. Checked in the exported files: with all copper 0.04 mm thinner on every side every net still hangs together | Harmless and justified |
| narrow copper | C31, ground side | a notch where pad, track and via meet. Checked in the exported files: with all copper 0.04 mm thinner on every side every net still hangs together | Harmless and justified |
| one spoke instead of two | C31 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C24 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | TH3 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | D9 pin 1 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | U3 pin 1 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C12 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C43 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | C27 pin 2 | has its own track to a ground via as well | Harmless and justified |
| one spoke instead of two | U5 pin 5 | has its own track to a ground via as well | Harmless and justified |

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
| Prints overlap | 38 | 2 | outlines of close parts touch each other in the white print | Harmless and justified |
| Print over a pad | 24 | 6 | the export cuts the print away from the pads; pin 1 marks were looked at one by one | Harmless and justified |
| Print at the board edge | 2 | 2 | band: line of Q6; head: outline of the USB socket, which hangs over the edge | Harmless and justified |
| Track not in the middle of a via | 1 | 0 | both still overlap; the read-back finds no open net | Harmless and justified |
| Library not found | 1 | 0 | the shape of U5 is stored in the board itself | Harmless and justified |

## Spacing between parts, against the shop's own table

Smallest gap between two bodies: **0.30 mm** on the band, 0.38 mm on the head. JLCPCB advises 0.3 mm in general and gives a table by kind of part ([help page, 9 September 2026](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components)): 0402 to 0402 0.15 mm, chip to transistor 0.2, transistor to transistor 0.4, chip to SOIC 0.4, anything to a leadless chip (QFN) 1.0. How it measures is only in a picture that I could not read; here body to body (`src/spacing.py`).

| Board | Pair | Gap | Table | Copper of different nets | At | Decision |
|---|---|---|---|---|---|---|
| Band | C15 / U5 | 0.32 | 1 | 0.89 mm | motion sensor | acceptable with risk |
| Band | LED7 / U5 | 0.40 | 1 | 0.40 mm | motion sensor | acceptable with risk |
| Band | C24 / U5 | 0.55 | 1 | 0.32 mm | motion sensor | acceptable with risk |
| Band | R39 / U8 | 0.61 | 1 | 0.69 mm | latch and fault memory | acceptable with risk |
| Band | R23 / U8 | 0.61 | 1 | 0.83 mm | latch and fault memory | acceptable with risk |
| Band | C42 / U8 | 0.65 | 1 | 0.24 mm | latch and fault memory | acceptable with risk |
| Band | R38 / U8 | 0.68 | 1 | 0.28 mm | latch and fault memory | acceptable with risk |
| Band | C13 / U1 | 0.70 | 1 | 0.64 mm | processor | acceptable with risk |
| Band | C30 / U5 | 0.72 | 1 | 0.48 mm | motion sensor | acceptable with risk |
| Band | C38 / U8 | 0.73 | 1 | 0.93 mm | latch and fault memory | acceptable with risk |
| Band | R21 / U5 | 0.75 | 1 | 0.37 mm | motion sensor | acceptable with risk |
| Band | C23 / U5 | 0.78 | 1 | 0.55 mm | motion sensor | acceptable with risk |
| Band | C12 / U1 | 0.82 | 1 | 0.76 mm | processor | acceptable with risk |
| Band | U11 / U8 | 0.82 | 1 | 0.69 mm | latch and fault memory | acceptable with risk |
| Band | R10 / U5 | 0.84 | 1 | 0.41 mm | motion sensor | acceptable with risk |
| Band | C9 / U1 | 0.85 | 1 | 0.26 mm | processor | acceptable with risk |
| Band | C40 / U8 | 0.90 | 1 | 0.73 mm | latch and fault memory | acceptable with risk |
| Band | C12 / U5 | 0.93 | 1 | 0.94 mm | motion sensor | acceptable with risk |
| Band | L1 / U1 | 0.95 | 1 | 0.35 mm | processor | acceptable with risk |
| Band | C35 / U8 | 0.98 | 1 | 0.57 mm | latch and fault memory | acceptable with risk |
| Band | C37 / U8 | 0.98 | 1 | 0.57 mm | latch and fault memory | acceptable with risk |
| Head | C9 / U2 | 0.47 | 1 | 0.47 mm | latches of the head | acceptable with risk |
| Head | C2 / U1 | 0.75 | 1 | 0.84 mm | processor | acceptable with risk |
| Head | R21 / U3 | 0.38 | 0.4 | 0.57 mm | window comparator of the head | acceptable with risk |

These 24 pairs keep their place: the makers of the chips want the capacitors close, and 1.0 mm around every leadless chip does not fit on a board for the wrist. Copper of different nets stays 0.24 mm apart or more there, the shop needs 0.15. Risk: repair by hand is difficult, and the engineer of the shop may ask. The note for him is in [README.md](README.md). U8 belongs to the protection: its function is tested on every board (TESTS.md, A10 to A18).

### The 13 pairs of prototype 2 that stood at 0.20 to 0.28 mm

| Pair | Gap before | Now | Table | Copper before (different nets) | Now | What it carries | Decision |
|---|---|---|---|---|---|---|---|
| U5 / C23 | 0.20 | 0.78 | 1.0 | 0.29 | 0.55 | 3.3 V, ground of the motion sensor | opened up, acceptable with risk (leadless chip) |
| Q7 / R22 | 0.20 | 0.31 | 0.2 | 0.32 | 0.45 | **charger switch** | corrected |
| R24 / D8 | 0.21 | moved away | 0.2 | 0.64 | - | **latch** (ARM, stored fault) | corrected |
| TH3 / D7 | 0.22 | 0.31 | 0.2 | 0.65 | 0.74 | **skin temperature**, high impedance | corrected |
| C15 / U5 | 0.22 | 0.32 | 1.0 | 0.79 | 0.89 | 3.3 V, ground | opened up, acceptable with risk (leadless chip) |
| R26 / Q7 | 0.23 | 0.31 | 0.2 | 0.55 | 0.62 | **charge current setting**, switch | corrected |
| D6 / R8 | 0.25 | 0.31 | 0.2 | 0.68 | 0.74 | motor | corrected |
| R6 / R5 | 0.26 | 0.30 | 0.15 | 0.16 | 0.20 | cell voltage sense, high impedance | corrected |
| U3 / Q6 | 0.26 | 0.40 | 0.4 | 0.66 | 0.80 | 3.3 V supply | corrected |
| C15 / C12 | 0.28 | 0.33 | 0.15 | 0.32 | 0.30 | 3.3 V, ground | corrected |
| C26 / R13 | 0.28 | 0.31 | 0.15 | 0.57 | 0.59 | light reference | corrected |
| R20 / C26 | 0.28 | 0.31 | 0.15 | 0.17 | 0.20 | light supply, reference | corrected |
| R5 / D3 | 0.28 | 0.31 | 0.2 | 0.35 | 0.39 | cell voltage sense, supply | corrected |

The pad pair C30 to D7 (motion sensor, 0.14 mm between different nets) stood below the 0.15 mm limit of the bare board. It is 0.24 mm now.

## Classes without an entry

Electrical concern: none among the warnings. Mechanical concern: none; the pod with all parts shows 0 collisions. Requires correction: none left.
