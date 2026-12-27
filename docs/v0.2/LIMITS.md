# Known limits of V0.2

## Nobody has built it

Everything rests on data sheets, calculation and simulation. These points can only be settled on a real board:

- **Direction of the light sensors.** The maker's drawing could not be read. Check before ordering and before power.
- **Whether the charger chip stops** when its PROG pin is pulled up. Its data sheet switches it off at 3.4 to 3.6 V in the table and at 2.7 V in the text. The band only reaches 1.94 V, so it does **not** use that switch. It relies on the control loop: above 1 V on this pin the chip should give no current. That is how such chips work, but the data sheet does not promise it. If it is wrong, the pack never hears the band and does not charge. **This is the first charging test (test 4).**
- **Radio range.** The antenna is TI's standard design but was never tuned next to skin, cell and motor.
- **Strength of the pulse signal**, and with it everything that follows. The brightness of the green lights drops when the cell is below about 3.8 V.
- **Heat, water, comfort, battery life.**
- Part directions in JLCPCB's preview.

## What a sensor on the wrist cannot do

- **Sport.** Every step moves blood and band. When the arm swings as fast as the heart beats, no filter can tell them apart. loorp then shows no value, or in bad cases a wrong one. Use a chest strap for training.
- **Variability** is pulse variability, not the ECG kind. It is only useful at rest, mainly asleep. loorp reports RMSSD per minute and the median of the night. Below about 10 ms, or with weak light, it gives no number.
- **How far off?** On six made-up pulse shapes with breathing and noise: typically 2 to 6 ms, for the worst shape up to 20 ms too low, and 45 to 100 % of the minutes gave a number. Sharp pulses with much noise read up to 12 ms too high. The error of one person stays similar from night to night, so the trend is worth more than the number. That last part is an assumption.
- **Above about 100 beats a minute** variability reads too low or is missing.
- **Skin, hair, tattoos, cold hands and a loose strap** weaken the signal. Green light reaches less far into dark skin, so there will be more gaps.
- **Sleep** is an arm that does not turn. Reading in bed counts as sleep. There are no sleep stages. **Only nights count:** one that starts before 18:00 or ends after 15:00 is not seen. People who work at night get no recovery.
- **Steps and load** are estimates. The highest pulse from the age is off by 10 beats and more for many people.
- **Oxygen** is a textbook line for finger clips. Do not rely on it.
- **Temperature** is that inside the band, behind 1 mm of plastic. Only changes from night to night mean something.

## Recovery

The app compares a night with your own last 28 days and says below, as or above your usual, with reasons. The ranges are plain statistics. The steps that turn them into one word are our own choice and **not validated**. It needs 7 good nights, better 14.

## Charging

- If you switch on a pack while the band already lies on it, press the button once.
- A hot spot between the two temperature sensors is not seen.
- Do not charge under a blanket. The calculated warming reaches the limits there.

## Parts and approvals

- **The motion sensor is discontinued.** A second batch needs another one, and with it either the dearer assembly or a new board.
- No approval of any kind: radio, EMC, battery, skin contact. For your own use, not for sale.
- Ready-made update files are signed with a private key. For own updates over the radio you need an own key.
