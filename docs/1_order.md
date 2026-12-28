# 1. Order

**Stop: do not order the boards yet.** Two points are open: the charger chip and the direction of the light sensors. See [charging safety](v0.2/CHARGING_SAFETY.md).

**Read [what it really costs](v0.2/COST.md) first.** In Germany it can be cheaper and much easier to let JLCPCB solder both boards.

## Band board at JLCPCB

Upload `hardware/band/production/loorp_band_gerbers.zip`, then set:

| Setting | Value |
|---|---|
| Layers | 4 |
| Size | 36 x 22 mm |
| Quantity | 5 |
| Thickness | **0.8 mm** (the case is made for it) |
| Surface | HASL lead-free or the cheapest offered |
| Mark on PCB | "Specify position" (JLCJLCJLCJLC is on the back) |
| PCB Assembly | on, **Economic**, top side, **2 pieces** |

Then upload `loorp_band_BOM.csv` and `loorp_band_CPL.csv` from the same folder. The files in `with_memory_chip/` include the memory chip ($5.15 more for two).

U4 (memory, large 8-pin chip) is missing in the first pair of files on purpose. JLCPCB may ask about it: "do not place" is right.

### Check the preview before you pay

JLCPCB turns some parts differently from KiCad. Compare every part with [the picture](images/board_band_top.png) and correct it with the rotate button:

- **U1, U2, U3, U5, U6**: the dot marks pin 1.
- **D1 to D7 and LED1 to LED7**: the line or mark is the cathode, as in the picture.
- **PD1, PD2** (light sensors): the cathode belongs on pad 1, the wide pad at the bottom of the picture. The maker's drawing could not be read here. **Open [C131196 at LCSC](https://www.lcsc.com/product-detail/C131196.html), look at the pinout picture and compare.** The wrong way round, there is no pulse at all. If you are not sure, tick "Confirm parts placement" ($0.45) and ask, or take BPW34S-Z (C67891) instead: the board's footprint was made for it, about $3 more.

If the page switches to "Standard" assembly, stop. It costs far more. Look which part carries the note "Standard only" and replace it. On 27 December 2026 the pages of the processor, the motion sensor, the crystal and the light sensors all said "Economic and Standard". The motion sensor is no longer made. If it is sold out, stop and ask: there is no cheap replacement. The infrared LED (C965886) could not be looked up. If that one is the problem, leave out LED5: only blood oxygen is lost, and it saves $3.13.

Is there no room left in the budget? Leaving out LED5 is also the easiest saving.

## Pack board at JLCPCB

Upload `hardware/pack/production/loorp_pack_gerbers.zip`: 2 layers, 43 x 27 mm, 5 pieces, 1.6 mm. Without assembly $2. With assembly (Economic, top side, 2 pieces, `loorp_pack_BOM.csv` and `loorp_pack_CPL.csv`) $26.

## Parts to buy elsewhere

For one band and pack:

| Part | Notes |
|---|---|
| All parts of `loorp_pack_BOM.csv` | about $2.40 a set at LCSC. A shop inside the EU saves the new customs fees |
| **Thermistor, 100k, B 3950**, small glass bead with wires | the kind for 3D printers. Measures the band's cell. Without it the band is not charged |
| W25Q128JVSIQ | memory chip, wide SOIC-8 (208 mil), about $2.60 at LCSC |
| Li-ion pouch cell **402020**, about 120 mAh | **with protection board**, at most 4.0 x 20 x 20.3 mm, must allow 51 mA charging |
| Li-ion pouch cell **502530**, about 350 mAh | **with protection board**, at most 5 x 25 x 30.5 mm, must allow 255 mA charging |
| Coin vibration motor, 8 x 3 mm, 3 V | with wires |
| Enamelled copper wire, 0.2 mm and 0.3 mm | a few metres of each |
| Ferrite sheet, 0.3 mm, self-adhesive | 2 pieces of about 30 x 20 mm, the kind for wireless charging |
| Elastic strap, 20 mm wide, with a buckle | WHOOP-style knitted straps fit if they are 20 mm |
| Clear UV resin, skin-safe silicone glue, Kapton tape | windows, sealing, insulation |
| SWD programmer | J-Link, or a CMSIS-DAP probe such as a Raspberry Pi Debug Probe |

Never use a cell without a protection board. It is the last guard against overcharging.
