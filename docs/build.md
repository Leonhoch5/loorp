# Build

Do the [tests](tests.md) at the steps marked **T**. Nothing is glued before the tests of part B have passed.

![All parts, from the lid to the skin plate](../branding/renders/exploded.jpg)

## Parts, for one band

| Part | Notes |
|---|---|
| The board | [ordering and sawing](../hardware/README.md). One board gives one band and one charging head |
| Cell 402020, about 120 mAh, **with protection board** | measured new at most 23.0 x 20.5 x 4.3 mm, must allow 60 mA charging. Read [the cell](cell.md) first, none is chosen yet |
| 2 film sensors MF55 103F3435, 10 kOhm, B 3435 | LCSC C394026. They measure the cell |
| Fuse BSMD0805-050-24V | LCSC C910822, in the red wire of the cell |
| Memory W25Q128JVSIQ | wide SOIC-8 (208 mil), soldered by hand on the back |
| Coin motor, 8 x 3 mm, 3 V | with wires |
| 2 contacts for the band | turned parts, page 1 of the [drawings](../case/drawings.pdf). Gold only for dry tests, see below |
| 2 spring pins, 2.0 x 6.5 mm | LCSC C2826552, for the head |
| 4 magnets N52, 4 x 2 mm, and 2 magnets 4 x 1 mm | band and head, contact cover |
| Elastic nylon strap, 20 mm, up to 1.5 mm thick | it must press the plate onto the skin, plain nylon does not |
| Clear UV resin, black silicone, skin-safe silicone, epoxy | windows, light leaks, sealing, contacts |
| Polyimide tape, soft foam 0.8 to 1 mm, thermal paste, thin wire, shrink tube | |
| SWD programmer | J-Link, or a CMSIS-DAP probe such as a Raspberry Pi Debug Probe |

**Contacts and sweat:** gold does not survive sweat with voltage on it. Before anybody wears the band for longer, contacts and pins need rhodium-ruthenium. No price was found for that yet ([audit, section 6](reports/audit.md)).

## Print

Shell, plate and head in black resin or PETG, the contact cover in TPU. Black matters: light must not get from the lamps straight into the sensors. Files: [`case/stl`](../case/stl).

Try before you put electronics in: the board has 0.25 mm of room on every side. If it is tight, file one edge, never the end with the antenna.

## Band

1. **T, A0 to A3.** Fuses, shorts, first power, all without a cell. Then solder the memory chip U4 on the back.
2. **Load the program now** ([how](first_start.md)). The pads lie under the motor later.
3. **T, the rest of part A.** Every trip has to work once.
4. Pour clear resin into the three windows of the skin plate, flush, on smooth tape. Let it cure fully.
5. Contacts and magnets go into the shell from inside, epoxy behind them: that is the seal. **Watch the poles:** the head must be pulled, turned round it must be pushed away.
6. Sensors and fuse on the cell as described in [the cell](cell.md). Tape over the cell side of the board.
7. Wires as in the picture. **Measure plus and minus of the cell first.** The cell comes last, minus goes to J4 only, never to ground: the second current limit sits between them.
8. Thermal paste on the small bridge of the skin plate, black silicone on the walls between lamps and sensors.
9. Close it without glue. **T, part B.** Only then glue plate and contacts with skin-safe silicone.

![Where the wires go](images/wiring.png)

| ![Contacts in their pocket](images/contacts.png) | ![Cover on the contacts](images/cover_on.png) |
|---|---|
| Contacts lie 0.3 mm below the surface | The cover belongs on while the band is worn |

## Charging head

1. **T, A4 to A9**, with a USB supply limited to 200 mA. The head has no processor and needs no program.
2. Spring pins flat on the two square pads, magnets with the right poles into the front.
3. Board into the lower shell, upper shell on top. The long base stays: it reaches under the pod and keeps the head off a worn band.

![Pod on its head](images/head_on_pod.png)

## Strap

Each end goes up through its slot, over the bar and back onto itself. The lid stays free. Snug, no gap to daylight under the plate.
