# 3. First start

## Flash

Band, pads on the back: IO, CK, RST, 3V3, G. Pack, pads along the edge from left to right: IO, CK, RS, 3V3, G, CE. Connect IO, CK, G and 3V3 of the probe. A new nRF52832 can be locked, so erase it first.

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

## The app

`app/loorp.html` runs in Chrome or Edge. On a computer a double click is enough. On an Android phone the page must come from a web address with https: switch on GitHub Pages for this project (Settings, Pages, branch) and open `/app/loorp.html` there.

1. Add a person. Each person has own data and an own range.
2. Press "Connect band" and pick loorp. The band belongs to the person who was chosen. Somebody else has to take it over on purpose.
3. The tab Band shows whether all parts answer. That is also the best tool for the first tests.
4. Data lives in this browser only. Press "Save everything" now and then.

The band calibrates its skin temperature by itself after 30 minutes on a table. If it says that the thermistor may have come off, open it and look. Only then calibrate by hand in the app and press the button on the pack: that allows charging again.

## Tests

[TESTS.md](v0.2/TESTS.md) has the order, the limits, and what to do when one fails. The three that matter most:

1. Before power: direction of the light sensors.
2. **The first ten charges on a table, with thermometers, somebody present, never on the wrist.**
3. Before you believe a number: a night next to a chest strap.

## Buttons and lights

- Press the pack's button: it shows its charge with 1 to 4 lights and looks for the band. Press it too if you switched the pack on with the band already on it.
- One running light: the band is charging. A light blinking fast: pack empty or fault.
- The pack stops when the band is nearly full and looks again after 20 minutes.
- Double tap on the band stops the alarm.

- All four lights dark except the last one, blinking, while on USB: the pack is too hot or too cold to be charged.

## Safety

- Charging the band stops when its cell is above 42 or below 5 °C, the skin side above 41 °C, or when it has warmed up by more than 8 °C. Without a working thermistor there is no charging. The app says why, in the tab Band.
- The pack stops at 50 °C on its own board, when the band falls silent, and after 8 hours. After 8 hours it stays off until you take the band off or press the button. It does not fill its own cell above 40 or below 5 °C.
- These limits were tested in simulation only. **The pack is not safe for use on the wrist until tests 4 and 5 have passed.**
- If the band's processor is not running, its charger still takes 21 mA. The pack ends that after 10 minutes at most and does not begin again until the band was taken off for 15 seconds or the button is pressed.
- Do not use a cell that is swollen, dented or was shorted. Keep metal off the pack.
- Do not charge in bed or under a blanket.
- Not for swimming. Not for health decisions. Not for children.

## Known limits

[LIMITS.md](v0.2/LIMITS.md)
