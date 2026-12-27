# Test plan

**Rule: a test that fails stops everything after it.** Write down every result with date and board number.

## Already done by computer

| What | Command | Result on 27 December 2026 |
|---|---|---|
| Schematic and board rules, both boards | KiCad 10, ERC and DRC with comparison | 0 errors, 0 open connections, 0 differences |
| Charging: talk, heat, metal, restarts | `make` in `firmware/tests` | pass |
| Pulse and variability on one made-up pulse shape | same | pass, at most 7 ms off. **This is the shape the code was tuned on, so it proves little** |
| Variability on six pulse shapes with breathing and slow noise | `make shapes` | typically 2 to 6 ms off, worst shape 10 ms with single conditions 20 ms too low |
| Main program of the band on stand-in parts, 13 cases | `make` | pass |
| Main program of the pack on simulated registers, 6 cases | `make DEV=...` | pass |
| Raw log with restarts | same | pass, no page lost |
| LOOPØ's own core tests | its `test_core.c` on our files | 132,578 checks, 0 failed |
| LOOPØ's own health tests | its `test_health.c` on our files | **5 of 148,535 fail**: variability at 100 beats and above, one oxygen reading. LOOPØ's own code passes all |
| Order files | made again from the boards and compared | equal |
| App calculations | `node app/test.mjs` | 16 pass |
| App with a simulated band | `python3 app/test_page.py` | pass |
| Case with both boards inside | `case/fit_check.py` | 0 collisions |
| Coils, light amplifier, battery | `sim/` | see reports |

Not possible by computer: everything below.

## 1. Before power (each board)

| Test | How | Pass |
|---|---|---|
| Look | 10x magnifier, compare with the picture | no bridges, all marks right |
| **Direction of the light sensors** | No power. Meter on millivolts, red on the wide pad of PD1, black on G, a bright lamp on the sensor | **a negative voltage**, about -0.2 to -0.5 V. Positive: PD1 and PD2 sit the wrong way round, turn both. (The diode test of the meter does not help: the amplifier has diodes of its own) |
| Shorts | Ohms: BAT+ to BAT−, 3V3 to G, VR to G | all above 1 kΩ |

## 2. First power, no cell, lab supply

| Test | How | Pass |
|---|---|---|
| Band | 3.8 V at BAT+ and BAT−, limit 50 mA | below 5 mA, 3.3 V ± 0.1 at pad 3V3 |
| Pack from USB, no cell | 5 V, limit 100 mA | 4.2 V ± 0.05 at CELL, 3.3 V at pad 3V3 |
| Flash | See first start | both programs verified |
| Pack, supply at CELL | 3.8 V, limit 300 mA, button | lights go on, below 100 mA |

## 3. Parts of the band, with the app

| Test | How | Pass |
|---|---|---|
| State of the band | App, tab Band | motion, light, memory work. Thermistor within 2 °C of a room thermometer |
| Light signal | Finger on the windows, oscilloscope at pad PPG | pulses below 3.0 V, no flat tops |
| Noise | App, "Noise in the light", arm still | below 5 % good, 5 to 10 % usable, above: no variability |
| Sleep current | Supply in µA range, 10 minutes, no phone | mean below 350 µA. Above 600 µA: find out why |

## 4. Charging on the table, never on the wrist

Thermocouples at: cell, charger chip U2, skin plate, pack coil. A fireproof base, somebody present, no cell older than a year.

| Test | How | Pass |
|---|---|---|
| Voltage at pad VR | Pack on, 10 minutes | 4.6 to 5.5 V, never above 8.4 V |
| Charger really stops | Oscilloscope at VR or current probe | current falls to 0 several times every 0.6 s |
| Full charge, 25 °C room | Record all four temperatures | cell below 42, skin plate below 41, pack outside below 45 °C. Ends by itself at 4.15 to 4.22 V |
| The same at 35 °C | Warm box | same limits, or it slows down or stops by itself |
| Thermistor pulled off | During a charge, with and without a calibrated skin side | goes down to about 21 mA within 20 s |
| Heat stop | Hair dryer on the cell, up to 45 °C | stops within 20 s, does not start again by itself for 20 min |
| Processor stopped | Hold RST of the band on ground | after 60 s the pack is off or gives less than 66 mA |
| Metal | Coin, key, foil on the pack, 30 min each | pack never "charges", metal below 45 °C |
| Short | Lab supply 3.8 V, 4 A instead of the cell, 1 Ω behind the fuse | below 0.3 A after 10 s |
| Ten full charges | Log | no swelling, capacity still above 95 % |

## 5. Charging on the wrist

Only after all of 4. A second person present, a band that can be ripped off.

| Test | Pass |
|---|---|
| Three charges of one hour, room at 21 to 25 °C | skin plate below 40 °C, no pain, no red mark after 30 min |
| Two nights with the band, without charging | no pressure marks after 30 min |

Charging while asleep: not before 50 charges without any stop by temperature.

## 6. Radio and data

| Test | Pass |
|---|---|
| Range: band on the wrist, phone in the other hand, then 5 m away | connection holds at 5 m for 10 min, below -85 dBm at worst |
| 3 days of minutes, fetched with 5 forced interruptions | all minutes there, none twice |
| Pull the supply 20 times while it writes | log readable, at most 1 minute lost each time |
| 100 connects and disconnects | works every time |
| Two people, one band, handed over 5 times | no minute at the wrong person |
| Update over the radio, once with the power cut | old or new firmware runs, never none |

## 7. Is it right?

Compare with a chest strap that gives beat intervals, for example a Polar H10. At least 5 people with different skin and arms.

| Test | Pass |
|---|---|
| Sitting still, 10 min | pulse within 3 of the strap for 95 % of the time |
| Night, 6 h or more | resting pulse within 2. Variability: mean within 5 ms, single minutes within 10 ms for 90 % |
| Walking and running | write down how often there is no value and how often a wrong one. Wrong ones below 5 % |
| Steps, 500 counted | 450 to 550 |
| Sleep, one week against a diary | start and end within 30 min |

In simulation the variability misses this goal for some pulse shapes. **If it misses it here, do not show it.** The next step is then more light per reading (`adc_on` in `afe.c`), and after that a ready-made optical chip.

## 8. Time

| Test | Pass |
|---|---|
| Three full battery runs | 8 days or more, below 80 % spread between them explained |
| 4 weeks of wearing, 2 people | no restart without a reason (app, "Restarts"), no loose strap bar, no skin problem |
| 500 times pack on and off | still clicks, no crack |

## Order

1 and 2 on the first day. 3 and 4 in the first week, before any glue. Then 6, then 5, then 7 and 8.
