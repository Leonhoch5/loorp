# Cells 402020 with a built-in 10k thermistor

**None is chosen.** No seller found gives a full data sheet for a 402020 **with** thermistor. Prices and texts from 28 December 2026. "?" = not stated.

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

**Best lead: LiPol LP402020 with thermistor.** For another cell LiPol's data sheet names a thermistor of 10 kΩ, 1 %, B 3435: exactly what the charger needs. That is **not** proof for the 402020.

**Three-wire cells without data are not acceptable.** An unknown thermistor can shift the stop by several degrees, and 150 mAh in the same size is doubtful.

## Ask before ordering

1. Drawing with the largest size **including protection board and wires**: at most 22.0 x 20.5 x 4.3 mm.
2. Thermistor: 10 kΩ ± 1 % at 25 °C, B25/85, and **where it sits**: on the cell, or only on the protection board?
3. Thermistor to minus? Colour of the third wire?
4. Highest charge current at 10 and at 40 °C. We need 60 mA.
5. Protection board: chip, overcharge 4.28 V ± 0.05, over-discharge, overcurrent, short circuit.
6. Thickness after 300 cycles.
7. IEC 62133-2 and UN 38.3 report **for this very model**, with thermistor.

## Does it fit our load?

- Charging 44 to 58 mA (C): just below 60 mA. 1 % resistors are needed.
- Discharge: usually below 1 mA. Peaks: lights 48 mA, radio 8 mA, motor perhaps 80 mA (A). Together that is above 120 mA, so **the firmware must never run motor and lights at the same time**.
- The protection board reacts to 2 to 4.5 A only. It protects against a short, not against 200 mA too much.

Sources: [LiPol](https://li-polymer-battery.com/3-7v-rechargeable-li-polymer-battery-lp402020-120mah-with-pcm-and-wires/), [LiPol, 21 mm](https://www.lipobatteries.net/product/3-7v-hot-selling-standard-lipo-batteries-lp402020-120mah-0-444wh/), [LiPol data sheet with thermistor](https://www.lipobatteries.net/wp-content/uploads/2022/01/Battery-LP602535.pdf), [LP342323](https://lipo-battery.com/130mah-lipo-battery-lp342323-3-7v-0-481wh-with-protection-circuit-10k-ntc-wires-connector-molex-51021-0300/), [Ufine](https://www.ufinebattery.com/products/3-7-v-120mah-lithium-ion-battery-402020/), [DNK](https://www.fpbattery.com/wp-content/uploads/2024/05/fpbattery-402020-3.7V-120mAh-Lithium-Polymer-Battery-Specification.pdf), [Gold Power](https://www.rechargeable-batterypack.com/sale-13751093-3-7-v-150mah-lipo-battery-402020-rechargeable-battery-pack.html), [eBay](https://www.ebay.com/itm/126223298460), [Liter Energy](https://www.amazon.co.uk/402020-Liter-Rechargeable-thermistor-smartwatch/dp/B0CXRD6HNY).
