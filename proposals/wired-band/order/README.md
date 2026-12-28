# Order files for the two trial boards

**Bench prototypes, made to be tested without a battery.** Nothing is built or measured. Not for wearing, not for charging a cell: the charging program does not exist yet, and the tests in [SAFETY.md](../SAFETY.md) come first.
The production files in `hardware/` are not touched. Made by `src/order.py`.

## Settings at JLCPCB (two separate boards)

| | Band | Charging head |
|---|---|---|
| Folder | `wired_band` | `charging_head` |
| Layers | 4 | 2 |
| Size | 38 x 22 mm | 22 x 13 mm |
| Quantity | 5 | 5 |
| **Thickness** | **0.8 mm** | **1.0 mm** |
| Surface | HASL lead-free | HASL lead-free |
| Colour | green | green |
| PCB Assembly | Economic, top side, 2 pieces | Economic, top side, 2 pieces |
| Confirm parts placement | **yes** | **yes** |

Expected bill from the price list of 27 December 2026: band about $70, head about $24, together **about $94** before shipping. If the page changes to "Standard" assembly, stop: it costs much more.

U4 (memory chip, back side) is left out on purpose. It is soldered by hand.

## Directions of the parts

JLCPCB counts angles differently from KiCad, and the difference belongs to the single part number. The angles for the AO3401A (band Q6, Q7, head Q1), the 8-pin SOIC chips and the band's U1 follow what other people report. **All others are guesses.** Compare every part with `check_directions.png` in the preview: the red dot is pin 1, or the cathode. The most important ones: **U1, U2, U5, U7, U8, U9, PD1, PD2, J1, U6**. Turn what is wrong.

## Checked for this order

| What | Result |
|---|---|
| Rule check, both boards | 0 errors, 0 open connections, board and schematic agree |
| U8 SN74HCS74BQA | pin list agrees with TI's data sheet; pads (0.25 x 0.83, pitch 0.5) cover TI's (0.25 x 0.6) |
| U9 LM393B, DDF case | pin list agrees; pads (0.5 x 1.33, pitch 0.65) cover TI's (0.45 x 1.05) |
| Lists against each other | same 106 and 20 parts in both lists, none twice |
| Light sensor | **changed in this order only: BPW34S-Z (C67891) instead of PD70-01C (C131196).** The drawing of the PD70-01C could not be read, so its direction stays unknown. The footprint was drawn for the BPW34S; its data sheet says the case mark is the cathode. About $3 more |
| Stock | 27 December: lowest BPW34S-Z 1355, MMA8452Q 2326, BQ21040 2627 |

**Not checked:** JLCPCB's preview, today's stock, delivery to an address in China, antenna tuning, everything electrical.

## Tests without a battery

1. No power: look for shorts. BAT+ to BAT-, 3V3 to G: above 1 kOhm.
2. Bench supply at **3.8 V, limit 50 mA**, on BAT+ and BAT-. Watch the polarity: there is no protection against swapped wires.
3. Measure 3V3. Then connect the programmer.
4. **Never connect the charging head while the bench supply is on BAT+ and BAT-.** The charger would push into the supply.
5. The band firmware in this repository was written for the other board. Sensors, lights and radio use the same pins; pins 21, 37, 39, 41 and 42 have new jobs. It has not been tried on this board. Charging stays off without the new program (ARM is held low by R24).
