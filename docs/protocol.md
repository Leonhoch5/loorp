# Protocol

The band speaks LOOPØ's protocol 7: same services, same frames, same records. LOOPØ's apps keep working as far as they did before (never tried on hardware). loorp adds:

| What | Details |
|---|---|
| Command 64, `TEMP_SET` | i16, degrees x 100: the band is at this temperature right now. It also says: the owner has looked at the band, a stored fault may be released |
| Command 65, `DIAG` | no arguments, answer of 29 bytes, see below |
| Command 66, `LOG_MOVE` | movement in stored minutes, see [the app](app.md) |
| Flag 128, `NO_CLOCK` | in readings and stored minutes: the band lost its clock, `time` counts from its start |
| `confidence` in stored minutes | now the mean of the whole minute, seconds without a pulse count as 0. Before: the last second |
| `rmssd_ms` | 0 also when the light was too noisy or the pulse above 150. Before: a number that was too high |

An app that does not know command 65 never sends it. An app that asks an older band gets status 2, `UNKNOWN`.

## DIAG, little endian

| Byte | Type | Meaning |
|---|---|---|
| 0 | u8 | version of this layout: 2 since program 0.4. Version 1 was the wireless band, there byte 27 had other numbers |
| 1 | 8 bytes | serial number of the processor. The app keeps bands apart with it |
| 9 | u32 | reason of the last restart, register RESETREAS of the nRF52832 |
| 13 | u8 | restarts since the clock was lost |
| 14 | u16 | cell, mV |
| 16 | u16 | voltage at the charging contacts, mV |
| 18 | i16 | skin side, degrees x 100, -32768 = unknown |
| 20 | i16 | cell, degrees x 100, -32768 = not known. Its sensors only live on the charging head |
| 22 | u16 | noise of the light against the pulse, x 1000, from the last minute. 1000 = not known |
| 24 | u8 | brightness of the green light, 1 to 7 |
| 25 | u8 | bits: 1 motion sensor, 2 light, 4 minute log, 8 raw log, 16 cell temperature known, 32 skin side calibrated, 64 charging stopped by temperature |
| 26 | u8 | share of usable beats in the last minute, per cent |
| 27 | u8 | why the band is not charged, `CH_WHY_...` in `firmware/band/src/charge.h`: 0 nothing, 1 cell too warm, 2 cell too cold, 3 skin side too warm, 4 a sensor on the cell does not answer, 5 the two sensors do not agree, 6 the hardware has stored a fault, 7 USB voltage too high, 8 dirty contacts, 9 longer than 6 h, 10 cell voltage, 11 charging switch broken, 12 on a wrist, 13 charger did not start |
| 28 | u8 | what the arm did in the last 5 seconds: 0 not known, 1 still, 2 other, 3 walking, 4 running, 5 cycling, 6 lifting |
