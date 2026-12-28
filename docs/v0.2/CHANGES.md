# Every changed file, V0.1 to V0.2

V0.1 is the branch `main`, commit `ef355ec`. V0.2 is the branch `v0.2`. Nothing in V0.2 has run on real hardware. Changes of the review are at the end. "Tested" means: by a program on a computer.

## Hardware

| File | What and why | Tested | Left |
|---|---|---|---|
| `hardware/src/band.py`, `place_band.py` | Thermistor input (R21, C31, pads NTC) against wrong heat limits (S1). Test pads VR and PPG (P3). Memory chip turned, next to its capacitor (P2) | rule check | on a board |
| `hardware/src/pack.py` | Fuse F1 (S3), charger switch by the processor with R19 and R20 (S2) | rule check | on a board |
| `hardware/src/pcb.py` | Two ground pins of the processor go straight to its centre pad. Made room for routing, shorter ground | rule check | |
| `hardware/src/par.sh` | New: tries several router starts side by side | used | |
| `hardware/band/*.kicad_sch, *.kicad_pcb, *_schematic.pdf` | The changed band board, routed again | ERC, DRC, comparison: 0 errors | antenna, light direction |
| `hardware/pack/*.kicad_sch, *.kicad_pcb, *_schematic.pdf, *-lib-table` | The changed pack board, routed again. The tables also name the project's own library | ERC, DRC, comparison: 0 errors | |
| `hardware/*/production/*` | Gerbers, part lists, positions and prices, made from the new boards | made by `fab.py` from the same source | JLCPCB's preview |

## Firmware

| File | What and why | Tested | Left |
|---|---|---|---|
| `firmware/core/loorp_talk.c`, `.h` | New heat rules: cell, skin, rise since the start, slow without a trusted thermometer (S1). Pack stops when hot (S2) and after 8 h | `test_talk.c`, 9 heat cases | real heat |
| `firmware/core/lp0_health.c`, `.h` | Noise is measured, its share taken out, bad minutes refused (Q1). Beats around a movement are dropped (N2) | `test_hrv.c` | real light, real pulse shapes |
| `firmware/core/lp0_core.c`, `.h` | Pulse search about five times less work (F1). Command DIAG and flag NO_CLOCK (A3, F4) | LOOPØ's 132,578 checks | real light |
| `firmware/band/src/afe.c` | Thermistor, no lost samples (Q2), sign of life (F6) | compiled | on a board |
| `firmware/band/src/imu.c` | Notices a dead motion sensor, starts it again (Q3, F3), asks for taps less often (F7) | compiled | on a board |
| `firmware/band/src/main.c` | No variability without motion data (Q3), mean confidence (Q5), clock and alarm survive (F4), light tries again after a fault (F5), watchdog watches both threads (F6), self-calibration, DIAG, no raw signals off the arm (N3) | compiled | on a board |
| `firmware/band/src/keep.c` | New: clock and alarm in memory that a restart leaves alone (F4) | compiled; lies above the boot loader's memory | on a board |
| `firmware/band/src/power.c`, `app.h` | Pass the new temperatures on | compiled | |
| `firmware/band/prj.conf` | 32 KB erase (F2), 10 ms limit for the motion bus (F3) | compiled | on a board |
| `firmware/boards/.../loorp_band.dts` | Strong amplifier supply (N1), smaller boot area (F8) | compiled | |
| `firmware/band/CMakeLists.txt`, `VERSION` | New file; version is now 0.2, because 1.0 promised too much | compiled | |
| `firmware/pack/src/main.c` | Temperature of the board, stops coil and charging (S2) | compiled; formula checked by hand | sensor is only good to about 5 °C |
| `firmware/ready-to-flash/*` | Built from exactly this source | checksums; update signature checked | never flashed |
| `firmware/tests/test_talk.c`, `test_hrv.c` | Heat cases, noise, lost samples, movement | they are the tests | |

A band with V0.1 firmware cannot be updated by radio, because the memory areas moved. Flash it once by wire.

## App

| File | What and why | Tested | Left |
|---|---|---|---|
| `app/loorp_data.js` | New: all rules and calculations. Quality, night, own range, recovery with reasons, load, owner of a band, Apple Health (A1, A2, H1) | `test.mjs`, 15 tests | real people |
| `app/loorp_page.html` | New page: people, local database, day, trends, workouts, state of the band, saving, deleting | `test_page.py` with a simulated band | real band |
| `app/loorp.html` | Both joined with LOOPØ's kit by `build.py` | same | |
| `app/build.py` | Joins the new file too. LOOPØ's `scores.js` is no longer used: its weights were untested | used | |
| `app/test.mjs`, `test_page.py` | New tests | | |

Everything the old page could do is still there: live pulse, fetch, CSV, raw signals, buzz, alarm, oxygen, calibration, made-up data.

## Case

No file in `case/` was changed. The new boards were put into the case by `fit_check.py`: 0 collisions. The thermistor fits beside the cell, next to the motor. Print and wear must show the rest.

## Documents and calculations

| File | What |
|---|---|
| `README.md`, `docs/1_order.md`, `2_build.md`, `3_first_start.md` | Honest costs, new parts, tests as build steps, safety, app |
| `docs/v0.2/*` | Audit, battery, cost, tests, limits, protocol, iPhone, this list |
| `docs/images/*` | New boards and new app |
| `sim/battery.py` | New: the battery budget |

## Changes of the review, 0.2.0 to 0.2.1

Reasons and proofs: [REVIEW.md](REVIEW.md). Boards, order files and case were not changed.

| File | What |
|---|---|
| `firmware/band/src/main.c` | Watchdog arithmetic (R1), clock after an empty cell (R3), noise "not known" (R5) |
| `firmware/core/lp0_core.c` | Breathing is taken out before the pulse search (R2) |
| `firmware/core/lp0_health.c` | Noise "not known" (R5) |
| `firmware/core/loorp_talk.c`, `.h` | Heat is remembered (R6), 8 h really end it (R7), fast only with a thermistor (R8) |
| `firmware/pack/src/main.c` | Measures at once after a nap (R9) |
| `firmware/band/src/afe.c` | Shorter look for the pack, larger stack for the light thread |
| `firmware/band/VERSION` | 0.2.1, then 0.2.2 |
| `firmware/ready-to-flash/*` | All four built again from this source |
| `app/loorp_data.js`, `loorp_page.html`, `loorp.html` | R5, R10, R11 |
| `firmware/tests/test_main.c`, `test_pack.c`, `host/`, `host_pack/`, `study_shapes.c`, `Makefile` | New tests |
| `firmware/tests/test_talk.c`, `app/test.mjs`, `app/test_page.py` | More cases |
| `sim/battery.py` | One consumer was missing |
| `README.md`, `docs/` | Claims corrected |

## 0.2.1 to 0.2.2

Boards, order files and case were not changed.

| File | What |
|---|---|
| `firmware/core/loorp_talk.c`, `.h` | Band: says stop so that the pack can read it, then takes nothing; no charging without a believable thermistor; jump and distance checks; tests the charger chip at every start. Pack: 10 minutes for an empty band only once, gives up after 6 broken talks, needs 3 empty searches to believe that the band is gone, no lost button press |
| `firmware/band/src/power.c`, `app.h`, `main.c`, `afe.c` | Reason for refusing, kept over a restart if the thermistor jumped; temperatures every second on the pack |
| `firmware/core/lp0_health.c`, `.h` | LOOPØ's band pass in a short symmetric form; noise correction without a pulse shape; limit 150 beats again; first interval of a minute no longer counted |
| `firmware/core/lp0_core.c` | Clarity of the pulse counted as in LOOPØ |
| `firmware/tests/test_system.c`, `sys_band.c`, `sys_pack.c`, `host_sys/` | New: both programs together, 39 cases |
| `firmware/tests/test_talk.c`, `test_main.c`, `Makefile` | Charger that reacts, reasons checked, cell warms at a possible speed; targets `system` and `loopo` |
| `app/loorp_data.js`, `loorp_page.html`, `loorp.html`, `test.mjs` | Shows why charging was refused |
| `firmware/band/VERSION`, `firmware/ready-to-flash/*` | 0.2.2, all files built again |
| `docs/v0.2/CHARGING_SAFETY.md` | New |
| `README.md`, `docs/` | Wrong statements corrected, "do not order yet" |
