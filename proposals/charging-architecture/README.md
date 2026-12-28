# How should loorp be charged? Three ways compared

**Recommendation: B, two magnetic contacts and a USB cable.** It is the smallest band, it needs no second battery, and one hardware cut-off inside the band can stop all charging heat.

**Status:** study only, 28 December 2026. Nothing is built or measured, no production file is changed. Marks: **P** price list or shop page, **C** calculated, **S** simulated, **A** assumed, **U** untested.

> **Corrected later on 28 December 2026** by the [trial design](../wired-band/README.md). B stays the choice, but four numbers here were too good:
> the board needs 38 x 22 mm, not 36 x 22; the efficiency is 69 to 72 %, not 75 %; plan with 46 charges a year, not 21; two devices cost about $65 each in material, not $50.
> Hard gold is **not** good enough for live contacts in sweat, and the simple cable is replaced by a head that checks for water.

## Overview

| | A: USB-C in the band | **B: magnetic contacts** | C: pack, as today | C with the missing protection |
|---|---|---|---|---|
| Material per device, two built (C) | $49 | **$50** | $49 | $59 |
| Material per device, 100 built (C) | $29 | **$31** | $36 | $40 |
| Boards, assembled parts | 1, 90 | **1, 90** | 2, 122 | 2, 192 |
| Band board | about 39 x 22 mm (A) | **36 x 22 mm** (U) | 36 x 22 mm | not shown to fit |
| Pod without strap loops | about 42 x 26 x 9.1 mm (A) | **39 x 25 x 9.1 mm** (C) | 39 x 27 x 10 mm | same as C |
| Extra thing to carry | common cable | **special cable** | pack, 47 x 31 x 12 mm, and cable | same as C |
| USB to band cell (C) | 75 % | **75 %** | about 37 % | less than C |
| Full charge (C) | about 2.5 to 3.3 h | **about 2.5 to 3.3 h** | 3.3 h, or 6 h when warm | same or longer |
| Heat in the band | 61 mW | **61 mW, off the wrist** | 113 mW, on the wrist | 138 mW, on the wrist |
| Hardware can stop all charging heat | yes | **yes** | **no** | yes, with a second cut-off in the pack |
| Sweat and water | worst | **good, if sealed well** | best | best |
| Charging while worn | no | **no** | yes | yes |

For size: WHOOP 5.0 is 34.7 x 24 x 10.6 mm.

## Shared circuit for A and B

[Schematic](loorp_wired_charging.pdf), [simulation](sim.txt), [calculation](calc.txt)

```
contacts or USB-C -> fuse 0.2 A -> surge diode -> (B: wrong-way switch) -> cut-off switch -> BQ21040 -> cell
                                                                              ^                  ^
                                                      50 C switch + latch ----+                  +--- 10k thermistor on the cell
                                                      processor, second thermistor ----^
```

- 5 V from USB lies inside the 4.45 to 6.45 V window of the BQ21040. The extra regulator of the inductive design is not needed.
- The BQ21040 checks the cell temperature **by itself**, also with an empty cell and without any firmware. The blind 10-minute revival is gone.
- Second cut-off: 50 °C switch and latch. After a trip it stays off **until the cable is taken off**.
- The processor can pull the same latch. For the restart after a heat stop, use the lock rules of the [BQ21040 proposal](../bq21040/README.md), section 7.
- 50 mA (44 to 58 mA), because the 120 mAh cell allows 60 mA.

| Fault | What happens |
|---|---|
| Thermistor open or shorted | BQ21040 stops |
| Thermistor off the cell | BQ21040 does not see it. Second thermistor and processor do; the 50 °C switch is the last step. **Use a cell with a built-in thermistor** |
| BQ21040 shorted | the cell's own protection board stops overcharge; fuse limits the current |
| Firmware hangs | the BQ21040 and the 50 °C switch go on working, both without firmware |
| Cut-off switch Q7 shorted | the BQ21040 still works. The fault is hidden: test it once per device |
| Cell damaged inside | no charger can stop this. Buy cells with test papers, do not squeeze or glue them hard |

---

## A. USB-C in the band

**1. Hardware.** Waterproof 6-pin socket (IPX8 type, C783299) in the long side, two 5.1 kΩ resistors, then the shared circuit.

**2. Parts.** [parts_A.csv](parts_A.csv). Boards $1.00, assembly $20.66, electronic parts $10.66 (socket $0.82), cell $3.45, thermistors $0.60, memory $2.57, motor $1.50, strap $5, cable $2, gasket, glue and print $1.63.

**3. Size.** The socket needs 10.7 x 8.5 mm of board and a 10.9 x 5.25 mm hole with a gasket (GCT's drawing). Under the cell there is no room, and between antenna and cell there are only 8.3 mm. So the board must grow by about 3 mm, and the metal socket comes close to the antenna.

**4. Time and efficiency.** 2.4 h in our simple model, plan with up to 3.3 h. 75 %.

**5. Safety and faults.** Good temperature protection, no live metal outside.
- The open port holds sweat against its contacts all day. IPX8 counts for the socket, not for our printed case around it.
- A plug is a long lever on a very light band.
- Plugging in while wet can corrode or short the port. The charger is in the wrong place to notice that.

**6. Making it.** The socket sits on the other side than all other parts. The cheap assembly line places one side only, so it must be soldered by hand.

## B. Two magnetic contacts and a cable

**1. Hardware.** Two flat gold contacts with magnets in the long side of the pod, where the rails of the pack are today. Spring pins are only in the cable. Then the shared circuit, with a switch against swapped polarity (Q6) and a resistor (R33) that keeps the bare contacts at 0 V.

**2. Parts.** [parts_B.csv](parts_B.csv). Boards $1.00, assembly $19.11, electronic parts $9.94, cell $3.45, thermistors $0.60, memory $2.57, contact $1.50, cable $3.50, motor $1.50, strap $5, glue and print $1.50.
Offers seen: contact pairs $1.1 to 4.6, cables $2.8 to 5. In Germany expect $5 to 10 for a single cable.

**3. Size.** Same board, and the pod gets 0.85 mm thinner (no coil and ferrite) and 1.5 mm narrower (no rails). One maker states 5.7 x 3.7 mm for a contact block. The new circuit needs 116 mm² instead of 71 mm²: 71 % of the parts side would be covered. **Tight, not laid out yet.**

**4. Time and efficiency.** Same as A.

**5. Safety and faults.**

| Fault | Answer |
|---|---|
| Sweat between live contacts eats the plus contact | contacts are at 0 V without the cable; dry before charging; hard gold; no pit around them |
| Cable end lies on metal: 5 V and magnets | cable with its own short-circuit protection. **Test it before use**: the band cannot protect the cable |
| Foreign watch cable with swapped poles | Q6 blocks it (S) |
| Water behind the contacts | smooth resin part, epoxy from inside, pressure or dunk test |
| Pacemaker | magnets: keep at least 15 cm away, as the FDA advises for smart watches |
| Nickel on the skin | contacts in the side, not on the skin plate |

**6. Making it.** Everything on one board side, one part to glue in. No coils to wind, no second board with 45 parts to solder by hand.

**Cable:** a USB-C plug only gets 5 V if the cable has the right 5.1 kΩ resistor inside. A USB-A cable always works on USB-A chargers.

## C. Inductive pack, as today

**1. Hardware.** Pack: USB-C, TP4056, 350 mAh cell, STM32, half bridge, coil. Band: coil, rectifier, TP4054.

**2. Parts.** [parts_C_today.csv](parts_C_today.csv): boards $2.00, assembly $12.90, electronic parts $11.48, two cells $8.45, coils and ferrite $3, thermistor $0.30, memory $2.57, motor $1.50, strap $5, glue and print $1.50. With the missing protection: [parts_C_safer.csv](parts_C_safer.csv), about $10 more.

**3. Size.** Band 39 x 27 x 10 mm, pack 47 x 31 x 12 mm. Together 23 mm high on the wrist.

**4. Time and efficiency.** 51 mA while cool, 21 mA when warm: 3.3 to 6 h. About half of the energy is lost between the two cells, about 37 % arrives from USB.

**5. Safety and faults.** The hardest one: the heat is on the wrist, the band cannot stop the field, and today only firmware watches the temperature. After a heat stop it starts again without asking: 9 times in 8 hours in simulation.

**6. Making it.** Two boards, two coils by hand, two cells, four printed case parts instead of two.

---

## What it costs

| | A | B | C today | C safer |
|---|---|---|---|---|
| JLCPCB bill for 2 assembled bands, before shipping | $65 | $60 | $48 | $65 |
| Per device, two built | $49 | $50 | $49 | $59 |
| Per device, 100 built, without quantity discount | $29 | $31 | $36 | $40 |

Without shipping, duty, tax and your work. For two devices **delivered in Germany** I expect about $130 to 145 for B and $155 to 170 for C (A).

**So B is not cheaper than today's C for two prototypes.** Four new parts cost $3.07 setup each. B is cheaper from a small series on, and about $9 cheaper than a pack version with the same protection. **$50 per device is just reached for two, with no reserve.**

## Points, 1 (bad) to 5 (good)

My judgement from the numbers above, not a measurement.

| | A | **B** | C today |
|---|---|---|---|
| Board area and parts | 2 | **4** | 2 |
| Cost | 4 | **4** | 3 |
| Efficiency and heat | 5 | **5** | 2 |
| Cell temperature and cut-off | 5 | **5** | 2 |
| Water and sweat | 2 | **4** | 5 |
| Mechanical life | 2 | **4** | 4 |
| Size | 2 | **5** | 3 |
| Easy to build | 3 | **4** | 1 |
| Daily use, like WHOOP | 2 | **4** | 5 |
| **Sum of 45** | **27** | **39** | **27** |

## Why B

- **Safety:** all power comes through one switch inside the band. Cable off means zero power.
- **Off the wrist:** there is no charging heat on the skin when it is used as intended. The hardware cannot forbid wearing it with the cable on.
- **Like WHOOP:** WHOOP also has a wired charger for use off the wrist, 152 minutes. The special thing that gets lost is charging while you wear it. At about 17 days per charge (C) that is a gap of roughly 3 hours, about 21 times a year.

**Take A instead** if a common cable matters more than sweat, size and water. **Keep C** only if charging on the wrist is a must; then the extra $10 of protection is not optional.

## Before the design is changed

1. Buy two contact pairs and two cables. Measure size, pull force, resistance, and short the cable end with a coin and a thermometer on it.
2. Put the contacts in salt water at 0 V and at 5 V for 48 h and look at them.
3. Print one side wall with the contact glued in and dunk it 1 m deep for 30 min.
4. Find a 402020 cell with 10k thermistor and three wires, with test papers (UN 38.3, IEC 62133).
5. Lay out the board. Check the antenna with the magnets beside it.
6. Then: trip points of both cut-offs, 3 h of charging with thermocouples at 25 and 35 °C, empty cells, every single fault of the table. **Do not charge a prototype unattended before that.**

No waterproof rating may be claimed for any of the three before a test.

## Sources

- Size and charging of WHOOP 5.0: [WHOOP](https://support.whoop.com/s/article/Unlock-New-with-WHOOP-5-0?language=en_US)
- Contacts: [Sunmon](https://smeconn.com/product/custom-2-pin-pogo-pin-magnetic-connectors/), [AliExpress cable](https://www.aliexpress.us/item/3256804617824252.html?gatewayAdapt=glo2usa4itemAdapt), [CFE on corrosion](https://cfeconn.com/why-powered-pogo-pin-contacts-corrode-in-water/)
- USB-C: [GCT USB4730 drawing](https://static.chipdip.ru/lib/803/DOC044803441.pdf), [C783299](https://www.lcsc.com/product-detail/C783299.html)
- Magnets: [FDA](https://www.fda.gov/radiation-emitting-products/cell-phones/magnets-cell-phones-and-smart-watches-may-affect-pacemakers-and-other-implanted-medical-devices)
- Charger: [BQ21040](https://www.ti.com/lit/ds/symlink/bq21040.pdf), [TMP302](https://www.ti.com/lit/ds/symlink/tmp302.pdf), [SN74HCS74](https://www.ti.com/lit/gpn/sn74hcs74)
- Our own numbers: `docs/v0.2/COST.md`, `docs/v0.2/BATTERY.md`, `case/case.py`, `hardware/*/production/cost.json`, price list of 27 December 2026
