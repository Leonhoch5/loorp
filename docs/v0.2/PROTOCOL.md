# Protocol changes in V0.2

The band still speaks LOOPØ's protocol 7: same services, same frames, same records. LOOPØ's apps keep working as far as they did before (never tried on hardware). loorp adds:

| What | Details |
|---|---|
| Command 64, `TEMP_SET` | i16, degrees x 100: the band is at this temperature right now. Since V0.1 |
| Command 65, `DIAG` | no arguments, answer of 29 bytes, see below. New |
| Flag 128, `NO_CLOCK` | in readings and stored minutes: the band lost its clock, `time` counts from its start. New |
| `confidence` in stored minutes | now the mean of the whole minute, seconds without a pulse count as 0. Before: the last second |
| `rmssd_ms` | 0 also when the light was too noisy or the pulse above 150. Before: a number that was too high |

An app that does not know command 65 never sends it. An app that asks an older band gets status 2, `UNKNOWN`.

## DIAG, little endian

| Byte | Type | Meaning |
|---|---|---|
| 0 | u8 | version of this layout: 1 |
| 1 | 8 bytes | serial number of the processor. The app keeps bands apart with it |
| 9 | u32 | reason of the last restart, register RESETREAS of the nRF52832 |
| 13 | u8 | restarts since the clock was lost |
| 14 | u16 | cell, mV |
| 16 | u16 | charging voltage, mV |
| 18 | i16 | skin side, degrees x 100, -32768 = unknown |
| 20 | i16 | cell, degrees x 100, -32768 = no thermistor |
| 22 | u16 | noise of the light against the pulse, x 1000, from the last minute. 1000 = not known |
| 24 | u8 | brightness of the green light, 1 to 7 |
| 25 | u8 | bits: 1 motion sensor, 2 light, 4 minute log, 8 raw log, 16 thermistor, 32 skin side calibrated, 64 charging stopped by temperature |
| 26 | u8 | share of usable beats in the last minute, per cent |
| 27 | u8 | since 0.2.2: why the last charge was refused. 0 not refused, 1 cell too hot, 2 cell too cold, 3 skin side too hot, 4 warmed up too much, 5 no thermistor, 6 thermistor jumped, 7 thermistor and skin side more than 10 °C apart, 8 charger does not stop when told |
| 28 | 1 byte | reserved, 0 |
