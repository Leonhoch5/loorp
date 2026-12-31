# An iPhone app: can it be done?

**Yes, and for daily use it is the better way.** A web page can only fetch data while it is open, and Safari on the iPhone has no Bluetooth for web pages at all.

| Part | How | Risk |
|---|---|---|
| Connection | CoreBluetooth with background mode and state restoration. The band advertises its service, so iOS can wake the app | iOS decides when. Expect a delay of minutes. The band keeps 70 days, so nothing is lost |
| Pairing | iOS asks by itself, because the band only talks encrypted | none known |
| Interval | Band asks for 30 to 50 ms with 9 skipped answers. That is inside Apple's rules (checked at build time in `ble.c`) | none known |
| Protocol | About 300 lines of Swift: frames, checksum, 6 records. `sdk/js/loop0.js` and [protocol.md](protocol.md) describe it | low |
| Rules for sleep, ranges and recovery | Translate `app/loorp_data.js`. Take over its tests (`app/test.mjs`) as they are | low |
| Storage | SwiftData or SQLite, one store per person, key (person, band, run, index) as in the web app | the only place where people could be mixed. Keep the ownership rule |
| Workouts, swimming too | HealthKit, `HKWorkout`, read only. Show them next to loorp's data, never mixed | user must allow it |
| Writing to Health | Pulse and sleep possible. Until there is an app, [a file and a shortcut](app.md#for-bevel-and-other-apps) do it, if the wearer sets that up. **An app should not do it by itself before test 7 has passed**: other apps would believe the numbers | |

LOOPØ already has a phone app made with Flutter that speaks the same protocol. Trying that one first costs nothing.

**Steps:** 1. connect, fetch, show the state (about a week for somebody who knows Swift). 2. Storage, people, tests from the web app. 3. Background fetch. 4. HealthKit.

Needed: a Mac, an Apple developer account (99 dollars a year for TestFlight; 7-day installs work without). An app in the store must not claim medical use.

Why there is none yet: it could not be tested here, neither with an iPhone nor with a band, and the web app does the job for the first tests.
