# Changelog

No version has ever run on real hardware. The boards of prototype 3.1 were ordered in December 2026.

## The app, tidied up, 31 December 2026
- Five tabs instead of seven. The journal is on Today, the band behind the battery at the top and under Me.
- Today: one list for training, workouts and sleep, and six values. Me: a short list, each thing with its own page.
- Trends show one value at a time. Explanations are closed until you tap them. Things that stood there twice are gone.
- Back goes one page back, not always to Today. Everything you could do before still works. Values that are no longer shown: on the page of a workout its share of the day, its steps (still there for walks and hikes) and a second pulse curve, and on the page of recovery the bars of two weeks, because the strap shows the same days.
- Extension 0.5.5, only because the app is in it.

## Main app or only the data, 31 December 2026
- Under Me you choose what loorp is for. **Main app:** with scores and the new training plan. **Only the data:** four tabs, no scores, loorp records and passes on.
- Training plan: from your days, your sports and what you do now, for getting fitter or for an event. Low recovery or illness makes the day easier. Own rules, not tested on people.
- Passing on: a file for Apple Health, from where Bevel and others read, by way of a folder and a shortcut on the iPhone. Workouts as TCX, days as CSV. Never tried with a real iPhone, with Bevel or Strava.
- **A plan that you already have:** give it to Claude as a photo, PDF or text, and Claude puts it into loorp (extension 0.5.4). You look at it first and decide. Without the extension by copying and pasting, or as a table. Claude can also read the whole plan and propose a changed one. It can change nothing else.

## Strava in the app, 31 December 2026
- The workouts that you recorded on Strava are workouts in loorp: type, times, distance and measured power from there, the pulse from the band where it saw one, else from Strava's own curve. Swims, which the band cannot see, count without typing anything. Runs and rides give a VO2max by themselves. Connect once under Me, with the loorp extension 0.5.2.
- This is against Strava's API policy of June 2026, which forbids calculating with its data. Under Me you can choose **Only show them** instead. Claude never gets anything from Strava out of loorp, and nothing is kept for more than 7 days.
- If nobody has a pulse, you can say how hard a workout was. Without that loorp assumes easy or moderate and says so.
- Disconnect asks whether to end it only here or at Strava too, because other projects can use the same key.
- No VO2max any more from runs and rides with long stops, or from runs with much uphill, where Strava tells.
- Corrected: changing the type of a workout from Apple Health had no effect.
- The extension goes online for the first time, only to strava.com and only when Strava is connected. Tested with a stand-in, never with the real Strava.

## Clean-up, band program 0.4.0, 31 December 2026
- **One loorp instead of two.** The ordered prototype is now the project. Before, it lay in `proposals/` beside the older wireless version. The wireless charging, its pack, coils, boards and case are gone. Everything as it was before: commit [`1abd13c`](https://github.com/Leonhoch5/loorp/tree/1abd13cd59121a09b59439ee08543b353083a76e).
- **Ordered: the joined board, saw version.** Its files are in `hardware/order`, byte for byte the same. A fresh export from the moved KiCad files gives the same files again. The snap version is only in that commit.
- The program for the wired board is no longer a patch. First only merged: the result was byte for byte the old one (`461e946b...`). Then these faults were found and corrected:
  - **The band would never have charged.** The sensor on the cell was read once a second, the decision wanted it at once, took it for broken, and waited until the head was taken off, every time. The old tests only covered the decision, not the way from the pin. The new test `test_wired.c` does, and showed it.
  - The head takes its voltage away for 1 ms, 7 times a second, to look at the contacts. A measurement in that moment would have ended a running charge, or begun the 2 seconds before the start again and again. The program now throws such a turn away. Readings from the charger must be wrong for 0.2 s in a row. **No limit was changed, and the hardware trips do not wait.**
  - The app showed wrong reasons for a refused charge, for example "the charger chip does not stop" when the contacts were wet. The band now sends its own reasons.
  - Off the head the app said "no thermistor: no charging". The sensors only have power on the head, so it now says that.
  - The app promised to calibrate the temperature by itself. On this board it cannot. It now asks for it.
  - **Updates over Bluetooth did not fit into the chip since program 0.3**, and the update files here were those of the wireless band. Text output that nobody can read was taken out, 17 KB less. It fits, and all three files are new.
- The app calculates the charging time of the wired charger: 3.5 to 7 hours.
- The 234 runs of band and wireless pack together went away with the pack.

## The app and the Claude extension, 31 December 2026
- The band recognises walking, running, cycling and lifting every minute (program 0.3). The app finds workouts by itself and learns other sports from corrections.
- Live view, new look, battery with days left, VO2max, training state, sleep score, productivity.
- The [loorp extension](connector/README.md) for the Claude app: nothing to export or import.

## Prototype 3.1, band board now 1.0 mm thick, 29 December 2026
- **Band board 1.0 mm instead of 0.8 mm.** jlc.com and jlcpcb.com both refuse the economic assembly line for 4 layers at 0.8 mm (tried in their order forms). The order guide said 0.8 mm, that was wrong and is corrected. Circuit, copper, holes, Gerber, BOM and CPL files are unchanged; the thickness is only a setting in the shop. The boards keep the mark 3.1.
- Pod 10.45 mm thick instead of 10.25 (10.75 at the symbol). **Only the pod shell changes: print `pod_shell` again.** Skin plate, contacts, cover and head stay the same.
- Checked in CAD with the real board, exported from KiCad at 1.0 mm: 33 checks pass, 0 collisions, same distances as before. On the skin side nothing moves; board top, cell, motor and lid go up by 0.2 mm.
- Antenna: TI's own board for it has 1.0 mm of FR-4 (readme 1.3, swrc062c), so 1.0 mm is closer to it than 0.8 mm was. Not checked on hardware: the antenna in the closed pod on a wrist (test D5 in [TESTS.md](docs/tests.md)).
- The renders still show the old height.
- New test A0: look at both fuses with a magnifier and measure them before the first power.
- Order guide: settings for jlcpcb.com. Cost: real quote, band $86.33 and head $40.07 instead of my estimate of $71.53 and $30.53.
- A cheaper version ("3.2") was looked at and dropped. The rejected part swaps are in [AUDIT.md](docs/reports/audit.md), section 16.

## Prototype 3.1, 29 December 2026 (branch `v0.2`)
- **A dead U8 can no longer silence the heat and current trips.** The spare half of U10 opens the charging switch directly; one more resistor (R47). The same path covers a fault memory whose release line is stuck low.
- Copper on both boards 0.30 mm from the edge (was 0.23), Q6 moved from 0.10 to 0.44 mm.
- **Order files of band and head are new.** Both boards carry the mark 3.1. The files of prototype 3 stay in git at `9da71be`; do not mix them.
- Pod: 1.3 mm recess under the strap bars, rounded bar edges, L symbol raised 0.3 mm on the lid. Outside size unchanged except for the symbol.
- Skin plate: three spots with more room for the parts.
- [GATE.md](docs/reports/gate.md): last engineering gate with separate verdicts. New checks: pair check from the net lists, mechanics, copper shapes against the board file.
- [branding/](branding/README.md): symbol, wordmark, renders.

## Prototype 3, 28 December 2026 (branch `v0.2`, commit `9bef777`)
- Second current limit for the cell: trips at 38 to 53 mA, without a processor. A broken charger could push 161 mA into a 60 mA cell before.
- Charge current 25 to 33 mA instead of 44 to 58.
- Base of the head reaches under the whole pod: no charging on the wrist.
- Flat film sensors instead of beads that did not fit and are no longer made.
- Band board 42 x 22 mm, pod 45.1 x 25.1 x 10.25 mm: room for the largest cell with its wires.
- Cell pads next to their protection parts, copper areas for a short circuit.
- All pairs of parts at least 0.30 mm apart, every pair checked against JLCPCB's table.
- [AUDIT.md](docs/reports/audit.md) with separate verdicts for boards, cell, charging safety and mechanics.
- Files of the charging head board: unchanged.

## Prototype 2, 28 December 2026 (commit `8e6915b`)
- Head without processor, heartbeat, stored faults, swapped-cell protection, contact cover, charging program.

## 0.2, wireless, 27 and 28 December 2026
- Redesign of boards, pack, program and app after an audit of 0.1. Never built. Replaced by magnetic contacts and charging off the wrist. Last state: commit [`1abd13c`](https://github.com/Leonhoch5/loorp/tree/1abd13cd59121a09b59439ee08543b353083a76e).

## 0.1, 27 December 2026
- First design after [LOOPØ](https://github.com/Het-Bhavsar/loop0): boards, program, case, app, build guides.
