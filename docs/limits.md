# Known limits

## Nobody has built it

Everything rests on data sheets, calculation and simulation. These points can only be settled on a real board:

- **Radio range.** The antenna is TI's standard design but was never tuned next to skin, cell and motor.
- **Strength of the pulse signal**, and with it everything that follows. The brightness of the green lights drops when the cell is below about 3.8 V.
- **Heat, water, comfort, battery life.**

## What a sensor on the wrist cannot do

- **Sport.** Every step moves blood and band. When the arm swings as fast as the heart beats, no filter can tell them apart. loorp then shows no value, or in bad cases a wrong one. Use a chest strap for training.
- **Variability** is pulse variability, not the ECG kind. It is only useful at rest, mainly asleep. loorp reports RMSSD per minute and the median of the night. Below about 10 ms, or with weak light, it gives no number.
- **How far off?** On six made-up pulse shapes with breathing and noise: typically 2 to 4 ms, for the shape that stretches with the beat 10 ms and up to 21 ms too low. 55 to 100 % of the minutes gave a number. Sharp pulses with much noise read up to 10 ms too high. The error of one person stays similar from night to night, so the trend is worth more than the number. That last part is an assumption.
- **Above 150 beats a minute** there is no variability, as in LOOPØ.
- **Skin, hair, tattoos, cold hands and a loose strap** weaken the signal. Green light reaches less far into dark skin, so there will be more gaps.
- **Sleep** is an arm that does not turn. Reading in bed counts as sleep. There are no sleep stages. **Only nights count:** one that starts before 18:00 or ends after 15:00 is not seen. People who work at night get no recovery.
- **Steps and load** are estimates. The highest pulse from the age is off by 10 beats and more for many people.
- **Oxygen** is a textbook line for finger clips. Do not rely on it.
- **Temperature** is that of the skin plate, behind 1 mm of plastic, not of the body. Only changes from night to night mean something.

## Recovery

The app compares a night with your own last 28 days and says below, as or above your usual, with reasons. The ranges are plain statistics. The steps that turn them into one word are our own choice and **not validated**. It needs 7 good nights, better 14.

## Charging

[Safety](safety.md) has every protection and what is left when it fails. In short:

- **A sensor that has come off the cell and hangs in air just as warm is not found.** Only the program compares the two sensors, and only a difference of 5 °C counts.
- **A cell that is damaged inside gets hot without any current.** Nothing in the electronics stops that.
- In a room above about 28 °C the program will often stop the charge. That is on purpose.
- The cell's temperature is only known on the charging head. Off the head its sensors have no power.

## Parts and approvals

- **The motion sensor is discontinued.** A second batch needs another one, and with it either the dearer assembly or a new board.
- No approval of any kind: radio, EMC, battery, skin contact. For your own use, not for sale.
- Ready-made update files are signed with a private key. For own updates over the radio you need an own key.
