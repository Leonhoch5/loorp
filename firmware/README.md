# The program of the band

For the nRF52832 on the board of prototype 3.1, with Zephyr. The charging head has no processor and needs none. **It builds, and its tests pass on a computer. It has never run on a board.**

| | |
|---|---|
| `ready-to-flash/` | finished files. [Which one, and how](../docs/first_start.md) |
| `band/` | drivers, Bluetooth, main loop. `charge.c` decides when the cell may charge, `power.c` connects it to the pins, `afe.c` is the light thread that measures everything |
| `core/` | pulse, variability, sleep, steps, log and protocol, from LOOPØ with changes. `loorp_move.*` recognises movement, [how it learned that](tests/move/README.md) |
| `boards/` | the pins |
| `tests/` | `make` runs everything that works without hardware |
| `keys/` | how to make your own key for updates |

**Build:** set up Zephyr 4 with its SDK, then `sh build.sh`, or `sh build.sh my_key.pem` for the version with updates over Bluetooth. Size: 204,032 bytes of flash (39 %), 57,836 bytes of RAM (88 %). With the boot loader 216,296 of 233,472 bytes.

## Charging, in short

Hardware protects without this program: off by default, three heat trips and a current trip with a memory, a heartbeat. The program decides **when** to charge, and only it can start the charger or release a stored fault. The heartbeat comes from the light thread, 25 calls a second, on purpose not from a timer: when that thread stops, the charger goes off within about 2 seconds.

The head takes its 5 V away for 1 ms, 7 times a second, to look at the contacts. Both sensors on the cell live from that voltage. So the program reads voltage, sensors and voltage again within 1 ms, and throws the turn away when the two voltages differ.

| Test | What it does |
|---|---|
| `test_charge.c` | the decisions alone, 36 checks |
| `test_wired.c` | the real measuring thread and the decisions on a made-up board with its head, 16 cases, one of them three hours without a break |
| `test_main.c` | the real main loop: nights, restarts, empty cell, dead parts |
| `test_hrv.c`, `test_raw.c`, `test_move.c` | variability, raw log, movement |

learning the repo now.