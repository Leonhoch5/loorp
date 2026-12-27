# 3. First start

## Flash

Band, pads on the back: IO, CK, RST, 3V3, G. Pack, pads along the edge from left to right: IO, CK, RS, 3V3, G, TX. Connect IO, CK, G and 3V3 of the probe. A new nRF52832 can be locked, so erase it first.

```
pyocd erase --chip -t nrf52832
pyocd flash -t nrf52832 firmware/ready-to-flash/band.hex

pyocd pack install stm32f030f4
pyocd flash -t stm32f030f4 firmware/ready-to-flash/pack.hex
```

| File | For |
|---|---|
| `band.hex` | the normal start |
| `band_with_update.hex` | the band with wireless updates |
| `band_update.bin` | the update file for it, sent with the phone app nRF Connect Device Manager |
| `pack.hex` | the pack |

The private key that signs the updates is not in this project. A band flashed with `band_with_update.hex` from here only takes updates that the owner of this project has signed. To make your own updates, use [your own key](../firmware/keys/README.md) and build again. `band.hex` takes no wireless updates.

## Test, in this order

1. Band on a lab supply at 3.8 V, limited to 100 mA, instead of the cell. After the start it should draw well under 1 mA on average.
2. Open `app/loorp.html` in Chrome, press "Connect the band" and pick loorp.
3. Lay a finger on the windows. The green lights go on and a pulse wave appears.
4. "Buzz" tests the motor.
5. Calibrate the temperature. Before that it can be wrong by 10 °C.
6. Now solder the cell. Slide the pack on: after 1 to 5 seconds one light runs along the pack. That means the band answers.
7. **Stay with it for the whole first charge.** Feel the pod every few minutes. It may get lukewarm, not hot. Do this on the table, not on the wrist.

## Buttons and lights

- Press the pack's button: it shows its charge with 1 to 4 lights and looks for the band.
- One running light: the band is charging. A light blinking fast: pack empty or fault.
- The pack stops when the band is nearly full and looks again after 20 minutes.
- Double tap on the band stops the alarm.

## Safety

- Charging stops above 43 °C, slows down above 39 °C and does not start below 10 °C. The sensor for this sits on the skin side, not on the cell.
- If the band's processor is not running, its charger still takes 21 mA. The pack ends that after 10 minutes at most.
- The pack finds a band by the way it changes the coil. In the simulation coins and steel were never charged, and at most 92 J went into a coin. Still, keep metal off it.
- Do not use a cell that is swollen, dented or was shorted.
- Not for swimming. Not for health decisions.

## What nobody knows yet

These things can only be found out on a real one:

- **Light sensor direction** (PD1, PD2), see part 1.
- **Radio range on the wrist.** The antenna is a standard one from TI, but skin and cell detune it. C21, R7 and C22 are there to correct it.
- **Quality of the pulse signal.** The brightness of the green lights drops when the cell is below about 3.8 V.
- **Whether the charger chip really stops** when its PROG pin is pulled up. Its datasheet names two different thresholds. Test: during charging the current must fall to zero several times a second.
- **Warmth on the skin, battery life, tightness against water, how it feels.**
- **An empty band on a loosely fitting pack** may need the button pressed more than once.

## What was checked by computer

| Check | Result |
|---|---|
| KiCad rules, both boards | no errors, no open connections |
| Board and schematic match | yes |
| Case with both boards inside | no collisions |
| Charging: 3 fits, 4 cell voltages | charges, holds about 5 V, stops at about 13 mA |
| Taken off and put back, band restarts, pack switched on with band on it | charges again |
| Raw log | 15.4 hours, no lost page in 5 restarts |
| LOOPØ's core tests on the changed code | 132,578 checks, 0 failed |
