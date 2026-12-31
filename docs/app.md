# The app, and how its numbers are made

`app/loorp.html`, one file for Chrome and Edge. All data stays in the browser. **Nothing of this has run with a real band.**

## Who does what

| | |
|---|---|
| Band | guesses the movement every 5 seconds and stores one kind and one strength per minute. [How it learned that, and how well it works](../firmware/tests/move/README.md) |
| App | puts minutes and pulse together: workouts, effort, recovery, sleep need. All in `app/loorp_data.js` |
| You | have the last word: change the type, remove, add. loorp keeps your choice when new data comes |

## Where to find what

| Tab | In it |
|---|---|
| Today | the three scores, your day in one list, six values, the journal. Tap anything for its page |
| Plan | the week, and **Change** to edit, replace or delete the plan |
| Live | what the band sees right now |
| Trends | one value at a time over 14, 30 or 90 days, all workouts, and **What helps you** |
| Me | people, band, look, and the connections: Claude, Strava, Bevel and Apple Health, files |

The battery at the top opens the page of the band. Explanations are closed until you tap them.

## Main app or only the data

![The choice under Me, the training plan and the page with only the data, made-up data](images/app_plan.jpg)

Me, **What is loorp for?** You can change it at any time, nothing is lost.

| | Main app | Only the data |
|---|---|---|
| Tabs | Today, Plan, Live, Trends, Me | Data, Live, Me |
| For | scores, training plan, journal, trends | recording, and passing on to Bevel, Claude and others |
| Passing data on | also possible, under Me | in the middle |

## Training plan

You say on which days you can train, how often each sport, and how many minutes a week you do now. The last 4 weeks are filled in. The goal is to get fitter, or an event with date and distance.

| Rule | |
|---|---|
| From week to week | about 7 % more, every fourth week about 30 % less than at the start of the four, never more than one and a half times the beginning |
| Hard sessions | at most two a week, one in an easier week, none in the first three weeks for people who do under two hours a week |
| Days | the long one at the weekend when possible, hard ones apart from it and from each other, always one day free |
| Before an event | the week before 70 %, the week of it 50 %, in the last three days only short and easy, the day before nothing |
| Low recovery this morning | a hard or long session becomes a shorter easy one, strength becomes light |
| Low for the second morning, or "Feeling ill" in the journal | rest |
| You | can move, skip, or do it as planned. What was skipped is not added later |
| Pulse | easy 45 to 65 % of the pulse reserve, hard parts 75 to 95 % |

A plan that listens to the body in the morning is an idea from studies with heart rate variability. What they found is modest: [one review](https://pmc.ncbi.nlm.nih.gov/articles/PMC8507742/) saw no clear difference in VO2max against a fixed plan, but fewer people who got worse. [Another](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7663087/) saw a small advantage. They used one measurement in the morning, not loorp's recovery. **loorp's own rules have not been tested on anybody.**

### A plan that you already have

| | |
|---|---|
| With the [loorp extension](../connector/README.md) | give Claude the plan as a photo, a PDF or text and write "put this into loorp". It shows up in the app within seconds |
| Without it | Plan, **I have a plan already** (or **Change** when there is one), copy the question for Claude, paste the answer |
| Without Claude | a table with date, sport, minutes and more (CSV, German names too), or a plan from the older project baseline |

First you see the whole plan, and nothing changes before **Use this plan**. loorp warns when it starts with much more than you do now, when it jumps from one week to another, has more than three hard sessions in a week or no day off. **Compare it with the original:** a program that reads a photo can get something wrong.

loorp then takes the plan as it is, without own raises or easier weeks. Low recovery and illness still make a day easier, and you can move and skip.

## For Bevel and other apps

| Where to | How |
|---|---|
| Claude | [the loorp extension](../connector/README.md), always the newest values |
| Bevel and everything that reads Apple Health | a small file for the iPhone, see below |
| Strava, Garmin Connect and others | open a workout, **Save as TCX**. Only what the band has seen, without a place. Never uploaded for real yet |
| Excel and others | days or minutes as CSV |

**Bevel.** Bevel [reads Apple Health](https://help.bevel.health/en/articles/10416897), and only something on the iPhone can write there. So loorp writes a file into a folder that the iPhone sees too, about once an hour while it is open. A shortcut on the iPhone puts the values into Health with the action Log Health Sample, and deletes the file. The app shows the steps: Me, **Bevel, Apple Health**.

- In it: pulse every 5 minutes, in workouts every minute, sleep as asleep or not, one resting pulse a night, variability every 15 minutes of sleep. You can turn each of them off. A night is only sent when it is over.
- Not in it: steps, because the iPhone counts them itself, anything from Strava, made-up data, and loorp's own scores, because Health has no place for them.
- **Variability is not the same thing there.** loorp measures RMSSD, Health calls its field SDNN. As a trend that works, beside the values of a watch it does not.
- Nothing goes out twice, also with loorp open in two windows. If the iPhone runs the shortcut again before the file is gone, it does.
- The folder needs Chrome or Edge on a computer. Everywhere else you can save the file by hand.
- **Not tried with an iPhone, a shortcut or Bevel.** The steps come from the descriptions of [others](https://github.com/kikienrico/zepp-bridge) who [do the same](https://github.com/ssenapathy24/sleepsense). A day has about 300 to 400 values, and how long the shortcut takes for them is not known.
- loorp has not been compared with another device yet. Other apps take its numbers for true. Best wait for [the tests](tests.md) before you rely on them there.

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
| Effort, 0 to 100 | From the pulse of the band. Without one, as in the water, from [Strava](#strava), the average pulse in Apple Health, or [how hard it felt](#without-a-pulse). Training impulse (Banister 1991): x · 0.64 · e^(1.92 x) per minute, x = how far the pulse is between rest and highest. Below x = 0.2 nothing, full from 0.4. Then 100 · (1 − e^(−sum/120)). A steady hour of running gives about 60 | the impulse is an old, common measure. The factors are the ones for men. Scale and lower limit are our own |
| Recovery, 1 to 99 | variability half, resting pulse 30 %, sleep 20 %, against your last 28 nights. An ordinary night gives about 60. Nothing before 7 good nights | no |
| Effort that fits | low recovery up to 35, middle 35 to 60, high 55 to 85 | no |
| Sleep score, 0 to 100 | length against need 60 points, same bedtime as usual 20, without waking 20 | no |
| Sleep needed | your goal, plus a third of what you missed on average in 7 nights (at most 45 min), plus up to 30 min after a hard day | no |
| Productive day | your own rating from 1 to 5, compared between the third of days with the highest and the lowest recovery, sleep or effort. Shown only when clearly more than chance | a comparison, no proof |
| Journal | mean recovery on mornings after a tag against mornings without, at least 5 of each. Shown only when the difference is clearly larger than chance | it is a comparison, not a proof |

Effort sees only the pulse. Heavy lifting looks easier than it is. The step counter also counts handlebars, dumbbells and tooth brushing, so minutes of those kinds give no steps.

## Learning your sports

Football, tennis, rowing and other sports look different for everybody, so the app learns them from your corrections. Name two workouts of a sport, and the next ones that move and beat in the same way get that name, marked as learned. You can always change it. On made-up workouts of five sports: 91 % right after 2 examples, 96 % after 3, 98 % after 5, none wrong, and a sport nobody named stayed "type not clear". **Real sports are messier than made-up ones**, so expect less.

## VO2max

Three estimates, each with a range. The best one there is counts: running, then bike, then pulse alone.

| From | Needs | How |
|---|---|---|
| Running | a run of 14 minutes or more with its distance, typed in or from Apple Health | oxygen for that speed on flat ground, 0.2 · m/min + 3.5 (American College of Sports Medicine), divided by the share of the pulse reserve you used (Swain and Leutholtz 1997). Median of the last 5 in 60 days |
| Bike | a ride with its average power, and your weight | the same with 10.8 · W/kg + 7 |
| Pulse alone | resting pulse from a night | highest over resting pulse × 15.3 for men ([Uth and others 2004](https://doi.org/10.1007/s00421-003-0988-y)) or 14.5 for women ([Uth 2005](https://doi.org/10.1055/s-2005-837443)). Found in well-trained people, rough for others |

The range is ± 15 % for pulse alone, which is my own margin. For running and bike it comes from a pulse that is 10 beats off (2 if you entered it) and 7 % for the formula, the 7 % being an assumption. The comparison with others uses measured values of healthy people in the USA ([FRIEND registry, table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC4919021)).

Too short, too easy, too slow or without a clear pulse: no number, and the app says why. The bike computer or gym bike has to give the watts, the band cannot measure them.

## Is the training paying off?

The app compares the mean load of the last 7 days with the last 28, and looks at what resting pulse and variability did in the last 14 days against the 28 before. "Productive" needs at least 80 % of the usual load and no sign that got worse, and either a sign that got better or a load that did not fall. Own steps, not tested. No forecast of injuries.

## Claude

**Ask Claude** opens Claude with a fitting question already typed. On a computer with the [loorp extension](../connector/README.md) in the Claude app, Claude looks up the newest values by itself, without files. Without it, and on the phone, the last 30 days go along as text.

## Strava

![A swim from Strava in the list of the day, and its page with pulse and effort, made-up data](images/app_strava.jpg)

Me, **Strava**, **Connect with Strava**. From then on your workouts there are workouts in loorp: type, start, end, distance and measured power come from Strava. Nothing has to be typed in. It also works without a band.

| Pulse and effort of such a workout | from |
|---|---|
| The band saw at least 30 % of it | the band. The pulse on Strava is not used |
| It did not, and Strava has a pulse | Strava's pulse curve, minute by minute. Until that is fetched, the average, for the time in motion |
| Nobody has a pulse, but you say how hard it was | [your answer](#without-a-pulse) |
| Nobody has a pulse | **an assumption:** easy for walks, yoga and sports without a type here, moderate for everything else. The page of the workout says so, and you can change it |

- What the band found in the same time becomes one workout with it. What it found before and after stays, from its usual shortest time on. The same workout from Apple Health or from two devices counts once.
- Your own corrections win: type, "This was no workout", a distance that you typed in, a workout that you added.
- Runs and rides give a VO2max by themselves, unless you stood still for more than a tenth of the time or climbed more than 15 m per km. The formula is made for steady work on flat ground. Power that Strava only estimates is not used.
- The types from Strava do not teach loorp to recognise sports. Only your own corrections and Apple Health do.

| | |
|---|---|
| Needs | the [loorp extension](../connector/README.md) in the Claude app on a computer, and a Strava subscription. Since June 2026 Strava gives an own key only to subscribers |
| **Against Strava's rules** | [Its API policy](https://www.strava.com/legal/api_policy) of June 2026 forbids calculating with its data and mixing it with other data (5.4). No exception for your own data on your own computer was found in it. Strava could take the key away. That is why its page has a choice: **Count them** (as delivered) or **Only show them**, then no number uses them |
| Not for Claude | giving the data to an AI is forbidden too (5.3), and loorp does not do it. For Claude the app works out all days again without Strava. So Claude can miss workouts and see less effort than the screen, and it is told so. Strava has its own connection for Claude |
| 7 days | loorp deletes what is older and asks again (6.2). If the Claude app stays closed for longer, those workouts are missing until it is open |
| Not taken over | map, places, photos, surname, other people |

### Swimming

**The band is not waterproof. Take it off before you swim.** So a swim comes from Strava or from Apple Health and counts by itself, or you add it: **Add workout**, Swim.

### Without a pulse

How hard it was becomes a share of your pulse reserve, the middle of the classes of the American College of Sports Medicine ([table](https://pmc.ncbi.nlm.nih.gov/articles/PMC10310950/table/tbl1)): easy 35 %, moderate 50 %, hard 75 %, flat out 92 %. From there the same formula as with a pulse. 40 minutes hard give about 49. **This is rough and not tested on people:** one level for the whole time, and breaks at the edge count like swimming. A pulse always wins over it.

## Live view

![Live view with made-up signals: at rest and running](images/app_live.png)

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

![Today, recovery, sleep and trends with made-up data](images/app.jpg)

Every strap in the app is drawn from stored values: the pulse of the day, of a night or of a workout, the effort of a day, the recovery of the last weeks, the level of the battery. Blue is sleep, green is a calm heart, white is the middle, pink is hard. A finger on the strap reads the value there, a tap on a day opens it. The height is stretched so that small changes can be seen, so compare numbers, not heights, between two pictures. The one exception is the strap on the welcome screen, which is only for show.

The picture moves for half a minute after it was opened or touched and then rests, to spare the battery of the phone. With "reduce motion" switched on in the phone it stands still. Dark is the normal look, a light one is under Me.

## Battery of the band

The level is at the top of every screen, a tap on it shows the rest: days left, the day it will be empty, use per day, the curve with its continuation, the last charges, time to full while charging, and a warning when it gets low or may not last the night.

| What | Where it comes from |
|---|---|
| Level | the band, from the voltage of its cell. A few per cent up or down mean nothing |
| Days left | **measured** once the level has fallen 4 % over at least half a day, given as a range. Before that from earlier charges, and at the very beginning **calculated**: 8 to 17 days for a full cell ([battery report](reports/battery.md)). The app says which of the three it is |
| Time to full | measured while charging with the app connected, else calculated: 3.5 to 7 h for a whole charge |
| Charging refused | the band's own reason, in plain words, with what to do |
| Charges | from the stored minutes, also when no phone was near. Their levels only when the app was connected around that time |

The app only learns the level while it is connected. In between it carries the last value on and says so. The age of the cell is not shown: the band cannot measure it.

## Not possible, or left out on purpose

- Swimming with the band: it is not waterproof. How a swim still counts: [Swimming](#swimming).
- Deep and dream sleep: from this sensor it would be a guess.
- Notifications while the app is closed: a web page cannot fetch from the band in the background. While it is open and connected, it fetches every 5 minutes.
- The app looks like loorp, not like WHOOP: own names, own scale, own drawing.

## Checked

| Check | Result, 31 Dec 2026 |
|---|---|
| `firmware/tests`: `make` | pass, 76 checks, among them 16 cases of the wired charging from the pin to the decision |
| Band program 0.4.0 | builds: 204,032 bytes flash (39 %), 57,836 bytes RAM (88 %). The version with updates over Bluetooth fits again |
| `node app/test.mjs` | 98 pass, among them 3000 random training plans against the rules above |
| `python3 app/test_plan.py` | 57 pass: the choice under Me, the plan with wrong entries, illness, moving and skipping, plans pasted in or from a file, the folder, two open windows, files, 320 to 1280 px |
| `node connector/test.mjs` | 28 pass, with attempts from other websites to read, write or delete, and with a stand-in for Strava that refuses, blocks, moves and disappears |
| `python3 connector/test_app.py` | 50 pass: extension, real app, the questions of Claude, a plan from Claude and a stand-in for Strava together, also while Claude is closed. **Never tried with the real Strava.** Installed in the real Claude app of the owner on 31 December: Claude gets its answer. Not tried there: a real band |
| `python3 app/test_page.py` | 89 pass: simulated band, lost connection, a run found while connected, corrections, journal, live view, VO2max from a typed distance, learned sports, Ask Claude, battery draining and charging, midnight, older band, older database, two people, save and load, every page at 320 to 1280 px |
| On a real band | **nothing** |
