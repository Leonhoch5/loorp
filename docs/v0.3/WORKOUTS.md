# V0.3: workouts without a button

Only the programs and the app changed. **No board, order file, case or safety limit was touched, and nothing of this has run on a real band.**

## Who does what

| | |
|---|---|
| Band | guesses the movement every 5 seconds and stores one kind and one strength per minute. [How it learned that, and how well it works](../../firmware/tests/move/README.md) |
| App | puts minutes and pulse together: workouts, effort, recovery, sleep need. All in `app/loorp_data.js` |
| You | have the last word: change the type, remove, add. loorp keeps your choice when new data comes |

## Protocol

| What | Details |
|---|---|
| Command 66, `LOG_MOVE` | one byte, 1 = on. From then until the phone disconnects, `steps` in stored minutes carries more |
| `steps` with command 66 | bits 0 to 8: steps, at most 511. Bits 9 to 11: kind. Bits 12 to 15: strength, 0 to 15, logarithmic from 0.01 g to 2.6 g |
| Kinds | 0 not known, 1 still, 2 other, 3 walking, 4 running, 5 cycling, 6 lifting |
| Command 65, byte 28 | from program 0.3.1: what the arm did in the last 5 seconds, same kinds. 0 from older programs |
| Without command 66 | the band sends plain steps as before, so LOOPØ's apps do not change |
| Older band | answers `UNKNOWN`. The app then finds workouts by pulse only and says so |

## When is it a workout?

| Type | Condition |
|---|---|
| Run | 8 minutes |
| Ride | 10 minutes, and the pulse not at rest: a shaking car is not a bicycle |
| Walk | 15 minutes, at least 50 steps a minute |
| Strength | 15 minutes, a minute with repetitions at least every few minutes |
| Type not clear | 12 minutes with a pulse above 40 % of the way from rest to highest, and no known movement |

Short breaks belong to it: 5 to 7 minutes, in a game or at the gym up to 15.

## The numbers

| Number | How | Tested on people? |
|---|---|---|
| Effort, 0 to 100 | Training impulse (Banister 1991): x · 0.64 · e^(1.92 x) per minute, x = how far the pulse is between rest and highest. Below x = 0.2 nothing, full from 0.4. Then 100 · (1 − e^(−sum/120)). A steady hour of running gives about 60 | the impulse is an old, common measure. The factors are the ones for men. Scale and lower limit are our own |
| Recovery, 1 to 99 | variability half, resting pulse 30 %, sleep 20 %, against your last 28 nights. An ordinary night gives about 60. Nothing before 7 good nights | no |
| Effort that fits | low recovery up to 35, middle 35 to 60, high 55 to 85 | no |
| Sleep needed | your goal, plus a third of what you missed on average in 7 nights (at most 45 min), plus up to 30 min after a hard day | no |
| Journal | mean recovery on mornings after a tag against mornings without, at least 5 of each. Shown only when the difference is clearly larger than chance | it is a comparison, not a proof |

Effort sees only the pulse. Heavy lifting looks easier than it is. The step counter also counts handlebars, dumbbells and tooth brushing, so minutes of those kinds give no steps.

## Live view

![Live view with made-up signals: at rest and running](../images/app_live.png)

| On the screen | Where it comes from |
|---|---|
| The strap | the green light of the band, 25 readings a second, cleaned for the eye. It tilts with the arm (motion sensor, 25 a second). Every bright thread across it is a heartbeat |
| Pulse, temperature, steps, signal | the band, once a second. The pulse is worked out over several seconds and follows a sprint with a delay |
| Time between beats | worked out in the app from the light. On artificial signals from 45 to 165 beats with moderate noise half of the times are within 4 ms, 90 % within 10 ms. **Not tried with real light.** With a weak signal it is not shown |
| Heart rate variability | the band, needs a still minute |
| What your arm does | the band's guess, every 5 seconds |
| Effort, zones, average, highest | counted since the page was opened, same formula as for the day |

The band only sends the wave and the motion while this page is open and visible. Extra battery: calculated 1 to 2 % an hour, from an assumed 1.2 mA for the live link (`sim/battery.py`). Not measured. Another person on the same phone never sees the numbers of the one before.

## The strap as a picture

![Today, Recovery, Sleep and Journal with made-up data](../images/app_v03.png)

Every strap in the app is drawn from stored values: the pulse of the day, of a night or of a workout, the effort of a day, the recovery of the last weeks, the level of the battery. Blue is sleep, green is a calm heart, white is the middle, pink is hard. A finger on the strap reads the value there, a tap on a day opens it. The height is stretched so that small changes can be seen, so compare numbers, not heights, between two pictures. The one exception is the strap on the welcome screen, which is only for show.

The picture moves for half a minute after it was opened or touched and then rests, to spare the battery of the phone. With "reduce motion" switched on in the phone it stands still. Dark is the normal look, a light one is under Me.

## Battery of the band

The level is at the top of every screen, everything else under Band: days left, the day it will be empty, use per day, the curve with its continuation, the last charges, time to full while charging, and a warning when it gets low or may not last the night.

| What | Where it comes from |
|---|---|
| Level | the band, from the voltage of its cell. A few per cent up or down mean nothing |
| Days left | **measured** once the level has fallen 4 % over at least half a day, given as a range. Before that from earlier charges, and at the very beginning **calculated**: 8 to 17 days for a full cell ([battery report](../v0.2/BATTERY.md)). The app says which of the three it is |
| Time to full | measured while charging with the app connected, else calculated: 3.3 to 6 h for a whole charge |
| Charges | from the stored minutes, also when no phone was near. Their levels only when the app was connected around that time |

The app only learns the level while it is connected. In between it carries the last value on and says so. The age of the cell is not shown: the band cannot measure it.

## Not possible, or left out on purpose

- Swimming: the band is not waterproof.
- Deep and dream sleep: from this sensor it would be a guess.
- Notifications while the app is closed: a web page cannot fetch from the band in the background. While it is open and connected, it fetches every 5 minutes.
- The app looks like loorp, not like WHOOP: own names, own scale, own drawing.

## Checked

| Check | Result, 31 Dec 2026 |
|---|---|
| `firmware/tests`: `make` | 68 checks and 234 runs of band and pack together, pass |
| Band program | builds: 219,800 bytes flash (42 %), 57,836 bytes RAM (88 %) |
| Program for the prototype 3 board | builds, its 36 charging cases pass, `band_trial3.hex` is new |
| `node app/test.mjs` | 63 pass |
| `python3 app/test_page.py` | pass: simulated band, lost connection, a run found while connected, corrections, journal, live view, battery draining and charging, midnight, older band, older database, two people, save and load, 320 to 1280 px |
| On a real band | **nothing** |
