# Band and charging head on one board (test, 29 December 2026)

**A trial to save JLCPCB fees. Not ordered, not built, not measured.** The order files in [../wired-band/order](../wired-band/order) stay the approved ones. Nothing in that folder was changed.

Both circuits are copied unchanged from `v0.2-1mm`. The head is turned by 180 degrees and hangs on the antenna end of the band, where the band has no soldered part within 6 mm. Every head part has **+ 100** in its name: U1 is U101, F1 is F101.

![saw version](order/joined_saw/check_directions.png)

| | [joined_saw](order/joined_saw) | [joined_snap](order/joined_snap) |
|---|---|---|
| Joint | solid neck, 10.6 x 3 mm, printed lines | 2 tabs with 20 holes of 0.6 mm, gap 2 mm |
| Size | 71 x 23.5 mm | 70 x 23.5 mm |
| Counts as | 1 design, by [JLCPCB's help page](https://jlcpcb.com/help/article/pcb-panelization): up to 5 designs in one outline with printed lines | 2 designs, [extra fee](https://jlcpcb.com/help/article/in-what-cases-will-there-be-charged-extra) for board and assembly |
| Separate by | fine saw and file | cutting the webs, then file |

A [JLCPCB article](https://jlcpcb.com/blog/pcb-panel-size) says that up to five designs cost nothing extra in general. The pages do not agree, so **only the order form decides.**

## What it can save (C, calculated from the quote of 29 December, nothing asked yet)

| | Two boards | joined_saw |
|---|---|---|
| Boards | $14.20 | $8.05 (A, price of the band alone) |
| Parts | $39.17 | $39.17 |
| Extended parts, $3.09 each | 16 | 14 (thermistor and SN74HCS74 count once) |
| Set-up, stencil, confirmation, nitrogen | $22.20 | $11.10 |
| Placing | $3.39 | $3.39 |
| **Together** | **$128.40** | **$104.97** |
| of this the assembly part | $114.20 | **$96.92** |
| With the $20 coupon (needs more than $100) | $108.40 | **probably not allowed** |

So the real gain can be **$3 to 23**, depending on the coupon. Compare the last line of the cart, not the first.

## Checked on the computer

Result in [checks.txt](checks.txt), made with [src/check_joined.py](src/check_joined.py) from the exported files only.

- Copper, solder mask, paste, print and holes: the same as on the two single boards, 0 pixels of 0.01 mm differ. New are only the saw lines or the break-off holes, and rings round the head's own holes on the two inner layers.
- 187 parts: same JLCPCB numbers, same places, the head's angles + 180 degrees. Every pin lands on its pad.
- 130 nets: no open, no short. KiCad's rule check: 0 errors, 0 open nets, the warnings are the sum of the two single boards.

## Order settings that differ from the [order guide](../wired-band/order/README.md)

4 layers for both, 71 x 23.5 mm (saw) or 70 x 23.5 mm (snap), Different Design **1** (saw) or **2** (snap), one BOM, one CPL, 187 parts in 71 kinds. Everything else as for the band.

> **PCB remark, saw:** One outline, two circuits on a solid neck. Do not split. No V-cut, slots or holes in the neck. Vias covered with mask. Add no copper, fiducials or tooling holes in the neck or the bare end beside it.

> **PCB remark, snap:** Two designs, joined by break-off tabs (0.6 mm holes). Deliver joined. Vias covered with mask. Add no copper, fiducials or tooling holes in the tabs or the bare end beside them.

> **Assembly remark, both:** Two circuits on one board, keep them joined. Smallest gap between part bodies 0.30 mm; 0402 parts stand 0.32 mm or more from the QFN chips; parts stand 0.35 mm or more from the edge, except USB socket J101, at the edge on purpose. We know this is below your recommended spacing. Please place as drawn, or tell us before you start. U4 (back side) stays empty. Round pads on the back and the two bare 2 x 2 mm pads stay without parts. No replacement parts without asking us first.

## Separating, after delivery

1. Look at the boards and do test A0 (both fuses, F1 and F101) **before** you cut.
2. Mask and glasses: glass fibre dust. Hold the neck in a vice with soft jaws, no pressure on parts.
3. Saw through the middle of the neck with a fine blade. On the snap version cut the webs with a sharp cutter. **Do not bend or break it off:** ceramic capacitors crack without a visible mark. The nearest one is C106, 1.0 mm from the edge.
4. File each side down to its printed line, along the edge, never across it. The band has only 0.25 mm of room in the pod: nothing may stand out.
5. Brush the dust off. Look at C106, R113, R114, R130 and D103 with a magnifier. Then part A of [TESTS.md](../wired-band/TESTS.md).

## Open

- What JLCPCB really charges, and if its engineers accept the saw version as one design.
- If Economic assembly takes the shape without rails. The single boards went through without.
- The head becomes a 4-layer board with empty inner layers. Same circuit, same thickness.
- Cutting by hand after soldering is an additional risk that the single boards do not have.

Build again: `. ../../hardware/env.sh`, `$KP src/panel.py saw board/loorp_joined_saw.kicad_pcb` (same with `snap`), `$KP src/order_joined.py`, then `src/check_joined.py`.
