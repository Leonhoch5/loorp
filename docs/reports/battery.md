# Battery report

**All of this is calculated. Nothing was measured.** The script is `sim/battery.py`; change its numbers and run it again. D = data sheet, C = calculated from the firmware, A = assumption.

## What the band uses

Normal day: worn 95 % of the time, green light at level 3 of 7, no phone nearby.

| Part | Average | From |
|---|---|---|
| Pulse light, three green LEDs | 53 µA | C, 21 mA for 105 µs, 25 times a second |
| Processor while the light is measured | 56 µA | D 7.4 mA, C 0.28 ms each time |
| Looking for the charging head, 5 times a second | 4 µA | C |
| Memory chip, raw signals | 38 µA | D |
| Radio, waiting for a phone | 29 µA | D 16.6 and 11.7 mA, once every 1.1 s |
| Motion sensor | 24 µA | D |
| Processor, filters and pulse search | 22 µA | A and C |
| Motion bus, amplifier | 16 µA | C |
| Sleep of all parts, voltage divider | 11 µA | D |
| Motor and live view in the app | 9 µA | A, 5 s and 5 min a day |
| **Together** | **262 µA** | **6.3 mAh or 24 mWh a day** |

The temperature sensors are switched on for 1 ms every 10 s. That is less than 0.1 µA.

## Battery life, 120 mAh cell

| Case | Average | Days |
|---|---|---|
| Good: bright signal, new cell, phone always near | 235 µA | 20 |
| Normal | 262 µA | 17 |
| Bad: brightest light, 100 mAh left in the cell, 25 % more than calculated | 415 µA | 8.5 |

**Plan with 8 days until it has been measured.** First prototypes usually use more than calculated. For 10 days the band needs 71 mAh in the normal case. In the bad case it needs 117 mAh of a cell that has only 100 left, so 10 days are likely but not sure.

## Faster measuring

| Readings a second | Average | Days, normal |
|---|---|---|
| 25 (chosen) | 262 µA | 17 |
| 50 | 391 µA | 11 |
| 100 | 649 µA | 7 |

In simulation, 25 readings are enough: without noise the variability is 1.4 to 1.7 ms too low with one pulse shape. The shape of the pulse matters more ([review](https://github.com/Leonhoch5/loorp/blob/1abd13cd59121a09b59439ee08543b353083a76e/docs/v0.2/REVIEW.md)). Noise is what spoils it, and more light per reading fights noise more cheaply than more readings.

## Charging

From [`sim/thermal.txt`](../../sim/thermal.txt), calculated, nothing measured:

| Case | Hours from 5 % to full | Heat in the band, highest |
|---|---|---|
| Usual: 28.5 mA, 5.0 V | 4.0 | 69 mW |
| Highest current, 33 mA | 3.5 | 86 mW |
| Lowest current, 25.1 mA | 4.6 | 64 mW |
| Weak USB socket, 4.75 V | 7.3, the program stops at 6 and waits until the band was taken off | 45 mW |

What protects the cell: [safety](../safety.md).
