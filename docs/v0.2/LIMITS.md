# Known limits of V0.2

## Nobody has built it

Everything rests on data sheets, calculation and simulation. These points can only be settled on a real board:

- **Direction of the light sensors.** The maker's drawing could not be read. Check before ordering and before power.
- **Whether the charger chip stops** when its PROG pin is pulled up. Its data sheet names two thresholds. By its principle it must stop, and the talk with the pack needs it.
- **Radio range.** The antenna is TI's standard design but was never tuned next to skin, cell and motor.
- **Strength of the pulse signal**, and with it everything that follows. The brightness of the green lights drops when the cell is below about 3.8 V.
- **Heat, water, comfort, battery life.**
- Part directions in JLCPCB's preview.

## What a sensor on the wrist cannot do

- **Sport.** Every step moves blood and band. When the arm swings as fast as the heart beats, no filter can tell them apart. loorp then shows no value, or in bad cases a wrong one. Use a chest strap for training.
- **Variability** is pulse variability, not the ECG kind. It is only useful at rest, mainly asleep. loorp reports RMSSD per minute and the median of the night. Below about 10 ms, or with weak light, it gives no number.
- The correction for noise was made with one invented pulse shape.
- **Skin, hair, tattoos, cold hands and a loose strap** weaken the signal. Green light reaches less far into dark skin, so there will be more gaps.
- **Sleep** is an arm that does not turn. Reading in bed counts as sleep. There are no sleep stages.
- **Steps and load** are estimates. The highest pulse from the age is off by 10 beats and more for many people.
- **Oxygen** is a textbook line for finger clips. Do not rely on it.
- **Temperature** is that inside the band, behind 1 mm of plastic. Only changes from night to night mean something.

## Recovery

The app compares a night with your own last 28 days and says below, as or above your usual, with reasons. The ranges are plain statistics. The steps that turn them into one word are our own choice and **not validated**. It needs 7 good nights, better 14.

## Parts and approvals

- **The motion sensor is discontinued.** A second batch needs another one, and with it either the dearer assembly or a new board.
- No approval of any kind: radio, EMC, battery, skin contact. For your own use, not for sale.
- Ready-made update files are signed with a private key. For own updates over the radio you need an own key.
