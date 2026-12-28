# Known limits of V0.2

## Nobody has built it

Everything rests on data sheets, calculation and simulation. These points can only be settled on a real board:

- **Direction of the light sensors.** The maker's drawing could not be read. Check before ordering and before power.
- **Whether the charger chip stops** when its PROG pin is pulled up. Its data sheet switches it off at 3.4 to 3.6 V in the table and at 2.7 V in the text. The band reaches 1.9 to 2.0 V. **An earlier version of this page said that a chip that does not stop is harmless because the pack then never hears the band. That was wrong:** in simulation the pack heard it and went on charging. Since 0.2.2 the band looks at every start whether the voltage rises when it says stop, and refuses if not.
- **Radio range.** The antenna is TI's standard design but was never tuned next to skin, cell and motor.
- **Strength of the pulse signal**, and with it everything that follows. The brightness of the green lights drops when the cell is below about 3.8 V.
- **Heat, water, comfort, battery life.**
- Part directions in JLCPCB's preview.

## What a sensor on the wrist cannot do

- **Sport.** Every step moves blood and band. When the arm swings as fast as the heart beats, no filter can tell them apart. loorp then shows no value, or in bad cases a wrong one. Use a chest strap for training.
- **Variability** is pulse variability, not the ECG kind. It is only useful at rest, mainly asleep. loorp reports RMSSD per minute and the median of the night. Below about 10 ms, or with weak light, it gives no number.
- **How far off?** On six made-up pulse shapes with breathing and noise: typically 2 to 4 ms, for the shape that stretches with the beat 10 ms and up to 21 ms too low. 55 to 100 % of the minutes gave a number. Sharp pulses with much noise read up to 10 ms too high. The error of one person stays similar from night to night, so the trend is worth more than the number. That last part is an assumption.
- **Above 150 beats a minute** there is no variability, as in LOOPØ.
- **Skin, hair, tattoos, cold hands and a loose strap** weaken the signal. Green light reaches less far into dark skin, so there will be more gaps.
- **Sleep** is an arm that does not turn. Reading in bed counts as sleep. There are no sleep stages. **Only nights count:** one that starts before 18:00 or ends after 15:00 is not seen. People who work at night get no recovery.
- **Steps and load** are estimates. The highest pulse from the age is off by 10 beats and more for many people.
- **Oxygen** is a textbook line for finger clips. Do not rely on it.
- **Temperature** is that inside the band, behind 1 mm of plastic. Only changes from night to night mean something.

## Recovery

The app compares a night with your own last 28 days and says below, as or above your usual, with reasons. The ranges are plain statistics. The steps that turn them into one word are our own choice and **not validated**. It needs 7 good nights, better 14.

## Charging

Details and what must change on the board: [CHARGING_SAFETY.md](CHARGING_SAFETY.md).

- **A thermistor that has come off the cell and hangs in air just as warm is not found.** Charging goes on while the cell gets hot.
- **Nothing in the band cuts the charging current without its program.** While the processor is off or restarts, 21 mA flow without a look at the temperature, for 10 minutes at most.
- A band without a thermistor is not charged. Only an empty band gets 10 minutes of 21 mA or less, once each time it is laid on or the button is pressed.
- After the pack has restarted with the band on it, the button must be pressed.
- With a loose fit and a full pack the pack understands "stop" only at the second or third try. In simulation the coil was on for up to 52 s in the hour after.
- After a sudden jump of the thermistor the band refuses until somebody has looked and calibrated by hand. A false alarm is possible: the limit of 2 °C in 10 s is an assumption.
- If you switch on a pack while the band already lies on it, press the button once.
- A hot spot between the two temperature sensors is not seen.
- Do not charge under a blanket. The calculated warming reaches the limits there.

## Parts and approvals

- **The motion sensor is discontinued.** A second batch needs another one, and with it either the dearer assembly or a new board.
- No approval of any kind: radio, EMC, battery, skin contact. For your own use, not for sale.
- Ready-made update files are signed with a private key. For own updates over the radio you need an own key.
