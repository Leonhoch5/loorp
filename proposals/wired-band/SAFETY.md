# Charging safety of the trial

**No line here has been tested on hardware.** S = simulated, C = calculated, D = data sheet, U = untested.

## 1. Way of the current

```
USB-C -> head: fuse, switch (5 V only for a dry band) -> pins | contacts -> F1 fuse -> D1 surge -> D2 diode -> Q7 switch -> U2 BQ21040 -> cell
                                                                                                                 ^
                                                                        latch U8: OFF unless the processor arms it
                                                                                                                 ^ any trip or loss of contact clears it
                                                                        cell 36 C | skin side 42 C | board 50 C
```

Default is **off**: without power, after every loss of contact, after every trip, with an empty cell, with a crashed processor.
An empty cell is no special case any more: the head feeds the processor through D3, so the temperature is known **before** the first milliampere.

## 2. Three temperatures, three sensors

| | Sensor | Trip (C) | After the trip |
|---|---|---|---|
| **Cell** | bead TH2 on the cell -> comparator U9 | 36.2 °C (35.0 to 37.4) | latch, stays off |
| **Cell**, second and independent | thermistor inside the cell -> BQ21040 | 40.8 °C (37.5 to 44.3), cold 0.3 °C | charger stops, would start again by itself |
| **Board** | U7 beside the charger | 50 °C (48 to 52) | latch, stays off |
| **Skin side** | TH3 on the heat bridge to the skin plate -> U9 | 41.7 °C (40.3 to 43.1) | latch, stays off |

- The BQ21040 alone does **not** lock. That is why the latch trips first, at a lower temperature.
- TH3 measures the inside of the skin plate, not the skin. The difference is unknown (U).
- The band is meant to charge **off** the wrist. Nothing in the hardware can forbid wearing it with the head on.
- Below 5 °C the processor does not arm.

**The thermistor in the cell:** 10 kΩ at 25 °C, 1 %, B25/85 3435 K 1 %, between TS and ground, 200 kΩ and 100 nF parallel. With B = 3950 the charger stops at about 39 °C: safe, but early.

## 3. Locked fault

| Event | Hardware | Processor (rule, not written) |
|---|---|---|
| Any trip while charging | off at once (7 µs, S), stays off | writes the fault to flash |
| Head off and on again | still off | sees the fault, does not arm |
| Restart | needs a pulse from the processor | only after a confirmation in the app **and** below 32 °C |
| Second heat fault in a week, or a sensor fault | off | locked until the band was checked |
| Too warm before the start | off | waits, no fault |

Weak point: the memory of the fault is in the processor. A wrong program could arm again after the band has cooled down. While it is still hot the hardware does not allow it.

## 4. Thermistor faults

| Fault | BQ21040 | Rest |
|---|---|---|
| Cell thermistor open | "too cold", stops (R27; without R27 it would charge **without** a check) | processor sees it at TS_SNS, locks |
| Cell thermistor shorted | stops | same |
| Bead TH2 shorted | goes on, guarded by its own sensor | latch trips |
| Bead TH2 open or torn off | same | **latch trips** (second half of U8 with D8, S), the processor cannot arm |
| Bead TH2 fallen off | same | more than 5 °C difference: locks. In equally warm air: not seen, but the thermistor in the cell still works |
| Thermistor inside the cell wrong **and** bead off | - | **not found.** Two faults |

## 5. Wet or dirty contacts

| State | What happens |
|---|---|
| Worn, wet with sweat | 0 V on the contacts: 0.7 mV (S). Pure chemistry of the metals remains |
| Head put on a wet band | film of 10 kΩ or less: the head stays off and blinks (S). Only 0.1 mA flows |
| Gets wet while charging | film of 30 kΩ or less: 5 V off within 2 s (S) |
| Weak film, 30 to 100 kΩ | charging goes on, about 0.05 to 0.2 mA through the film. Accepted |
| Dirt that insulates | contact voltage drops by more than 0.4 V under load: processor stops and asks to clean |
| User rule | rinse with tap water, dry, then charge |

## 6. What if one part fails

| No. | Part fails | Effect | What is left | Rest of the risk |
|---|---|---|---|---|
| 1 | Q7 shorted | charger has power without the latch | BQ21040 with its thermistor. Processor sees it before arming (TS_SNS > 0) and reports it | **medium**: heat trips no longer cut off |
| 2 | Q8 shorted | same as 1 | same | medium |
| 3 | U8 output stuck high | same as 1 | same | medium |
| 4 | U2 shorted from input to output | cell gets 4.6 V through D2 | protection board of the cell at 4.28 V; heat trips open Q7 | low, if the cell really has its board |
| 5 | U2 charges too fast | more heat | head limits to 80 mA; heat trips; protection board | low |
| 6 | D2 shorted | wrong polarity and back current no longer blocked | magnets; Q7 and U2 | low, **hidden** |
| 7 | D2 open, F1 open, R25 or R26 open | does not charge | - | none |
| 8 | D1 shorted | short at the contacts | head switches off, F1 trips | none |
| 9 | R4 open | contacts float when bare | leakage of D2 only; head sees no band | low |
| 10 | R27 open | not noticed until the thermistor breaks too | bead TH2, latch | low, **hidden** |
| 10a | D8 open or U8's second half dead | an open bead is no longer noticed by hardware | processor compares both sensors, BQ21040 | low, hidden |
| 11 | U9 dead, output open | no cell and no skin trip | BQ21040, U7, processor | medium, **hidden**: test once a month by firmware is not possible, test at build |
| 12 | U7 dead | no board trip | U9, BQ21040 | low, hidden |
| 13 | R31 open | latch can never be set | - | none, does not charge |
| 14 | Processor hangs while charging | - | all of section 2 still works, watchdog restarts it | low |
| 15 | Processor arms again and again | charging only possible below all trips | trips, BQ21040 | low |
| 16 | Protection board of the cell missing or dead | no last step against 4 | U2 | **high together with 4**. Buy cells with papers, test each |
| 17 | Cell damaged inside | heat without charging current | **nothing in the electronics** | buy well, room to swell, no pressure |
| 18 | Head: switch or program stuck on | 5 V on the pins all the time | wells keep metal away; fuse 0.2 A; USB limit | contacts can corrode |
| 19 | 18 **and** a resistive fault in the band, 200 mA | up to 0.9 W in the pod, +40 °C on a table (C) | fuse does **not** trip at 200 mA | **high, two faults.** Measure; perhaps a smaller fuse in the head |
| 20 | Contact seal leaks | water in the pod | - | corrosion, cell. Leak test for each pod |
| 21 | Foreign charger with 9 or 12 V on the contacts | clamp D1 and fuses work, regulator U3 near its limit | charger stops above 6.5 V | band may die, does not charge |
| 22 | Head on the band while it is worn | heat on the skin | skin trip 40 to 43 °C | medium: 43 °C for hours is too long |

**Worst that is left:** lines 1 to 3 with 11 (heat cut-off dead and not noticed), 16 with 4, 17, and 19.

**Time limit:** the charger stops after 10 h, and after 30 min with a very empty cell. The head's test every 2 s may restart the 30 min when the cell is below about 3.1 V (A). Both programs need their own limit of 5 h.
**Current between 0.1 and 0.5 A** is stopped by the head's program only.
**Cell wires swapped:** no protection. Check twice.

## 7. Tests before it is worn

Every test on at least three devices. Pass values are proposals.

**A. On the table, without a cell (resistor and power supply)**
1. All supplies, 4.75 to 5.25 V, each trip point with a decade resistor and a warm-air tool: inside the limits of section 2.
2. After each trip: stays off for 24 h, also after head off and on.
3. Each fault of section 6 made on purpose, one by one, lines 1 to 16 and 18.
4. -5 V, 9 V and 12 V on the contacts. ESD 4 kV contact, 8 kV air, 10 times each polarity.
5. Bare contacts at 45 °C with a full cell: less than 50 mV and less than 1 µA.
6. LM393B and latch while the supply rises and falls 1000 times: never armed.

**B. With the cell, never alone, on a stone plate**
7. Cell: size, capacity, resistance, thermistor at 0, 25 and 45 °C, protection at 4.28 V and against a short.
8. 20 full charges at 5, 25 and 35 °C with thermocouples on cell, U2, D2, F1, contacts, skin plate: cell below 45 °C, no unexpected stop.
9. The same under a blanket: a trip or below 45 °C.
10. Empty cells at 0, 2.0, 2.5 and 3.0 V.
11. Bead pulled off and cut, thermistor wire cut and shorted while charging: off within 10 ms, also with the processor held in reset. Cold cell at 5, 10 and 15 °C: does U8 refuse by mistake (worst case below 16 °C, C)?
12. Fault 19 with a resistor of 25 Ω: surface below 60 °C, no harm to the cell.

**C. Contacts and head**
13. 1,000 times on and off, pull force before and after, contact below 0.1 Ω.
14. Coin, key, paper clip and steel wool on the head for 1 h: nothing above 45 °C.
15. Artificial sweat: 48 h bare at 0 V, then 100 charges with a wet start. No visible attack, no 5 V on wet contacts.
16. Water: 30 min at 1 m, weighed before and after. No water rating may be claimed before this.

**D. Before skin contact**
17. Skin plate below 43 °C in every fault of section 6 that can happen while worn, below 41 °C in normal use.
18. Nickel release and skin-friendly glue and resin, papers of the makers.
19. Radio range with and without the head, on a wrist. Magnets and motion sensor.
20. One week of wearing **without** charging on the wrist, skin looked at every day.
