# Battery and charging report

**All of this is calculated. Nothing was measured.** The script is `sim/battery.py`; change its numbers and run it again. D = data sheet, C = calculated from the firmware, A = assumption.

## What the band uses

Normal day: worn 95 % of the time, green light at level 3 of 7, no phone nearby.

| Part | Average | From |
|---|---|---|
| Pulse light, three green LEDs | 53 µA | C, 21 mA for 105 µs, 25 times a second |
| Processor while the light is measured | 56 µA | D 7.4 mA, C 0.28 ms each time |
| Looking for the pack, 5 times a second | 4 µA | C. Was missing here, and was 14 µA before the review |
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

The script gives 342 µA for V0.1. V0.2 saves 80 µA of that in the firmware alone: faster pulse search, larger erase blocks, fewer tap requests, a shorter look for the pack.

## Faster measuring

| Readings a second | Average | Days, normal |
|---|---|---|
| 25 (chosen) | 262 µA | 17 |
| 50 | 391 µA | 11 |
| 100 | 649 µA | 7 |

In simulation, 25 readings are enough: without noise the variability is 1.4 to 1.7 ms too low with one pulse shape. The shape of the pulse matters more (REVIEW, R4). Noise is what spoils it, and more light per reading fights noise more cheaply than more readings.

## Charging

| | Value | From |
|---|---|---|
| Current into the band | 51 mA, 21 mA when warm, nearly full or without a thermometer | D |
| Time for a full charge | about 3.3 h, or 6 h at the slow rate | C |
| From pack cell to band cell | about 50 % (coil to charger alone 60 to 76 %) | C |
| Pack | 350 mAh, enough for 1.3 charges | C |
| Heat in the band at 51 mA | 0.11 W: diodes 38, coil 21, charger 54 mW | C |
| Heat in the pack | 0.08 to 0.12 W | C |
| Warming on the wrist | about 4 to 5 °C on average in free air, **about 8 °C under a blanket**, single spots more | A, 10 and 5 W/m²K |

### What protects what

| Danger | First protection | Second protection |
|---|---|---|
| Band cell too full | Charger stops at 4.2 V | Protection board of the cell. **Never leave it out** |
| Cell too hot or too cold | Thermistor: stop above 42 and below 5 °C | Rise of more than 8 °C since the start stops it, even without a thermistor. Without a working thermistor it is never fast |
| Skin too hot | Stop above 41 °C, slow above 38.5 °C, once calibrated | Pack stops when its own board is above 50 °C |
| Band's processor hangs | Pack hears nothing and switches off after 3 s | Watchdog, 4 s |
| Pack's processor hangs | Watchdog, 2 s | Zener diode keeps the band at 8.2 V, below the charger's limit of 10 V |
| Short circuit in the pack | Resettable fuse, trips at 1 A | Protection board of the cell |
| Metal on the pack | Coil search tells it from a band (simulation) | Pack ends after 10 min and at 66 mA |
| Charging that never ends | Pack stops after 8 h, until the band was taken off or the button pressed | |

Open: the thermistor sits on the cell and the diode near the skin. A hot spot between them, for example at the charger chip, is not seen by either.

Under a blanket the calculated warming reaches the limits: 33 °C skin and 8 °C more is 41 °C. Expect slow charging or stops there. So do not charge in bed.

**Not for use on the wrist until tests 4 and 5 in [TESTS.md](TESTS.md) have passed.**
