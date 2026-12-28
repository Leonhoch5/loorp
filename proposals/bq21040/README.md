# BQ21040 with latched cut-offs for the inductive band (proposal, on hold)

**Status:** drawing, calculation and simulation only. Nothing is built or measured. Production files and firmware are unchanged. **On hold:** the wired option in [charging-architecture](../charging-architecture/README.md) removes most of the problems that this proposal has to work around.

**This design is not shown to be safe for wearing.** That needs the physical tests in section 8.

Files: [band sheet](loorp_bq21040_band.pdf), [pack sheet](loorp_bq21040_pack.pdf), [parts](parts.csv), `calc.py` / [calc.txt](calc.txt), `sim.py` / [sim.txt](sim.txt), `make_schematic.py`, `check.sh`.
Marks: **V** read in a data sheet or in our code, **C** calculated, **S** simulated, **A** assumed, **U** untested.

## 1. Input voltage

The rectified voltage goes from 0 to about 8.4 V (C, clamp D5). U102 only charges between 4.45 and 6.45 V and survives 30 V (V). So 8.4 V would not break it, but it would simply stop charging.
**Solution:** a 5.0 V regulator in front, U101 TPS70950, rated for 30 V in (V). U102 then sees 4.7 to 5.1 V (C). If U101 fails short, U102 stops by its own overvoltage limit, but U3 and U104 would be above their limits: the band breaks and does not charge.
**Price of this:** more heat. 138 mW instead of 113 mW in the band, and up to 410 mW if the pack regulates to the wrong voltage (C).

## 2. Thermistor

10 kΩ, B25/85 = 3435 K, 1 %, like Semitec 103AT-2, built into the cell, between TS (pin 1) and ground. R106 = 200 kΩ and C105 = 100 nF in parallel.

| | Usual | All corners (C) |
|---|---|---|
| Hot stop | 40.5 °C | 37.5 to 44.2 °C |
| Cold stop | 0.1 °C | -1.9 to 2.5 °C |

It starts again 2 °C below the hot stop **by itself** (V). The processor stops earlier, at 5 °C, on the cold side.

## 3. When the thermistor is wrong

| Fault | U102 alone | The whole proposal |
|---|---|---|
| Open | **Without R106 it goes on charging and no longer checks the temperature** (V). With R106: "cold", stops | stops, processor locks |
| Short | stops (V) | stops, processor locks |
| Off the cell, in cooler air | **goes on** | second thermistor TH102 disagrees, locks |
| Believable but wrong value | **goes on** | found only if TH102 disagrees |
| Both loose, both in air as warm as the cell was | **goes on** | **not found.** The built-in thermistor makes this unlikely, not impossible |

237 kΩ, the usual value for R106, misses the limit in the worst corner: 1.56 V, and the dangerous mode starts at 1.55 V (C). So 200 kΩ.

## 4. What protects what

| Heat | Part | Own hardware? | Stays off? |
|---|---|---|---|
| Cell | U102 with the built-in thermistor | yes | **no** |
| Cell | processor with TH102 | no | yes |
| Receiver, regulator | U104, 60 °C on the board | yes | yes |
| Skin side | U105 with TH101 on the skin plate, 39.2 to 42.4 °C | yes | yes |
| Coil field, metal on the pack | **nothing in the band.** Pack sheet, 41.4 to 45.7 °C at the coil | yes | yes, until the button is pressed |

The BQ21040 solves only the first line. Its own chip limit is 125 °C and does not help the skin.

## 5. Is a separate cut-off in the coil path needed?

**Yes.** The band can stop taking power, but it cannot stop the field. With the coil stuck on, the band still gets 127 to 301 mW with its charger off (C). The pack sheet adds Q201 in the supply of the coil. A thermistor on the coil opens it, and only the button closes it again; the processor cannot.

## 6. The 10-minute revival

It must go. Today an empty band is charged for up to 10 minutes while nobody knows its temperature (V, `PK_WAKE` in `loorp_talk.c`). In the proposal the processor runs from the pack through D101, so it measures **before** Q103 can close. An empty cell gets about 10 mA from U102, with the temperature checked all the time.
Until then, today's hardware can only refuse: without the revival mode an empty band stays empty.

## 7. Charging starts again after a heat stop

**There is no 30 °C limit in the code.** 30 °C was only the value in our test. The band forgets the reason after 2 minutes without the pack, the pack asks again after 20 minutes, and then **anything up to 42.0 °C is accepted**. There is no gap between stop and start (V).

| Test with today's firmware (S) | Result |
|---|---|
| Cell stays at 41.8 °C after a stop at 42 °C | 6.2 mAh more within 28 minutes |
| Faulty cell that warms itself while charging | **9 heat stops and 111 mAh in 8 hours**, nobody is told |

**A latched fault is safer.** Proposed rule:

| Event | Reaction |
|---|---|
| Laid on while too hot or cold | wait, no fault, start 5 °C inside the limit |
| Heat stop **during** charging | locked until somebody confirms it in the app **and** the cell is below 35 °C |
| Second heat stop within a week, or any sensor fault | locked until the band has been checked |

Latch U103 starts "off" after every power loss. A trip clears it. If the processor stops, the heartbeat ends and Q103 opens after 93 ms (S), 152 ms at most (C).

## 8. Physical tests before anybody wears it

1. VRECT, V5 and VCHG at every pack position, 3.3 to 4.2 V pack cell, band laid on and pulled off 100 times.
2. TS trip points with a decade resistor; TS open and shorted while charging.
3. Thermocouples on cell, U101, U102, D5, coil, skin plate, at 25 and 35 °C, free and under a blanket, for 3 h.
4. Pack coil forced on: band with charger off, coin on the pack, 1 h each. Q201 must open.
5. Program stopped with the debugger while charging: current must be gone within 0.2 s.
6. Every single part of the trip chain open and shorted, one after the other.
7. LM393 while its supply rises: must not clear or set the latch wrongly (**unknown**: not specified below 2 V).
8. Empty cells at 0, 2.0, 2.5 and 3.0 V.
9. TH101, TH102 and the built-in thermistor pulled off in warm air.
10. Leakage of D103 and of U102 into the cell with charging off.

Not known: if 50 more parts fit on the 36 x 22 mm band board. Extra cost: about $10 per device ([costs](../charging-architecture/costs.json)).

**Data sheets:** [BQ21040](https://www.ti.com/lit/ds/symlink/bq21040.pdf) (tables: absolute maximum ratings, recommended operating conditions, electrical characteristics; text: TS pin), [TPS709](https://www.ti.com/lit/ds/symlink/tps709-q1.pdf), [TMP302](https://www.ti.com/lit/ds/symlink/tmp302.pdf), [SN74HCS74](https://www.ti.com/lit/gpn/sn74hcs74), [103AT-2](https://atcsemitec.co.uk/wp-content/uploads/2018/02/Semitec-AT-2-Series-NTC-Thermistors.pdf), [cell 402020](https://www.fpbattery.com/wp-content/uploads/2024/05/fpbattery-402020-3.7V-120mAh-Lithium-Polymer-Battery-Specification.pdf).
