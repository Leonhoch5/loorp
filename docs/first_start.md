# First start

## Load the program

Pads on the back of the band: IO, CK, G, 3V3. A new nRF52832 can be locked, so erase it first. Never connect the charging head while a bench supply is on J3 and J4: the charger would push into the supply.

```
pyocd erase --chip -t nrf52832
pyocd flash -t nrf52832 firmware/ready-to-flash/band.hex
```

| File | For |
|---|---|
| `band.hex` | the normal start |
| `band_with_update.hex` | the same with updates over Bluetooth |
| `band_update.bin` | the update for it, sent with the phone app nRF Connect Device Manager |

A band flashed with `band_with_update.hex` from here only takes updates signed by the owner of this project. For your own updates use [your own key](../firmware/keys/README.md). `band.hex` takes no updates over Bluetooth. **Only for the board of prototype 3.1.** The files under the tag `v0.2-wireless` belong to another board.

## The app

Chrome or Edge, because other browsers cannot reach the band. Two ways:

- With the Claude app on the computer: install the [loorp extension](../connector/README.md) and say "open loorp".
- Without: double-click `app/loorp.html`. On an Android phone the page has to come from an address with https, for example GitHub Pages of your own copy.

Stay with one way. The browser keeps the data of each address separately. To move, use **Save everything** and **Load a saved person** under Me.

1. Add a person. Everybody has their own data.
2. Press **Connect band** and choose loorp. The band then belongs to this person. Somebody else has to take it over on purpose.
3. **Band** shows whether every part answers. That is also the best tool for the first tests.
4. Everything lives in this browser only. Save it now and then.

The skin temperature needs one calibration: leave the band off your arm and off its head next to a thermometer for half an hour, then Band, **Calibrate temperature**.

## The first charges

**On a stone plate, somebody present, never on the wrist, never in bed.** The first 20 are test B4.

| What you see | What it means |
|---|---|
| Head: no light | no band, dirty or wet contacts, or a fault. There is no 5 V on the pins |
| Head: green light | dry, healthy band found, 5 V on |
| Head: red light | too much current or hot pins. Locked until you pull the USB cable. Look for the reason first |
| App: Charging | the band sits on its head. Current flows about 2 seconds later, when it has checked itself |
| App: Charging refused | with the reason, in plain words |

A full charge takes 3.5 to 4.6 hours, up to 7 with a weak USB socket (calculated). The program stops at 6 hours, then take the band off and put it on again.

**When the safety circuit has switched off,** it stays off, also after a restart. Take the band off the head, let it cool and look at it: nothing swollen, nothing loose. Only then press **Calibrate temperature**, that allows charging again. If you do not know why it switched off, do not release it.

## Rules

- Take the band off to charge it. The shape of the head makes it hard to do otherwise, not impossible.
- Do not use a cell that is swollen, dented or was shorted.
- The cover belongs on the contacts while the band is worn.
- Not for swimming, not for health decisions, not for children.
- Before you believe a number: wear a chest strap next to it, test D3.

What the band cannot do: [limits](limits.md). What protects you, and what does not: [safety](safety.md).
