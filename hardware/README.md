# The boards

![Charging head on the left, band on the right](../docs/images/boards.jpg)

**[`order/`](order) holds exactly the files that were ordered at JLCPCB in December 2026.** Prototype 3.1, charging head and band joined by a solid neck. Do not change them. The boards have not arrived yet, so nothing here is measured.

| File | What it is |
|---|---|
| `loorp_joined_saw_gerbers.zip` | board with drill files |
| `loorp_joined_saw_BOM.csv`, `_CPL.csv` | parts and their places, 187 parts in 71 kinds |
| `loorp_joined_saw_assembly.pdf`, `check_directions.png` | to compare with the shop's preview. Red dot: pin 1 or cathode |

Both circuits are the ones of the single boards. The head is turned by 180 degrees, and its parts have **+ 100** in their names: U1 of the head is U101.

## Settings for ordering again

| Setting | Value |
|---|---|
| Layers, size | 4, 71 x 23.5 mm |
| Quantity | 5 boards, 2 assembled |
| Different design | 1. The shop decides whether it counts the head as a second design |
| **Thickness** | **1.0 mm.** With 0.8 mm the cheap assembly line refuses 4 layers, and the pod is made for 1.0 |
| Colour, surface | green, lead-free HASL |
| Copper | 1 oz outside, 0.5 oz inside |
| Via covering | plugged or tented |
| Confirm production file, confirm parts placement | yes, both |
| Assembly | **Economic**, top side. If the page switches to Standard, stop: it costs much more |

U4, the memory chip on the other side, is missing on purpose. It is soldered by hand. **Accept no replacement part** without checking it.

> **PCB remark:** One outline, two circuits on a solid neck. Do not split. No V-cut, slots or holes in the neck. Vias covered with mask. Add no copper, fiducials or tooling holes in the neck or the bare end beside it.

> **Assembly remark:** Two circuits on one board, keep them joined. Smallest gap between part bodies 0.30 mm; 0402 parts stand 0.32 mm or more from the QFN chips; parts stand 0.35 mm or more from the edge, except USB socket J101, at the edge on purpose. We know this is below your recommended spacing. Please place as drawn, or tell us before you start. U4 (back side) stays empty. Round pads on the back and the two bare 2 x 2 mm pads stay without parts. No replacement parts without asking us first.

In the preview look hardest at J101 (USB-C, opening over the edge), PD1 and PD2 (wide pad at the bottom), LED1 to LED5, and every U, Q, D and F. The proof for every direction: [orientation](checks/orientation.md).

**Cost:** two single boards were quoted at $128.40 for two sets on 29 December 2026 on jlcpcb.com, before shipping and tax. For the joined board $104.97 was calculated from that. What the shop really charged is not written down here yet.

## Sawing it in two

1. Look at the boards and do **test A0** (both fuses, F1 and F101, [tests](../docs/tests.md)) before you cut.
2. Mask and glasses: glass fibre dust. Hold the neck in a vice with soft jaws, no pressure on parts.
3. Saw through the middle of the neck with a fine blade. **Do not bend or break it off:** ceramic capacitors crack without a visible mark. The nearest one is C106, 1.0 mm from the edge.
4. File each side down to its printed line, along the edge, never across it. The band has only 0.25 mm of room in the pod: nothing may stand out.
5. Brush the dust off. Look at C106, R113, R114, R130 and D103 with a magnifier. Then part A of the [tests](../docs/tests.md).

## The two circuits

| ![Band, skin side](../docs/images/band_top.png) | ![Band, cell side](../docs/images/band_bottom.png) |
|---|---|
| Band, skin side: processor, two light sensors, five lamps | Band, cell side: memory, antenna, pads for the wires |
| ![Charging head](../docs/images/head_top.png) | ![The four copper layers of the band](../docs/images/band_layers.png) |
| Charging head, the two square pads take the pins | The four copper layers of the band |

## Folders

| | |
|---|---|
| `band/`, `head/` | the two circuits: KiCad 10 projects, schematics as PDF ([band](band/loorp_wired_band_schematic.pdf), [head](head/loorp_charging_head_schematic.pdf)) |
| `joined/` | both on one board, as ordered. Made from the two by `src/panel.py` |
| `two_boards/` | order files for two separate boards. Same circuits, **not ordered**. 42 x 22 mm with 4 layers and 26 x 21 mm with 2 layers, both 1.0 mm |
| `parts_*.csv` | parts lists with prices and stock of 27 December 2026 |
| `checks/` | what the checks found: [warnings with reasons](checks/warnings.md), [part directions](checks/orientation.md), clearances, copper read back |
| `src/` | the checks and the export |

`bash src/check.sh` repeats every check and exports all files again into `out/`. It fails when a fresh export differs from the ordered files. The scripts that once drew the boards are only in commit [`1abd13c`](https://github.com/Leonhoch5/loorp/tree/1abd13cd59121a09b59439ee08543b353083a76e/proposals/wired-band/src). For changes simply open the KiCad files, and give the next board a new number.
