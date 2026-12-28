# The cell

**The board no longer needs a cell with a built-in thermistor.** Two separate beads are glued to any 402020 cell. That opens the choice to ordinary two-wire cells with a data sheet. No cell has been bought or measured.

## Choice

| | First choice: **DNK 402020** | Second: **LiPol LP402020** |
|---|---|---|
| Papers found | data sheet (file A/FP2020-2287) with drawing, limits and protection values. Marked as preliminary | product page. Its own data sheet could not be opened from here |
| Size | 22 x 20 x 4 mm, length 22 ± 1 | 4.0 x 20 x 20, on another page 21. No tolerance |
| Largest size we can take | **23.0 x 20.5 x 4.3 mm** (0 collisions, C) | same |
| Capacity | 120 mAh | 120 mAh |
| Charging current | 24 mA advised, **60 mA at most** | 60 mA at most |
| We charge with | 44 to 58 mA (C) | same |
| Charging temperature | 0 to 45 °C. We: 5 to 34 °C, hardware stop at 37.7 | not stated |
| Discharge | 120 mA steady, 360 mA for 10 ms. We: lights 48 mA in flashes of 0.1 ms, motor 80 mA (A) | 120 mA |
| Protection board | 4.275 ± 0.05 V, 2.5 ± 0.05 V, 3 to 5 A, short circuit | yes, values not stated |
| Certificates | "please consult sales" | a picture named IEC 62133, UN 38.3 |
| Smallest order | not stated, ask for samples | 5 pieces |
| Delivery | **not confirmed** | **not confirmed** |

58 mA is close to the 60 mA limit and more than the 24 mA advised. It costs some lifetime. For a gentler charge change R25 from 10k to 15k: about 34 mA, 3.5 h. The board stays the same.

**Still open before buying:** thickness with tolerance, width of the protection board, UN 38.3 and IEC 62133 reports for this very model, price and date. Do not buy by the name "402020" alone: sellers give 20, 21, 22 and 22.5 mm for it, and 150 mAh in this size is doubtful.

## Beads and fuse

| Part | What | JLCPCB / LCSC no. |
|---|---|---|
| Two beads | Murata NXFT15XH103FEAB050: 10 k ± 1 %, B25/85 3434 K, thin wires 50 mm | C17314387, 2,940 in the list of 27 December |
| Same, cheaper, thicker | MF52D 103F3435 | C394023 |
| Fuse in the red wire | BSMD0805-050-24V, 0.5 A, trips at 1 A | C910822, also on the head board |

1. Bead 1 (J7, J8) in the middle of the flat side, bead 2 (J9, J8) at the end far from the motor. Thermal glue, then polyimide tape over both. Check that they cannot be pulled off.
2. The fuse goes in line into the red wire, 5 mm from the cell, in shrink tube. It ends a fault of 1 to 3 A, which the protection board of the cell does not see.
3. Never bend, press or heat the pouch. Above the cell stays 0.4 mm or more for swelling.

## All cells looked at

| | LiPol LP402020 | Ufine 402020 | DNK 402020 | Gold Power LP402020 | Three-wire "402020" (eBay, Liter Energy) |
|---|---|---|---|---|---|
| Size, mm | 4.0 x 20 x 20, on another page 21 | ? | 402020 | 4 x 20 x **22.5** | 4 x 20 x 20, others 4 x 20 x 22 ± 0.5 |
| Capacity | 120 mAh | 120 mAh | 120 mAh | 150, further down 120 | 150 (claimed) |
| Charge, highest | **60 mA** | 120 mA, usual 24 | 60 mA (0.5C) | 100 mA | ? |
| Discharge, steady | 120 mA | 120 mA | 120 mA, 360 for 10 ms | 100 mA | "1C" or "5C" |
| Protection board | yes | yes, 4.28 V ± 0.025 | yes, 4.275 V ± 0.05 | ? | eBay ?, Liter yes |
| Thermistor | **10k on request** | no | ? | ? | yes, **value and B not stated** |
| Charging temperature | ? on this page | 0 to 45 °C | 0 to 45 °C | 0 to 45 °C | ? |
| Papers | picture names IEC 62133, UN 38.3 | MSDS | ? | IEC 62133, UN 38.3 stated | none |
| Smallest order | **5 pieces** | ? | ? | 2,000 or 5,000 | 1 or 2, $3.45 each |
| Fits the pod (22.0 x 20.5 x 4.3) | yes, if really up to 21 | ? | ? | **no** | only the short ones |

Also seen: LiPol LP342323, 130 mAh with 10k thermistor, but 23 mm wide: does not fit.

Sources: [LiPol](https://li-polymer-battery.com/3-7v-rechargeable-li-polymer-battery-lp402020-120mah-with-pcm-and-wires/), [LiPol, 21 mm](https://www.lipobatteries.net/product/3-7v-hot-selling-standard-lipo-batteries-lp402020-120mah-0-444wh/), [LiPol data sheet with thermistor](https://www.lipobatteries.net/wp-content/uploads/2022/01/Battery-LP602535.pdf), [LP342323](https://lipo-battery.com/130mah-lipo-battery-lp342323-3-7v-0-481wh-with-protection-circuit-10k-ntc-wires-connector-molex-51021-0300/), [Ufine](https://www.ufinebattery.com/products/3-7-v-120mah-lithium-ion-battery-402020/), [DNK](https://www.fpbattery.com/wp-content/uploads/2024/05/fpbattery-402020-3.7V-120mAh-Lithium-Polymer-Battery-Specification.pdf), [Gold Power](https://www.rechargeable-batterypack.com/sale-13751093-3-7-v-150mah-lipo-battery-402020-rechargeable-battery-pack.html), [eBay](https://www.ebay.com/itm/126223298460), [Liter Energy](https://www.amazon.co.uk/402020-Liter-Rechargeable-thermistor-smartwatch/dp/B0CXRD6HNY).
