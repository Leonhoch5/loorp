# Order files, prototype 3.1

**Both boards: READY FOR PCBA MANUFACTURING.** The files are complete and checked. **The device is not shown to be safe to charge or to wear.** Reasons and open points: [GATE.md](../GATE.md).

| File | What it is |
|---|---|
| `wired_band/`, `charging_head/` | per board: `_gerbers.zip` (with drill files), `_BOM.csv`, `_CPL.csv`, `_assembly.pdf`, `check_directions.png` |
| [ORIENTATION.md](ORIENTATION.md) | direction of every part, with proof |
| [WARNINGS.md](WARNINGS.md) | every warning of the checks |
| [gerber_check.txt](gerber_check.txt), [placement_check.txt](placement_check.txt), [geometry_check.txt](geometry_check.txt) | the exported files read back |

**Delete every order file you downloaded before, for the band and for the head.** Both changed on 29 December. The right ones carry the print `PROTOTYPE 3.1` and `loorp head 3.1` on the back: look for it in the shop's Gerber viewer.

## Settings

Two separate order lines, one per board. Do not combine them in one file.

**Corrected on 29 December 2026: the band board is 1.0 mm thick.** This page said 0.8 mm before. That was wrong: Economic assembly refuses 4 layers at 0.8 mm, seen in the order forms of jlc.com and jlcpcb.com. JLCPCB's [public table](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) lists 0.8 mm for Economic and does not mention this limit. The Gerber files carry no thickness, so they stay the same. The 1.0 mm board needs the new `pod_shell` (10.45 mm).

| | Band | Charging head | On the Chinese page |
|---|---|---|---|
| Layers | 4 | 2 | 板子层数 |
| Size | 42 x 22 mm | 26 x 21 mm | 板子尺寸 |
| Quantity | 5 (smallest) | 5 (smallest) | 板子数量 |
| Different designs | 1 | 1 | 款数 |
| Delivery | single pieces | single pieces | 单片出货 |
| **Thickness** | **1.0 mm.** Not 0.8: then only Standard assembly is left | **1.0 mm** | 板厚 |
| Colour, print | green, white | green, white | 阻焊颜色 / 字符颜色 |
| Surface | HASL lead-free | HASL lead-free | 无铅喷锡 |
| Copper | 1 oz (inner: standard) | 1 oz | 铜厚 |
| Layer stack, impedance | standard, no | - | 默认, 不要求阻抗 |
| Vias | plugged with solder mask on jlcpcb.com (free, Tented is locked there), 过孔塞油 or 过孔盖油 on jlc.com | covered | 过孔塞油 / 过孔盖油 |
| Gold fingers, castellated holes, X-ray, form test | no | no | 不需要 |
| Assembly | **Economic**, 2 pieces | **Economic**, 2 pieces | 经济型 SMT, 2 片 |
| Side with parts | top | top | 顶层贴片 |
| Confirm parts placement | **yes** | **yes** | 需要确认 |
| Stencil, coating, extra test, cable work | no | no | 不需要 |

The words on the Chinese page may differ a little: I know its field names, but could not open it with a file inside. If the page switches to "Standard" (标准型) assembly, stop: it costs much more.

### The form on jlc.com, field by field

| Field | Band | Head |
|---|---|---|
| 板材类别 | FR-4 | FR-4 |
| 板子尺寸, **in cm** | **4.2 x 2.2** | **2.6 x 2.1** |
| 板子数量 / 层数 / HDI | 5 / 4 / no | 5 / 2 / no |
| 产品类型 | 消费类 (consumer). Not medical: that adds a paid test | same |
| 确认生产稿 | 需要 | 需要 |
| 拼板款数 / 出货方式 | 1 / 单片 | 1 / 单片 |
| 成品板厚 | **1.0** | **1.0** |
| 层压, 阻抗 | 无要求. **Not 3313:** the cheap assembly line refuses it | - |
| 阻焊 / 字符 | 绿色 / 白色 | same |
| 阻焊覆盖 | 过孔盖油, or 过孔塞油 when it is free. With Gerber files the file decides | 过孔盖油 |
| 焊盘喷镀 | **无铅喷锡. Never OSP:** the cheap assembly line refuses it | same |
| 最小孔径/外径 | hole 0.3, outer 0.45 | hole 0.3, outer 0.45 |
| Everything under 个性化服务 | default, free, 不需要 | same |
| 板上加标志 | 加嘉立创客编 (free) | same |
| 是否SMT贴片 / 钢网 | 需要 / 不需要 | same |

Sources: [assembly lines](https://www.jlc.com/portal/server_guide_30669.html), [limits](https://www.jlc.com/portal/vtechnology.html), [vias](https://www.jlc.com/portal/server_guide_4055.html).

### The form on jlcpcb.com, as filled in on 29 December 2026

| Field | Band | Head |
|---|---|---|
| Base material, layers, size, quantity | FR-4, 4, 42 x 22 mm, 5 | FR-4, 2, 26 x 21 mm, 5 |
| Product type | Industrial/Consumer electronics | same |
| Deburring/Edge rounding | No (Yes costs $0.10) | same |
| Different design, delivery format | 1, Single PCB | same |
| **PCB thickness** | **1.0 mm** | **1.0 mm** |
| Colour, silkscreen, material | Green, White, FR4 TG135 | same |
| **Surface finish** | **LeadFree HASL** | same |
| Copper | outer 1 oz, inner 0.5 oz | 1 oz |
| Specify layer sequence, stackup | No, No | - |
| Via covering | Plugged | Tented |
| Min via hole size/diameter | 0.3 mm/(0.4/0.45 mm) | same |
| Confirm Production file | Yes, and tick **"Do not confirm automatically"** | same |
| Mark on PCB | Remove Mark | same |
| PCB Assembly | on, **Economic**, Top Side, **2** pieces | same |
| Tooling holes | Added by JLCPCB (the remark keeps them away from the antenna) | Added by JLCPCB |
| Confirm Parts Placement | Yes, and tick **"Do not confirm automatically"** | same |
| Parts Selection | By Customer | same |
| Stencil | No | No |
| Product description | Research, education, DIY | same |

What to expect there:
- The site knows all 60 part kinds of the band and all 32 of the head. **Y2 (C32346) comes up not selected**, with the note that it is difficult to process. It is in stock: tick it. A fee can follow after the review.
- The assembly remark is "quoted after review": it can cost something.
- When the placement picture stays empty, reload the page. The work is saved.
- On 29 December every pin 1 and every cathode in the preview agreed with `check_directions.png`, on both boards.

Remarks, shortened to the limits of the page (assembly 500, PCB 200 characters):

> **Band, assembly:** Smallest gap between part bodies is 0.30 mm; 0402 parts stand 0.32 to 1.0 mm from the QFN chips; parts stand 0.35 mm or more from the board edge. We know this is below your recommended spacing. Please place as drawn, or tell us before you start. U4 (back side) stays empty, do not add it. All round pads on the back stay without parts. No replacement parts without asking us first.

> **Band, PCB:** Vias covered with solder mask. Copper is 0.30 mm from the edge, keep as drawn. Antenna end of the board (first 6 mm, the end without parts): no copper pour, no fiducials, no tooling holes.

> **Head, assembly:** Smallest gap between part bodies is 0.30 mm; parts stand 0.35 mm or more from the board edge, except the USB-C socket, which stands at the edge on purpose. We know this is below your recommended spacing. Please place as drawn, or tell us before you start. The two bare 2 x 2 mm pads stay without parts. No replacement parts without asking us first.

> **Head, PCB:** Vias covered with solder mask. Copper is 0.30 mm from the board edge, please keep it as drawn.

jlc.com registers only with a phone number, also after WeChat, and did not accept a German one. jlcpcb.com takes an e-mail address and also delivers inside mainland China ([notice of July 2024](https://jlcpcb.com/news/update-vat-refund-policy-china): 8 % VAT then, check the rate).

Cart on 29 December 2026, 2 assembled sets, nothing ordered: band $8.05 + $78.28, head $6.15 + $35.92 (the $4.15 special price goes to one design per cart), together $128.40. With one $20 assembly coupon and $2.07 shipping inside Guangdong: **$110.47**, before a possible tax and review fees. Only one coupon works per order.

## Steps

1. Upload the Gerber zip, set the table above, switch on assembly.
2. Upload BOM and CPL. All parts must be found: 130 for the band (60 kinds), 57 for the head (32 kinds). **Accept no replacement** without checking it, above all for every U, Q, D, F and TH part.
3. U4 (memory chip, other side) is missing on purpose. It is soldered by hand.
4. In the preview, compare with `check_directions.png` (red dot = pin 1 or cathode). Look at all parts, and hardest at:
   - **J1** (USB-C): legs on the pads, opening over the board edge.
   - **PD1, PD2**: wide pad at the bottom. **LED1 to LED5**: cathode on the left.
   - Band: D2, D6 to D9, U1, U2, U5, U7 to U11, D10, Q9, Q10. Head: D4 to D7, U1 to U4.
5. If one part is wrong in the preview, turn it there and tell me: then the library has changed, and the others need a second look.
6. Check price, the date on the page and the address. Then decide.

## Notes for the engineer (DFM), to paste into the remark field

> Smallest gap between part bodies is 0.30 mm; 0402 parts stand 0.32 to 1.0 mm from the QFN chips; parts stand 0.35 mm or more from the board edge, copper 0.30 mm. We know this is below your recommended spacing. Please place as drawn, or tell us before you start. Vias tented. The two bare 2 x 2 mm pads on the charging head and all round pads on the back of the band stay without parts. Do not add parts for U4. No panel change to the antenna end of the band board (first 6 mm: no copper pour, no fiducials, no tooling holes).

中文: 元件本体最小间距 0.30 mm，0402 元件距 QFN 0.32 至 1.0 mm，元件距板边不小于 0.35 mm，铜距板边 0.30 mm。我们知道这小于贵司推荐间距，请按坐标贴装；如有问题请在生产前联系我们。过孔盖油。充电头上两个 2x2 mm 焊盘和手环板背面的圆形焊盘不贴件。U4 不贴。手环板天线端 6 mm 内请勿铺铜、勿加定位孔和 Mark 点。

Rails: the cheap (economic) line needs none. If the shop asks for rails anyway: only on the long sides of the band board, and ask for the price first.

## After delivery

Part A of [TESTS.md](../TESTS.md), without a cell. **Before any power: test A0, both fuses with a magnifier and a meter.** First power: 3.8 V, limit 50 mA. The head needs no program.
**Never connect the charging head while a bench supply is on J3 and J4:** the charger would push into the supply.
