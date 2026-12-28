# Charging safety

28 December 2026, firmware 0.2.2. **Everything here is read, calculated or simulated. Nothing was measured. Do not charge the band on the wrist, and do not order the boards yet.**

Labels as in [REVIEW.md](REVIEW.md): VERIFIED (read in the file or data sheet), CALCULATED, SIMULATED, ASSUMED, UNTESTED, UNKNOWN.

## 1. Can the charging path be cut without the talk between band and pack?

| Barrier | Needs the talk? | Needs a program? | What it does | Label |
|---|---|---|---|---|
| Band pulls CHG_CTL up | no | yes, the band's | U2 should stop. **Its data sheet does not promise it at our 1.9 V** | UNKNOWN |
| Band tests U2 at every start of a charge | no | yes, the band's | No rise of the voltage when told to stop: no charging, reason 8 | SIMULATED |
| Pack hears no word for 3 s | silence is enough | yes, the pack's | Coil off, 8 short tries, then off for good | SIMULATED |
| Pack: 10 minutes for an empty band, once per laying on | no | yes, the pack's | Then off for good | SIMULATED |
| Pack: watchdog with its own oscillator | no | no | Program hangs: reset within about 2 s, coil off, stays off until the button is pressed | SIMULATED |
| Pack: C8 in front of Q1 | no | no | A stuck gate signal switches Q1 off (R13, D5) | VERIFIED in the circuit, UNTESTED |
| Pack: C10 in series with the coil | no | no | A shorted transistor gives no lasting direct current through the coil | VERIFIED in the circuit, UNTESTED |
| Pack: fuse F1, 0.5 A; protection boards of both cells | no | no | Short circuits and overcharge, **not heat** | VERIFIED in the circuit, UNTESTED |

**Answer: no.** No part of the band can cut the charging current without its program, and none reacts to heat by itself except U2 at about 100 °C on its own chip. The pack does stop by itself when the talk fails: a failure of the talk can no longer leave the coil on without end (longest total found: 604 s, SIMULATED). A mistake in the pack's program itself would not be caught by any hardware.

**What it needs:** a charger chip with its own thermistor input. Best found: **BQ21040** (C202311, SOT-23-6, $0.37). It stops by itself below 0 and above 45 °C, and pulling its TS pin low is a documented way to switch it off (VERIFIED, data sheet). It is a new circuit, not a swap:

- six pins, and a second thermistor of 10k only for it
- 50 mA is its smallest current in the pin table, so there is no slow rate of 21 mA
- it cuts off above about 6.6 V. Our voltage without load goes up to 8.2 V, so the start of the link must be designed again

## 2. A thermistor that has come off but still gives believable numbers

| Way to find it | Finds | Does not find | State |
|---|---|---|---|
| Open or shorted | broken wire, short | loose bead | in 0.2.2 |
| Faster than a cell can be: more than 2 °C in 10 s. The cell takes 2.5 J per degree, so 0.2 W give 0.8 °C (CALCULATED, mass ASSUMED) | bead that falls into cooler or warmer air during a charge. Then no charging until somebody has checked it and calibrated by hand, also after a restart | bead in air just as warm; bead that came off before | in 0.2.2, SIMULATED |
| More than 10 °C from the calibrated skin side | wrong values, partly shorted | a loose bead: it hangs in the same warm case | in 0.2.2, SIMULATED |
| **Warm the bead with a pulse and watch.** On the cell the heat flows away, in air it does not | loose bead, at any temperature, before the current starts | - | **needs other parts.** With our 100k at 3.3 V: 0.02 to 0.07 °C, too little to see. With 10k and 1k in series: about 0.6 °C in air against 0.15 °C on the cell (CALCULATED, heat flow ASSUMED) |
| Second thermistor on the other side of the cell | one of two loose | both loose | needs a pin and two pads |
| Cell with a thermistor built in by its maker (three wires) | cannot come off the way a glued bead can | - | needs another cell |

**Not solved.** In the test case "thermistor off, air as warm" the cell goes to 46 °C while the thermistor says 33 °C, and **charging goes on: 23.7 mAh in 32 minutes**. The test prints it as GAP and does not hide it. The way out is hardware: a cell with a built-in thermistor or the pulse method, plus the charger of section 1.

## 3. TP4054 or STC4054GR?

| Point | TP4054 (C32574), now | STC4054GR (C262930) |
|---|---|---|
| Our level at PROG, normal supply | 1.87 to 2.05 V | same |
| Level for a sure stop | 3.40 to 3.60 V in the table, 2.70 V in the text: **not reached** | 1.15 to 1.30 V: **reached** down to a supply of 2.3 V |
| Restart when the pin floats | the thresholds do not fit our use | below 0.85 V needed, we have 0.05 V |
| Slow, 47k | 21 mA nominal | 19.6 to 23.0 mA by formula. **ST promises values only for 2k and 10k** |
| Fast, 19.4k | 52 mA nominal | 47.5 to 55.7 mA by formula, same remark |
| Stability of the current loop | formula only: at most 34 pF at 47k | ST's note: **12k at most**, and for 47k its formula leaves 6.8 pF. Pin, pads and 4 mm of track are about that much (ASSUMED) |
| Input | 4 to 9 V, at most 10 V | 4.25 to 6.5 V, at most 10 V. Our 8.2 V without load is above the working range, below the damage limit |
| Supply between 1.7 and 2.2 V | not promised | not promised: PROG is only 1.0 to 1.3 V. The cell is then far below 2.9 V and gets a tenth of the current |
| Processor off or in reset | pin floats: 21 mA, no temperature control | the same |

**The STC4054GR is not proven to be a replacement.** It solves the stop and brings a doubt about stability, in exactly the range we use. Smaller resistors are no way out: 12k means 83 mA, too much for this cell. If it is used on the bench: look at PROG with an oscilloscope at 21 and 51 mA first. For a band that is worn, section 1 is the better way.

## 4. Light sensor

**Open.** The symbol sent by the owner shows pin 1 = anode, pin 2 = cathode. Our footprint has pin 1 = cathode. Numbers alone do not say how the part will lie. Needed before anything is changed: the package drawing of PD70-01C/TR7, the EasyEDA footprint of C131196 and JLCPCB's preview.

## 5. Hardware changes still needed

1. **Charger of the band** with its own thermistor input, and the start of the link designed for it. Section 1.
2. **Thermistor that cannot come off unseen**: built into the cell, or 10k with a heating pulse. Section 2.
3. **Light sensor direction.** Section 4.
4. Test pads for PROG and CHG_CTL: today they can only be reached on R3 and R4.
5. Worth considering: a thermal cut-off in the supply of the pack's coil, independent of its processor.

## 6. Tests

`make DEV=...` in `firmware/tests`. The list with inputs and results: [TESTS.md](TESTS.md).
