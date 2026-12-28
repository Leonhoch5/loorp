# 2. Build

Do the tests in [TESTS.md](v0.2/TESTS.md) at the steps marked with **T**. Nothing is glued before T4.

## Print

0.4 mm nozzle, 0.12 to 0.16 mm layers, 4 walls, 100 % infill. **PETG or ASA in black.** Not PLA: it softens in a hot car. Black matters, because light must not leak from the LEDs straight into the sensors.

| File | How it lies on the bed | Supports |
|---|---|---|
| `pod_shell` | top side down | no |
| `pod_skin_plate` | flat skin side down | no |
| `pack_base` | as it is worn, rails down | under the floor, from the bed only |
| `pack_lid` | top side down | no |
| `coil_tool_band`, `coil_tool_pack`, `coil_tool_cover` | flat | no |

Try the pack on the empty pod before you put electronics in. It should slide on stiffly and click. Too tight: scrape the rails. Too loose: scale the pack base to 99.7 % in width.

![All layers of the band](images/exploded.png)

## Wind the coils

| | Band | Pack |
|---|---|---|
| Tool | `coil_tool_band` | `coil_tool_pack` |
| Wire | 0.2 mm | 0.3 mm |
| Turns | 13, then 13 more on top, **same direction** | 12, in one layer |
| Value on its ferrite | about 52 µH | about 10 µH |

Screw or clamp the cover onto the tool, wind flat from the inside to the outside, fix with a little glue, take it off and stick it on the ferrite sheet. If you own an LC meter, measure: up to 15 % off is fine. Leave 3 cm of wire and scrape the enamel off the ends.

**The coils must face each other.** In the band the ferrite lies towards the cell and the coil towards the top. In the pack the coil lies at the bottom and the ferrite above it.

## Pack

![The open pack](images/pack_open.png)

1. Solder the small parts first, then U3 and U1, USB last. [Picture](images/board_pack_top.png), values in the [schematic](../hardware/pack/loorp_pack_schematic.pdf). Leave C11 empty. The metal pad under U1 only carries heat; at this low current it also works without solder.
2. **Before the cell goes on:** power it from USB, limited to 100 mA. There should be about 4.2 V between CELL + and −, and 3.3 V on pad 3V3.
3. **T2.** Flash it (see part 3), then solder the coil to the two COIL pads. Direction does not matter.
4. Unplug USB. Solder the cell: red to +, black to −.
5. Coil with ferrite into the base, board above it, cell on top with Kapton between, lid on.

## Band

1. **T1**, above all the direction of the light sensors. Then solder the memory chip U4: its dot belongs next to the small triangle, bottom right in [the picture](images/board_band_top.png).
2. **T2.** Flash the board while the back is still free.
3. Pour a thin layer of clear UV resin into the three windows of the skin plate, on a strip of smooth tape. Let it cure fully.
4. **This joint matters most for safety: if it comes off, the band may not notice.** Glue the thermistor with thermal glue to the narrow side of the cell, next to the motor, and solder its thin wires to the two NTC pads. Direction does not matter. Insulate them.
5. Solder the coil (COIL), the motor (M+, M−) and at the very end the cell (BAT+, BAT−), with wire no thicker than 0.5 mm including insulation: only half a millimetre is free between cell and board. **Check the cell's polarity twice.** There is no protection against swapped wires.
6. Cover the board's back with Kapton. Then from the top: coil, ferrite, cell and motor, board with its parts towards the skin, skin plate.
7. **T3 and T4 before you glue.** Then seal the plate and the side light slot with skin-safe silicone.

The strap runs through both slots and over the top of the pod, as on a WHOOP. The pack slides over pod and strap.
