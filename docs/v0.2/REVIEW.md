# Review of our own V0.2

27 December 2026. Checked: everything between `ef355ec` (V0.1) and `ffee11a` (first V0.2), against the files, not against the reports.

**Verdict: the first V0.2 was only partly correct. It must not be used.** Its band could restart every 4 seconds, and some of its claims were too good. Version 0.2.1 replaces it. It is good enough for tests on the bench, not for charging on the wrist.

| Label | Meaning |
|---|---|
| VERIFIED | read in the source, a data sheet or a supplier page, or a program was run on the real file |
| CALCULATED | arithmetic from stated values |
| SIMULATED | the real program ran on made-up signals or stand-in parts |
| ASSUMED | our own choice or estimate |
| UNTESTED | nobody has tried it |
| UNKNOWN | cannot be found out from here |

**Nothing has the label "measured". No board exists.**

## Mistakes found

| # | Severity | What was wrong | From | Now | Label |
|---|---|---|---|---|---|
| R1 | critical | **The band could restart every 4 s.** If the light thread ran just after the main loop read the clock, a subtraction went below zero and the watchdog was not fed | V0.2 | corrected. The old program fails the new test, the new one passes | SIMULATED |
| R2 | high | **No pulse below 50 beats while breathing deeply.** With a breathing wave half as high as the pulse, only 41 % of the readings at 45 beats were right. That is exactly sleep | V0.1 | corrected: 100 %. With a wave as high as the pulse 97 to 98 % (before 33 %). Price: noise alone looks like a pulse in 0.15 % of the time (before 0.01 %), drift and noise in 1.7 % (before 6.5 %), 8 s at most | SIMULATED |
| R3 | high | **After an empty cell the clock was days behind but counted as right** (47.8 h after 2 days). Minutes got wrong dates | V0.2 | corrected | SIMULATED |
| R4 | high | **"Variability at most 7 ms off" was circular.** It was tested with the pulse shape it was tuned on | V0.2 | claim withdrawn, real range below. Not solved | SIMULATED |
| R5 | medium | "0 % noise" was shown when nothing had been measured | V0.2 | "not known" | SIMULATED |
| R6 | medium | A dropout of the charging voltage for a moment deleted the heat stop | V0.2 | remembered for 2 minutes | SIMULATED |
| R7 | medium | The 8 hour limit was only a break of 20 minutes | V0.2 | off until the band was taken off or the button pressed | SIMULATED |
| R8 | medium | Guide: "without a thermistor it stays slow". Program: a torn thermistor still charged fast if the skin side was calibrated | V0.2 | fast only with a working thermistor | SIMULATED |
| R9 | low | The pack noticed USB and heat up to 20 s late after a nap | V0.2 | at once | SIMULATED |
| R10 | medium | A real band could be given to the made-up person of the app | V0.2 | blocked | SIMULATED |
| R11 | low | Two bands on one person counted steps and load twice | V0.2 | each minute once | SIMULATED |
| R12 | medium | Only LOOPØ's core tests were run. Of its health tests 5 of 148,535 fail with loorp, 3 of them already in V0.1: variability at 100 beats and above reads low or is missing, one of 160 oxygen readings gives up | V0.1 and V0.2 | documented, not changed: it is meant for rest | SIMULATED |
| R13 | low | The battery table missed the look for the pack, 14 µA | V0.2 | added, and cut to 4 µA | CALCULATED |

## Variability, the real range

Real program, six made-up pulse shapes, 45 to 75 beats, true values of about 10 to 60 ms, with breathing and partly slow noise. `make shapes` in `firmware/tests`.

| Pulse shape | Minutes used | Typical error (rms) | Mean error per condition |
|---|---|---|---|
| Fixed length | 73 to 100 % | 2 to 3 ms | -4 to +5 ms |
| Fast rise | 68 to 76 % | 3 to 4 ms | -5 to +7 ms |
| Sharp with notch | 45 to 77 % | 4 to 6 ms | -6 to +12 ms |
| Broad, double | 100 % | 4 to 5 ms | -10 to +7 ms |
| Round | 95 to 100 % | 3 ms | -6 to +4 ms |
| Stretches with the beat | 72 to 100 % | 10 ms | -20 to +5 ms |

The last shape is probably too strict, because a real pulse stretches only partly with the beat (ASSUMED). The noise levels, 2 to 8 % of the pulse, are ASSUMED too. V0.1 was better at low noise and with the last shape (rms 6 to 7 ms), worse with sharp pulses and much noise (102 of 360 minutes more than 10 ms off, now 7 of 219).

## Calculated again

| What | How | Result | Before |
|---|---|---|---|
| Charging current | 1000 V / (33k parallel 47k) and 1000 V / 47k | 51.6 and 21.3 mA | same |
| Full charge | 96 mAh / 51 mA + 24 mAh / 21 mA | 1.9 + 1.1 = 3.0 h at least | 3.3 h stays |
| Charges from the pack | 350 mAh x 3.7 V x 0.9 / (120 mAh x 3.85 V / 0.5) | 1.26 | 1.3 |
| Heat in the band | diodes 2 x 0.37 V x 51 mA, charger 1.05 V x 51 mA, coil 21 mW | 113 mW | same |
| Warming, free air | 113 mW / (10 W/m²K x 22.6 cm²); both together 210 mW on 52 cm² | 5.0 and 4.0 °C | 3 to 5 |
| **Warming under a blanket** | the same with 5 W/m²K | **8 °C: reaches the limits** | not mentioned |
| Stop level at the charger chip | 3.3 V x 47 / 80 | 1.94 V, **below** its switch-off level of 3.4 to 3.6 V | "it must stop" |
| Battery | sum of 15 consumers / (120 mAh x 0.88) | 262 µA, 17 days; bad case 8.5 | 258, 17, 9 |
| Memory chip wear | raw log: 24 x 365 / 15.4 h; minute log: each 73 days | 570 and 5 erases a year of 100,000 | not stated |
| Program size | build log | 97 % of the update area, 82 to 89 % of the memory | 96.8 % |
| JLCPCB bill | own script from the part list and price table: 2 + 8.18 + 1.53 + 5 x 3.07 + 0.74 + 18.19 + 2 | $47.99 | same |
| Spare parts JLCPCB adds | 10 of the cheapest, 2 of the others | $1 to 6, ASSUMED | $1 to 2 |

## Checked and right

| What | Label |
|---|---|
| Both boards: 0 errors in schematic and board rules, 0 differences | VERIFIED |
| Order files are equal to a fresh export of the boards | VERIFIED |
| The four files to flash come from this source. Update file: hash and signature right, same content in `band_with_update.hex` | VERIFIED |
| "Preferred" parts are free of the $3 fee on the Economic line | VERIFIED, JLCPCB's help page |
| Processor 7.4 mA, radio 16.6 and 11.7 mA with the linear regulator | VERIFIED, Nordic |
| Pack: the charger's CE pin takes normal logic levels, 2.5 V is enough; TEMP on ground switches its own thermometer off, so the processor's must do it | VERIFIED, maker's data sheet. No exact levels given |
| Case and boards do not touch | SIMULATED |

## Limits that are only our choice

ASSUMED, without a source for this device: 41 °C skin, 42 °C cell, 38.5 °C slow, 8 °C rise, 50 °C pack, 8 h, 66 mA, noise limit of the variability, 7 nights for recovery and its steps, all pass limits in TESTS.

## Still open

1. **Direction of the light sensors**: UNKNOWN. Wrong means no pulse at all.
2. **Does the charger chip really stop at 1.94 V?** UNKNOWN. If not, the pack does not charge, which is the safe side.
3. Heat at the skin, single hot spots, metal on the pack: UNTESTED.
4. Strength of the pulse signal, antenna, battery life, water: UNTESTED.
5. JLCPCB's preview, shipping, duty: ASSUMED until the cart shows them.

## Recommendation

- First V0.2 (`ffee11a`): **reject**.
- V0.2.1: **test further**, on the bench only, in the order of [TESTS.md](TESTS.md). Do not order before point 1 is settled.
- Charging on the wrist: **no**, until tests 4 and 5 have passed.
