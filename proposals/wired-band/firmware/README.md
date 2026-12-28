# Program for the prototype 3 board

| File | What |
|---|---|
| `charge.c`, `charge.h` | decides when the band may charge. No hardware calls |
| `test_charge.c` | 36 cases against a small model of the board: `gcc -O2 test_charge.c charge.c -lm && ./a.out` |
| `power.c`, `trial.patch` | connect it to the band program in `firmware/`, which itself stays unchanged |
| `build.sh` | copies `firmware/`, applies the patch, tests, builds |
| `band_trial3.hex` | the result, for the SWD pads IO, CK, G, 3V3 |

**It builds, and the charging logic passes its tests on a PC. It has never run on a board.** Pins: ARM P0.18, FAULT P0.27, FCLR_N P0.26, CHG_N P0.25. Only for the 42 x 22 mm board of prototype 3 (it also runs on the 40 x 22 mm board: the pins are the same).
The pulses for the heartbeat come from the light thread, 25 calls a second, on purpose not from a timer: when that thread stops, the charger goes off.
A stored heat fault survives a restart. The owner releases it in the app with the temperature calibration (the app has no own button for it yet).
The charging head has no processor and needs no program.
