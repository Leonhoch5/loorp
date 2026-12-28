# Order files for the two trial boards

**Bench prototypes, made to be tested without a battery.** Nothing is built or measured. Not for wearing, not for charging a cell: the charging programs do not exist yet, and the tests in [SAFETY.md](../SAFETY.md) come first.
**Verdict: READY AFTER JLCPCB PREVIEW CONFIRMATION.** Reasons and open points: [REVIEW.md](REVIEW.md).

| File | What it is |
|---|---|
| `wired_band/`, `charging_head/` | per board: `_gerbers.zip`, `_BOM.csv`, `_CPL.csv`, `_assembly.pdf`, `check_directions.png` |
| [ORIENTATION.md](ORIENTATION.md) | direction of every part, with proof |
| [WARNINGS.md](WARNINGS.md) | every warning of the checks |
| [gerber_check.txt](gerber_check.txt), [placement_check.txt](placement_check.txt) | the exported files read back |

**Delete files downloaded before 28 December 2026, evening.** In them D2 was backwards, both light sensors, U5 and U7 were turned wrong, and the USB socket stood 1.25 mm off.

## Settings

Two separate order lines, one per board. Do not combine them in one file.

| | Band | Charging head | On the Chinese page |
|---|---|---|---|
| Layers | 4 | 2 | 板子层数 |
| Size | 38 x 22 mm | 22 x 13 mm | 板子尺寸 |
| Quantity | 5 (smallest) | 5 (smallest) | 板子数量 |
| Different designs | 1 | 1 | 款数 |
| Delivery | single pieces | single pieces | 单片出货 |
| **Thickness** | **0.8 mm** | **1.0 mm** | 板厚 |
| Colour, print | green, white | green, white | 阻焊颜色 / 字符颜色 |
| Surface | HASL lead-free | HASL lead-free | 无铅喷锡 |
| Copper | 1 oz (inner: standard) | 1 oz | 铜厚 |
| Layer stack, impedance | standard, no | - | 默认, 不要求阻抗 |
| Vias | covered (tented) | covered | 过孔盖油 |
| Gold fingers, castellated holes, X-ray, form test | no | no | 不需要 |
| Assembly | **Economic**, 2 pieces | **Economic**, 2 pieces | 经济型 SMT, 2 片 |
| Side with parts | top | top | 顶层贴片 |
| Confirm parts placement | **yes** | **yes** | 需要确认 |
| Stencil, coating, extra test, cable work | no | no | 不需要 |

The words on the Chinese page may differ a little: I could not open the order form itself. If the page switches to "Standard" (标准型) assembly, stop: it costs much more.

## Steps

1. Upload the Gerber zip, set the table above, switch on assembly.
2. Upload BOM and CPL. All parts must be found: 107 for the band (54 kinds), 20 for the head (14 kinds). **Accept no replacement** without checking it, above all for U2, U7, U8, U9, Q1 to Q8, D2, D8, F1, TH3.
3. U4 (memory chip, other side) is missing on purpose. It is soldered by hand.
4. In the preview, compare with `check_directions.png` (red dot = pin 1 or cathode). Look at all parts, and hardest at:
   - **LED5**: the only angle without proof. Its cathode must be on the left, like LED1 to LED4.
   - **J1**: legs on the pads, opening over the board edge.
   - D2, D6, D7, D8, PD1, PD2, U1, U2, U5, U7, U8, U9.
5. If one part is wrong in the preview, turn it there and tell me: then the library has changed, and the others need a second look.
6. Check price, the date on the page and the address. Then decide.

## Tests without a battery

| Can be tested now | How |
|---|---|
| Shorts | no power: BAT+ to BAT-, 3V3 to G, each above 1 kOhm |
| First power-up | bench supply **3.8 V, limit 50 mA** on BAT+ and BAT-. Watch the polarity: nothing protects against swapped wires. Then 100 mA, because the lights take up to 48 mA |
| 3.3 V supply, programming, radio, motion, light sensors, lights, motor driver | after 3V3 is measured, connect the programmer |
| Charging stays off after power-up | 5 V, limit 100 mA, at the band's contacts, nothing on BAT+ and BAT-: VCHG must stay near 0 V |
| Each hardware trip | with resistors in place of the thermistors, see part A in [SAFETY.md](../SAFETY.md) |
| Charger current and voltage | 10 kOhm from J7 to J8, 10 kOhm from J9 to ground, **an electronic load or resistor, never a cell** |
| How a 0.1 to 0.5 A fault behaves | 25 ohm resistor instead of the band, supply limited to 0.5 A, touch nothing, watch with a thermometer. Expected: the fuse does **not** open. This shows the gap, it does not close it |
| Head alone | 5 V supply with limit 100 mA, load on the contacts |

**Never connect the charging head while the bench supply is on BAT+ and BAT-:** the charger would push into the supply.
The band firmware in this repository was written for the other board. Sensors, lights and radio use the same pins; pins 21, 37, 39, 41 and 42 have new jobs. It has not been tried on this board.
