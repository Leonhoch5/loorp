# Technical audit

**Status after the work: see the last column.** The findings are as they were written before any change. A second look at this work found mistakes in it, some of them serious: see [REVIEW.md](REVIEW.md). The statuses below are corrected.

Audited: commit `ef355ec` (called "1.0" there, treated as V0.1 here). Date: 27 December 2026.

**Nobody has built this design. Nothing here is a measurement on hardware.** Each number is marked: **C** calculated or simulated, **D** from a datasheet or supplier page, **A** an assumption.

Severity: **critical** = can hurt someone or makes the band useless. **high** = wrong health data, or a likely failure of the first build. **medium** = weakens it. **low** = polish.

## Result in short

The basic electrical design holds: rule checks are clean, pin assignments fit, both boards talk to each other in simulation. But it is not ready to be worn and charged. Three things matter most:

1. The only thermometer can be 10 °C wrong, and all heat limits for charging on the wrist depend on it.
2. Pulse variability is reported even when the signal is too noisy. A true 20 ms can be shown as 43 ms.
3. The motion sensor is no longer made.

## Findings

| # | Severity | What is wrong | Evidence | Correction | Cost and effect | Status |
|---|---|---|---|---|---|---|
| S1 | critical | **Heat limits rest on an uncalibrated diode.** With the 43 °C limit, charging could go on at 53 °C. | `afe.c`: diode D7, comment "until then the error can be 10 degrees"; limits in `loorp_talk.c` | Real thermistor on the cell (hand-soldered, 2 pads), lower limits, slow charging without a trusted sensor, plus a limit on the rise since charging began | About $0.30. Slower charging when no thermistor is fitted | done, simulated |
| S2 | critical | **The pack has no temperature limit at all**, neither for its coil nor while its own cell charges | `pack.py`: TP4056 TEMP pin on ground, CE tied to USB. `pack/main.c` reads no temperature | Use the processor's built-in sensor, stop the coil when hot, and let the processor switch the charger (CE) | One resistor | done, tested on simulated registers |
| S3 | high | No fuse between pack cell and board. Only the cell's own board, typically 2 to 4 A (A), stops a short | `pack.py`: J2 goes straight to VBAT | Resettable fuse | About $0.05 | done |
| S4 | medium | Swapped cell wires destroy the board | J3/J4 and J2/J3 without protection | Meter check as a build step. A series transistor would cost space the band does not have | none | build step only |
| Q1 | high | **Variability from noisy light.** No check of the noise | Simulation (C): noise of 12 % of the pulse height turns 19.7 ms into 29.0; 20 % into 43.2, all minutes marked good | Measure the noise in the signal, take its known share out, refuse the minute when it is too large | Fewer but honest values | done, simulated. **Errors remain:** 2 to 6 ms typical, 10 ms and more for some pulse shapes, see REVIEW, R4 |
| Q2 | high | **Dropped samples are not reported.** When the LED level changes, one sample is thrown away and the beat clock slips by 40 ms | `afe.c`: `if (!bad) k_msgq_put`; `main.c` treats it as "nothing yet" | Number the samples, mark the beat as rough | none | done, simulated |
| Q3 | high | **A dead motion sensor looks like a perfectly still arm**, so moving signals count as clean | `main.c`: `moving` keeps its last value when `imu_take` fails | No variability without fresh motion data; report the fault; start the sensor again | none | done, main loop tested on stand-in parts |
| Q4 | high | **Direction of the light sensors is unproven.** The wrong way round there is no pulse at all | Everlight's drawing has no readable text; the footprint is made for Osram's BPW34S | Compare with LCSC's pinout before ordering, test before gluing. BPW34S-Z (C67891) as the safe choice, about $3 more | $0 or $3 | **open**: check before ordering, test T1 |
| Q5 | medium | Confidence in the log is that of the last second, not of the minute | `main.c`: `.confidence = v.confidence` | Mean of the minute | none | done |
| P1 | high | **The motion sensor MMA8452Q is discontinued.** JLCPCB had 2,326 left (D) | NXP: "No Longer Manufactured" | Keep it for the prototype: it is the only affordable one on the cheap assembly line. Every current 2 x 2 mm sensor needs "Standard" assembly, about $25 more. Plan the change before a second batch | none now | **open** for a second batch |
| P2 | medium | Memory chip's capacitor sits 8.9 mm away (C) | Pin 8 of U4 to C23 on the board | Turn the chip by 180 degrees, next to C24 | none | done: 2.2 mm |
| P3 | low | No way to measure the charging voltage or the light signal on the finished board | No test pads for VRECT and PPG | Two test pads on the back | none | done: pads VR and PPG |
| P4 | medium | Antenna next to motor and cell, never tuned | Motor edge is 0.7 mm from the antenna zone (C) | Matching parts are there. Must be measured | none | **open**: must be measured |
| F1 | medium | Pulse search does a slow calculation: about 330,000 cycles a second (C), a tenth of the battery | `lp0_core.c`, `ppg_rate`: two divisions per step | Same result, rewritten | About 9 % longer battery life | done. Later changed on purpose, so no longer identical: see REVIEW, R2 |
| F2 | medium | Erasing the raw log blocks the main loop for about 0.36 s | Driver knows only 4 KB and 64 KB blocks: 8 x 45 ms (D) | Let the driver read the chip's own table and use 32 KB | Also saves about 24 µA | done, compiled only |
| F3 | medium | A stuck motion bus blocks the main loop for 0.5 s at a time | `CONFIG_I2C_NRFX_TRANSFER_TIMEOUT=500` | 10 ms, then give up and retry later | none | done, compiled only |
| F4 | medium | Clock and alarm are lost at every restart; minutes then carry dates from 1970 | `main.c`: `t0` in normal memory | Keep both in memory that survives a restart, mark minutes without a clock | none | done, tested on stand-in parts. First version had a fault, REVIEW R3 |
| F5 | medium | One fault of the light front end switches it off until the next restart, and the band has no button | `lp0_safety_tick`, `light_set` | Try again a few times | none | done, tested on stand-in parts |
| F6 | low | A hanging light thread is only noticed while the light is on | Watchdog is fed by the main loop alone | Feed it only when both run | none | done. **The first version could restart the band every 4 s**, REVIEW R1 |
| F7 | low | Double tap is polled 25 times a second although the chip keeps it | `imu_double_tap` | 5 times a second | About 5 µA | done |
| F8 | medium | Update image fills 98.8 % of its slot | Build log | Smaller boot loader area | none | done: 96.8 % |
| A1 | critical for shared use | **The app stores nothing and knows no users.** Two people's data cannot be kept apart | `app/loorp_page.html`: one variable `log` | Profiles, local database, ownership of each band | Large app change | done, tested |
| A2 | high | No recovery score, no baseline, no history, no data quality shown | same | Build it, with stated limits | | done, tested |
| A3 | medium | Any band looks like any other to the app | `INFO` has no serial number | New read-only command with the chip's number | Backwards compatible | done, tested against a simulated band |
| H1 | medium | LOOPØ's scores use fixed weights "our own choice and untested" and give a number from very little data | `scores.js` | Personal ranges, minimum data, reasons shown, no false precision | | done, tested |
| H2 | medium | Sleep is "the arm did not turn for 5 minutes" | `lp0_sleep_push` | Keep it (published method), but call it an estimate and ask for a real pulse | | kept, named as an estimate |
| M1 | medium | The heat sensor under the case touches plastic, not skin | D7 behind a 1 mm wall | Name it correctly: it shows trends only | none | named correctly; calibrates itself |
| M2 | low | Memory pocket thins the plate to 0.55 mm | `case.py` | Acceptable in PETG, listed as a print check | none | print check |
| B1 | medium | Battery life was given as one number | README | Full budget with a range, see BATTERY.md | | done |
| B2 | medium | $47.97 looks like the price of the device | README | Full bill, see COST.md | | done |

## Found while working on it

| # | Severity | What | Status |
|---|---|---|---|
| N1 | medium | The amplifier was fed from a normal processor pin: up to 0.1 V lost at 0.55 mA | strong output chosen in the device tree |
| N2 | high | Beats that began in a movement counted as clean, and a strong movement hid the pulse for seconds | corrected, test added |
| N3 | medium | Raw signals were stored while the band lay on a table | only while the light is on |
| N4 | high | New app: after changing the band it could keep the serial number of the one before, and so mix two bands | found by the browser test, corrected |
| N5 | medium | The easy check for the light sensors' direction with the diode test gives a wrong all-clear, because the amplifier has diodes too | other test described, T1 |

## Checked and found in order

- Narrowest supply track of the pack, 0.15 mm at 0.26 A: warms by about 1.5 °C (C, IPC-2221). At the fuse's 1 A about 30 °C, for a short time.

- Supply capacitors of processor, radio crystal loads, reset, programming pads.
- Slow pins only (P0.22 to P0.31) next to the radio, as Nordic asks.
- Charger limits: 21 or 51 mA into a 120 mAh cell, well below 0.5 C.
- Fault "full power and nothing charging": the clamp takes 19 mW (C), voltage stays below the charger's 10 V limit (D).
- Protocol, checksums, flash logs and restart handling: LOOPØ's core tests pass on the changed code. Its health tests pass since 0.2.2, see REVIEW, R12.
- Radio access: only one paired, encrypted phone.
- Buffers: every length is checked before copying in the protocol code. No dynamic memory, so no leaks.

## Considered and not added

| Idea | Why not |
|---|---|
| Coils for the processor's power converter (about 20 % more battery life, C) | The needed 15 nH coil is not a basic part (+$3) and the basic 10 µH coils are rated 3 to 25 mA, below Nordic's 50 mA |
| 50 or 100 Hz light sampling | 17 days become 11 or 7 (C). In simulation the noise matters, not the rate: without noise, 25 Hz is 1.4 to 1.7 ms off |
| ECG, gyroscope, barometer, display | No use for the stated goal |
| Ready-made optical sensor (MAX8614x and similar) | $4 to 9 per board plus Standard assembly. The best upgrade if the discrete front end turns out too noisy |

## Plan, in this order

1. Safety: S1, S2, S3.
2. Signal honesty: Q1, Q2, Q3, Q5.
3. Board: thermistor, capacitor, test pads, fuse; new production files.
4. Firmware robustness and power: F1 to F8, A3.
5. App: A1, A2, H1, H2.
6. Documents: battery, cost, tests, ordering, known limits.
