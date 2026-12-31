# Release audit, band and charging head, prototype 3

28 December 2026, starting point commit `8e6915b` (prototype 2). **Updated on 29 December for prototype 3.1; changed lines are marked 3.1.** The verdicts and the latest checks are in [GATE.md](gate.md), which counts if the two differ.

**How to read the evidence.** **N** read in the schematic / net list. **D** data sheet or shop page. **C** calculated from data sheet limits. **S** simulated with simple models. **P** program tested on a PC. **M** measured on hardware: **there is no M anywhere in this project yet.** **?** unknown.
ERC and DRC show that drawing and board agree. They prove neither electrical safety nor reliability.

## 1. Verdict

**READY WITH CONDITIONS.** The boards can be ordered. The device can not be charged unwatched or worn.

| | Verdict | Condition or reason |
|---|---|---|
| **Band board** | **READY FOR PCBA MANUFACTURING** | preview of the shop must match, no replacement parts |
| **Charging head board** | **READY FOR PCBA MANUFACTURING** | same. 3.1: circuit unchanged, copper pulled back from the edge, new files |
| **Battery** | **NOT READY** | no cell found with a final data sheet, a thickness tolerance and test reports. Section 5 |
| **Charging safety** | **NOT VERIFIED** | every protection exists on paper and in simulation only |
| **Wearable mechanics** | **NOT VERIFIED** | fits in CAD. No sweat-proof contact has been sourced. Nothing printed, nothing worn |

Four different things:

| | State | What is missing |
|---|---|---|
| Manufacturing-ready | **yes**, both boards | your look at the preview |
| Electrically validated | **no** | TESTS.md part A |
| Safe to charge | **no** | parts A and B, a cell with papers |
| Safe to wear | **no** | parts A to D, contacts with proven plating |

## 2. What the audit found

| No. | Finding in prototype 2 | Weight | Done |
|---|---|---|---|
| 1 | **A shorted charger chip would push up to 161 mA into a cell that allows 60.** The head's limiter protects the cable and the board, not the cell | **critical** | second, independent current limit in the band |
| 2 | Normal charging went up to 58 mA, 2 mA below the limit of the cell | high | 25 to 33 mA now |
| 3 | The chosen thermistor beads are 1.2 mm thick. Only 0.4 mm were free above the cell. They are also no longer made | **critical for the build** | flat film sensors, pod 0.8 mm thicker |
| 4 | The pod was exactly as long as the largest cell. No room for its wires | high | board and pod 2 mm longer |
| 5 | Plus and minus of the cell ran through 20 to 35 mm of 0.15 mm track. In a short circuit they could burn before the fuse opens | high | cell pads moved next to Q9 and R42, copper areas instead of tracks |
| 6 | Only the program stopped charging on the wrist | high | shape of the head makes it impossible |
| 7 | 13 part pairs closer than JLCPCB advises, one pad pair (C30 to D7, 0.14 mm) below its 0.15 mm limit | medium | all 13 opened up, smallest pad gap between different nets 0.18 mm |
| 8 | No gold contact survives sweat with voltage on it | open | **not solved, must be sourced.** Section 6 |

## 3. Current into the cell

The path, read from the net list: `VIN > F1 > D2 > VP > Q7 > VCHG > U2 > VBAT > Q9 > BAT > cell > CELL_N > R42 > ground`. R42 is the only way back for the cell (N).

| Question | Answer | |
|---|---|---|
| Largest current in normal use | **33.0 mA**, usual 28, lowest 25.1. BQ21040 with 18.5 kOhm. The factor in the data sheet covers temperature and input voltage | C, D |
| Start | the charger holds its limit from the first moment. A stored charge of about 1.4 µC flows once if it fails | C |
| Charger U2 fails short | before: up to 161 mA until the cell's own protection reacts to the voltage. **Now U11 sees more than 38.1 to 52.6 mA in R42: charger off, head off, stored.** In the simulation: 0.36 A for 0.2 ms, then 0 | C, S |
| Current setting R25 wrong or shorted | same trip | S |
| Change-over parts D3 or Q6 fail short (a way round U2 and Q7) | the head has to cut: up to 0.16 A for 10 ms in the simulation, 0.3 s at most | S, C |
| Limiter in the head fails short | nothing changes for the cell, U2 still sets the current. If U2 fails as well, U11 still trips | S |
| Does the 0.08 to 0.16 A limit protect the battery? | **No.** Only cable, contacts and band board | C |
| Can one failed part push more than 60 mA into the cell for long? | **Not that I can find:** about 1 ms for U2 and R25, 0.3 s at most for D3 and Q6. Two can, when the first stays hidden: U11 dead, or R42 or D10 shorted, and then U2 shorted. Test A18 finds the first one | N, C |
| Trip in normal use? | 5.1 mA between the highest charge current and the lowest trip point | C |

What the new circuit is: R42 1 Ohm between cell minus and ground, comparator U11, reference from 3.3 V. It reacts only to current *into* the cell. D10 lies across R42 for the other direction, so that motor and short-circuit current do not heat R42 and the cell's own protection still sees a short.

**Open point (D):** the BQ21040 data sheet contradicts itself. One table recommends at most 10.8 kOhm (50 mA) at the ISET pin, another specifies 10 to 800 mA with up to 52 kOhm and gives limits for 25 to 60 mA. We use the second, with 18.5 kOhm. Test A16 decides. If the current is wrong there, U11 still guards the cell.

**Voltage:** U2 stops at 4.16 to 4.23 V (D). If its voltage control fails while the current stays normal, or D3 or Q6 fail short with a nearly full cell, only the protection board in the cell (4.225 to 4.325 V, D) and the program (4.30 V) are left. **A cell without a tested protection board must not be used.**

## 4. Temperature sensors

| | Sensor 1 | Sensor 2 |
|---|---|---|
| Part | MF55 103F3435, film, 10 kOhm ± 1 %, B25/85 3435 K ± 1 % (D). C394026 | same |
| Pads | J7, J8 | J9, J8 |
| Read by | comparators U9 (hot, shorted) and U10 (open), fed from the cable supply through R21 | charger U2 itself with its own 50 µA |
| Trips at | 34.7 to 37.7 °C (C) | 37.5 to 44.3 °C (C), below about 5 °C as well |
| What it does | stored fault, charger off, head off | charger pauses, **starts again by itself** |
| Place | flat on the lid side, middle of the cell | flat on the lid side, at the end near the motor |

- **Both must look healthy** before and during charging: sensor 1 blocks through U8 and Q7, sensor 2 blocks inside U2 (N).
- **Open or shorted:** found in hardware for both (N, S). They share the return pad J8; when it breaks, both read "open" and both stop (N).
- **Independent?** Electrically mostly: own sensor, own supply, own circuit, own switch-off. Shared: ground, J8. **Physically only partly:** own tape for each, but the same side of the cell and the same foam.
- **A sensor that slips off reads the air in the pod: no hardware notices that.** One slipped sensor leaves the other one at work. The program stops when they differ by 5 °C (P), but a slow drift below 5 °C stays unseen.
- Smallest correction, built in: flat sensors under a soft foam that presses them on even without tape. Check by touch before closing, test A11b.
- Both wrong but plausible: only the board switch U7 (50 °C), the skin side sensor TH3 (41 °C) and the current limits remain. **Heat that starts inside a damaged cell is not stopped by anything.**

## 5. The cell

| | **DNK 402020** | **LiPol LP402020** | others with this name |
|---|---|---|---|
| Source | [data sheet](https://www.fpbattery.com/wp-content/uploads/2024/05/fpbattery-402020-3.7V-120mAh-Lithium-Polymer-Battery-Specification.pdf), **"preliminary"** | [product page](https://li-polymer-battery.com/3-7v-rechargeable-li-polymer-battery-lp402020-120mah-with-pcm-and-wires/) only | [Ufine](https://www.ufinebattery.com/products/3-7-v-120mah-lithium-ion-battery-402020/), [YXL](https://www.globalsources.com/Lithium-polymer/lithium-battery-Booked-120-mA-402020-polymer-1195760228p.htm) |
| Nominal / full voltage | 3.7 / 4.2 V | 3.7 V / ? | 3.7 / 4.2 V |
| Lowest voltage | 2.5 V (protection) | ? | 2.4 V Ufine, 3.0 V YXL |
| Capacity | 120 mAh, no minimum. **Page title says 100** | 120 mAh, another page of the same maker 110 | YXL 120, at least 110 |
| Discharge | 120 mA steady | 120 mA | Ufine 120, YXL 180 |
| **Charge, at most** | **60 mA**, 24 advised | **60 mA** | 120 mA both |
| Charging temperature | 0 to 45 °C | ? | 0 to 45 °C |
| Protection | 4.275 ± 0.05 V, 2.5 ± 0.05 V, 3 to 5 A, short circuit. No delay times | "yes", no values | Ufine 4.28 ± 0.025 V, 2.5 to 4.5 A |
| Size | 22 ± 1 x 20 x 4. **No tolerance for width and thickness** | 4 x 20 x 20 (or 21), no tolerance | YXL 20 ± 2 x 20 ± 1 x **4.0 ± 0.5** |
| Certificates | "please consult sales" | a picture named IEC 62133, UN 38.3 | Ufine: MSDS |

**Neither cell can be bought today with sufficient papers.** Before buying: final data sheet or approval sheet, thickness and width with tolerance, capacity, UN 38.3 report and IEC 62133 certificate for exactly this model, price, date.

Fit (C, with the real board model): length 23.0 for the cell + 3.7 mm for wires and fuse, width 20.5, height 5.5 = cell 4.3 at most + 0.6 film sensor + 0.4 swelling + 0.2 squeezed foam. 0 collisions. YXL's tolerance shows that a "402020" can be 4.5 mm thick: **measure every cell, thicker than 4.3 goes back.**

## 6. Contacts

| | Band | Head |
|---|---|---|
| Part | turned part to our drawing, dome 2.4 mm. **No maker, no part number** | spring pin BWCD-L6.5W2.0H2.0, C2826552 |
| Material | open | brass, gold on nickel, thickness not stated (D) |
| Resistance, current | ? | 30 mOhm, 1.5 A, 10,000 times (D). We need 0.05 A |
| Sweat | **unsuitable until proven** | **unsuitable** |

- 0.75 µm of gold on nickel is gone after about 2.5 minutes at 5 V in warm salt water; rhodium-ruthenium showed no attack ([test of Umicore](https://mds.umicore.com/storage/ep/jot-ist-03-2021-long-lasting-mobile-devices-thanks-to-rhodium-en-20210901.pdf)). CCP states for its own platings at 5 V, 1 mA: gold below 1 minute, its best one 60 minutes ([presentation](https://www.ccpcontactprobes.com/sites/default/files/2020-12/CCP_Contact_Probes_Company_Presentation_20201210.pdf)). So even good plating only buys time: the head must not put voltage on wet contacts.
- **To be sourced before wearing:** 2 band contacts and 2 spring pins 2.0 x 6.5 mm per set, same plating on both: rhodium-ruthenium at least 0.5 µm over palladium or gold, or CCP "Super AP", with a written layer stack, a sweat test **with voltage**, and a nickel release report (EN 1811). No price found.
- Short circuit: limiter, lock, 7 checks a second (S). Wrong polarity: magnets push the head away, D2 blocks (N, S). ESD: D1 on both sides (N); no ESD test (?).
- Wet: a film of 5.9 kOhm or less is always refused, above 10 kOhm never (C). Between lies a grey zone with up to 0.8 mA.
- Open pins of the head are **not completely dead**: 4.7 V behind 47 kOhm, 0.1 mA at most (N, C). The band's contacts are held at 0 V by R4 (N).
- Can the head power a damaged band? A dry band whose signature is still right gets 5 V. The head sees overload, a wet film and a fault the band reports. It cannot see a damaged cell.

## 7. Charging while worn

**Now made hard by shape, without electronics.** (3.1: not excluded with a loose band, see [GATE.md](gate.md), section 6.) The lower shell of the head goes on under the whole pod, 6.1 mm thick. The pins sit at the inner end of that base, so they can only touch the contacts when the base lies where the wrist would be. Checked in CAD for every tilt from -20 to +20 degrees: the base would have to sink 6.2 mm into the arm (C).
Limit: a very loose band can be lifted off the arm that far. Then the pulse check of the program stops the charge (P), and the board says "CHARGE OFF THE WRIST ONLY". **Charging is allowed only with the band taken off.** Test C7. Anybody who prints an older head loses this protection.

## 8. When something fails

"CPU" = does the switch-off need a running processor. "Stays off" = stored until the owner releases it. Physical test needed: **every line**, the number is in the last column.

| Failure | What the hardware does | CPU | Who switches off | Longest time | Stays off | Evidence | Test |
|---|---|---|---|---|---|---|---|
| Band processor hangs | no heartbeat, latch opens | no | U11 (WD), U8, Q7 | 0.5 to 2.4 s | until it runs again | S, C | A14 |
| Head logic or clock fails | no fresh answer, 5 V off | no | C12, Q1 | 0.2 to 1.7 s | until repaired | S, C | A15 |
| Charging switch Q7 stuck on | charger works normally; any trip still cuts the head | no | Q10, head U3, Q1 | 0.3 s after a trip | yes | S | A13 |
| Charger U2 shorted | too much current in R42 | no | U11, U8, Q7 and head | about 1 ms | yes | S, C | A18 |
| Change-over D3 or Q6 shorted | too much current in R42; Q7 cannot help here | no | U11, Q10, head | 10 ms, 0.3 s at most | yes | S, C | A18 |
| Limiter U1 in the head shorted | none needed: U2 limits, U11 guards, fuses | no | - | - | hidden | N, S | A7 |
| Limiter U1 open | no 5 V | no | - | - | - | N | A4 |
| Sensor 1 open | U10 trips | no | U10, U8, Q7 and head | 10 ms | yes | S | A11 |
| Sensor 1 shorted | U9 trips | no | U9, U8, Q7 and head | 10 ms | yes | S | A11 |
| Sensor 2 open or shorted | U2 stops | no | U2 | about 10 ms | **no** | N, D | A11 |
| One sensor off the cell | **none** | **yes** | program, 5 °C apart. The other sensor still works | seconds | yes | P | A11b |
| Both plausible but wrong | **none at the cell.** U7 50 °C, TH3 41 °C, 33 mA | no | U7, U9 | ? | yes | N, C | A10, B5 |
| Cell wires swapped | Q9 stays off | no | Q9 | at once | - | S | A3 |
| Short behind the cell | protection board 3 to 5 A, fuse 0.5 A | no | cell, fuse | 10 ms, fuse seconds | cell: until charged | D | A19 |
| Short inside the cell | **nothing** | - | - | - | - | - | - |
| Contacts bridged | before: never 5 V. While on: cut | no | head U3, U1, Q1 | 0.3 s | over 0.16 A: until the cable is pulled | S, C | A7, C2 |
| Contacts wet | 5.9 kOhm or less: same | no | head U3 | 0.3 s | until dry | S, C | A6, C3 |
| Contact lost | latch clears; pins go back to 0.1 mA | no | U8, head U3 | 6 ms, head 0.2 s | - | S | A6 |
| Bluetooth lost | nothing changes, charging does not need it. Only releasing a fault does | no | - | - | - | N | - |
| Heartbeat circuit dead | a hanging processor is not noticed; all other trips work. The processor's own 4 s watchdog restarts it | - | - | - | hidden | N | A14 |
| Cell too hot | U9, then U2 | no | U9 or U2 | 10 ms after the limit | U9 yes | S, C | A10, B4 |
| Board too hot | U7 | no | U7 | 10 ms after the limit | yes | S, D | A10 |
| Skin side too hot | U9 | no | U9 | 10 ms after the limit | yes | S, C | A10, D1 |

**The common point was U8** (latch and fault memory in one chip). In prototype 3 a U8 that died in the "on" position silenced U7, U9, U10 and U11: a hot cell still got 29 mA (S). **3.1: the spare half of U10 now opens the charging switch directly**, 0 mA from 10 ms after the trip, with U8 dead or stuck (S). With U8 dead the fault is not stored, the head is not told, and the heartbeat is gone. One hidden case is left: a short inside U8 that holds the trip line at 3.3 V. So every band must still pass A10 to A20 after building. Details: [GATE.md](gate.md), section 4.

## 9. Critical requirements

| Requirement | N | D | C | S | P | M |
|---|---|---|---|---|---|---|
| Off by default | x | | | x | x | **no** |
| Cell never above 60 mA in normal use | x | x | x | x | | **no** |
| Same with one failed part | x | | x | x | | **no** |
| Cell never above 4.25 V in normal use | x | x | | | x | **no** |
| Same with one failed part (needs the cell's protection board) | | preliminary | | | x | **no** |
| Both sensors must be healthy | x | x | x | x | x | **no** |
| Slipped sensor is found | | | | | x | **no** |
| Heat faults stored without a processor | x | | | x | | **no** |
| Processor or clock hangs: off | x | | x | x | x | **no** |
| No 5 V on wet or shorted contacts | x | | x | x | | **no** |
| Contacts at 0 V while worn | x | | x | | | **no** |
| No charging on the wrist | | | CAD | | x | **no** |
| Contacts survive sweat | | **fails with gold** | | | | **no** |
| Skin below 41 °C | x | x | up to 43.1 in a fault | | | **no** |
| Swapped cell harmless | x | | | x | | **no** |

## 10. Manufacturing checks

| | Band | Charging head |
|---|---|---|
| ERC | 0 errors, 10 warnings | 0 errors, 1 warning |
| DRC (3.1) | 0 errors, 144 warnings, 0 unconnected | 0 errors, 15 warnings, 0 unconnected |
| Board against schematic | same | same |
| Exported files read back by a second program | no open, no short | no open, no short |
| Same with copper 0.04 mm thinner on each side | no open, no short | no open, no short |
| Direction, pin by pin against the shop's own shapes | 44 parts, 0 wrong, 0 unproven | 16 parts, 0 wrong, 0 unproven |
| Parts without a direction (3.1) | 86 | 41 |
| Kinds of parts: Basic / Preferred / Extended | 32 / 17 / 11 | 22 / 5 / 5 |
| Built again from a fresh copy (3.1) | same shapes, holes, parts list and positions | same |

**Every warning with reason and decision: [order/WARNINGS.md](../../hardware/checks/warnings.md).** In short:

| Warning | Number | Decision |
|---|---|---|
| Part outlines with their safety margin touch | 131 + 12 | acceptable, real bodies at least 0.30 mm apart |
| Closer than JLCPCB's table advises, all but one next to a leadless chip (0.32 to 0.98 mm, table 1.0) | 20 + 3 | **acceptable with risk** |
| Narrow copper notch | 5 | acceptable, thinner-copper test passes |
| Ground pad with one spoke | 8 + 3 | acceptable |
| Symbol differs from library, two-way pin on a supply | 10 + 1 | acceptable, on purpose |

The 13 pairs of 0.20 to 0.28 mm: 11 now meet the table, 2 were opened up but stay next to a leadless chip. The table with parts, gaps, nets and limits is in WARNINGS.md. JLCPCB's limits used: different pads 0.15 mm, pad to track 0.10 mm ([capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)); we have 0.18 and 0.127.

Scarcest parts on 27 December: BPW34S-Z 1,355, infrared LED 2,082, MMA8452Q 2,326 (no longer made), BQ21040 2,627; film sensor 346. **Not checked:** stock today, the shop's preview, the cart.

## 11. Sizes

| | Now | Prototype 2 |
|---|---|---|
| Band board | 42.0 x 22.0 x 1.0 mm, 4 layers | 40.0 x 22.0 |
| Head board | 26.0 x 21.0 x 1.0 mm, 2 layers | same |
| Pod | 45.1 x 25.1 x 10.45 mm, 53.9 mm with strap bars | 43.1 x 25.1 x 9.45, 51.9 |
| Head | 29.4 x 25.8 x 15.3 mm, base 25 mm further under the pod | 29.4 x 25.8 x 9.1 |

## 12. What changed, and why

| File | Why |
|---|---|
| `src/wband.py` | R42, D10, U11, R43 to R46, C44 to C46: current limit for the cell. Heartbeat check moved from U10 to the free half of U11. R25 18k: less current |
| `src/place.py`, `src/routes.json`, `src/cell_copper.py`, `board/` | 42 mm, wider gaps, cell pads at the end, copper areas |
| `src/route.py` | router can start from the last solution |
| `src/spacing.py`, `src/warning_list.py`, `src/orientation.py`, `src/verify.py` | check against the shop's table, new parts |
| `case/` | longer and higher pod, film sensors, base of the head |
| `firmware/` | time limit 6 h instead of 5 because the current is lower; 36 tests |
| `sim_wear.*`, `limits.*`, `thermal.*`, `cost.*` | new circuit, new numbers |
| `CELLS.md`, `SAFETY.md`, `TESTS.md`, `order/*.md` | as above. `order/REVIEW.md` is replaced by this file |

Not touched: `main`, `hardware/`, `firmware/`, `case/`, `app/` of the older band. The order files of the head were the same as in prototype 2; **in 3.1 they are new**. What 3.1 changed: [GATE.md](gate.md), section 2.

## 13. Order files

| | Folder | Files |
|---|---|---|
| Band | `order/wired_band/` | `loorp_wired_band_gerbers.zip`, `_BOM.csv`, `_CPL.csv` |
| Head | `order/charging_head/` | `loorp_charging_head_gerbers.zip`, `_BOM.csv`, `_CPL.csv` |

Settings, also in Chinese, and the note for the shop's engineer: [order/README.md](../../hardware/README.md). Older files of band **and head** must be deleted (3.1).

## 14. Cost, two complete devices in Shanghai

**Real quote, jlcpcb.com, 29 December 2026** (5 boards each, 2 assembled, Economic, 1.0 mm, before shipping and tax):

| | Band | Head | Together |
|---|---|---|---|
| Boards | $8.05 | $4.15 | $12.20 |
| Parts | $30.75 | $8.42 | $39.17 |
| Fee for Extended parts, $3.09 each | $33.99 (11) | $15.45 (5) | $49.44 |
| Set-up | $8.24 | $8.24 | $16.48 |
| Stencil | $1.55 | $1.55 | $3.10 |
| Placing | $2.44 | $0.95 | $3.39 |
| Confirm placement | $0.45 | $0.45 | $0.90 |
| Nitrogen | $0.86 | $0.86 | $1.72 |
| **Together** | **$86.33** | **$40.07** | **$126.40** |

The assembly remark and crystal Y2 can still cost extra after JLCPCB's review. My estimate was $102.07, the quote is 24 % higher. With this quote two devices cost **$174 to 231, or $87 to 115 each**, before JLCPCB's shipping and tax. All other lines are still estimates ([cost.txt](cost.txt)).

**The same bought at jlc.com in China: no line comes from a cart.** P = price list or published fee, A = my assumption. Yuan, 6.69 per dollar.

| | From | To | |
|---|---|---|---|
| Making the boards, 5 of each | ¥35 | ¥250 | A |
| Assembly: set-up, stencils, placing | ¥111 | ¥111 | P |
| Assembly: fees for 16 special parts | ¥320 | ¥400 | P/A |
| Electronic parts | ¥186 | ¥214 | P/A |
| Film sensors, memory chips, fuses | ¥41 | ¥53 | P |
| Cells, 5 pieces | ¥100 | ¥225 | A |
| Contacts, pins, magnets, motors, USB cables | ¥50 | ¥120 | A |
| Pods, heads, covers, straps, glue | ¥100 | ¥240 | A |
| Shipping in China | ¥30 | ¥60 | A |
| Tax | in the prices | | P |
| **Together** | **¥973 = $146** | **¥1,674 = $250** | |
| **Per device** | **$73** | **$125** | target $50: **missed** |
| Extra: programmer | ¥80 | | A |
| Extra, needed before wearing: sweat-proof contacts, once | ¥400 | ¥1,000 | A |

## 15. What only a real prototype can show

[TESTS.md](../tests.md) has every test with its pass value; the column for measured values is empty. The ones that decide:

1. **A16, A18:** charge current, and the trip of the second limit.
2. **A10, A11, A11b:** heat trips, sensors open, shorted, off the cell.
3. **A13 to A15:** second way out through the head, both heartbeats.
4. **A19:** short circuit behind a real cell protection board.
5. **B1, B4, B5:** the real cell: size, papers, heat while charging, also under a blanket.
6. **C3, C7:** sweat on the contacts with voltage, head on a worn band.
7. **D1 to D7:** skin temperature, materials, pulse while moving, radio on the wrist, one week of wearing.

The simulation has 64 cases (3.1) and all pass. It uses simple models: it shows logic and timing, nothing about real parts, heat or sweat.

## 16. Part swaps that were checked and rejected

Checked on 29 December 2026 to save JLCPCB's fee of $3.09 for each kind of Extended part. **Result: no swap. Every part stays in BOM and CPL, JLCPCB solders all of them.** Only U4 is soldered by hand, as before. The best plan without losing a protection would have saved $9.27 per order.

Basic and Preferred parts cost no fee on the Economic line ([JLCPCB](https://jlcpcb.com/help/article/pcb-assembly-faqs)). I went through a [list of the 1,546 parts without a fee](https://lrks.github.io/jlcpcb-economic-parts/active.html), read on 29 December, made by a private person. Prices are from the parts list of 27 December. Limits are calculated (C).

| Part | Idea | Why not |
|---|---|---|
| **Fuse F1, band and head** | same part, soldered by hand, $3.09 each | a hidden bridge or swapped fuses work like good ones and nobody notices. No fuse is free of the fee. JLCPCB solders them, test A0 looks at them |
| **Light sensors PD1, PD2** (BPW34S-Z) | same part, soldered by hand, $3.09 | PD2 is 0.18 mm from R47, which belongs to a protection. No free one |
| Infrared LED | leave it out, about $3.19 | blood oxygen is gone. Too small (0603) for a safe joint by hand |
| Thermistors TH1, TH3 (10k) | by hand | 0402. A bad joint reads "cold": no trip, and nobody notices. No free one |
| Board switch U7 (TMP302A) | thermistor and one more LM393B, about $2.80 less | an open thermistor never trips, unnoticed. The only sensor of another type is lost. No room on the board |
| Comparators, 3 x LM393B | ordinary LM393 (C7955) without a fee, about $4 less | **weaker protection.** Current trip 38.1 to 52.6 mA becomes 33.2 to 57.7: up to 33.0 is normal charging, 60 is the limit of the cell. Cell trip 34.7 to 37.7 °C becomes 34.0 to 38.4, skin trip 39.7 to 43.1 °C becomes 38.9 to 44.0. Larger case, no room |
| Charger U2 (BQ21040) | by hand | a bad joint at pin 1 charges without the temperature check, unnoticed |
| Charger U2 | TP4054, TP4056, TP4057 without a fee | no input for a temperature sensor |
| Latches (SN74HCS74), limiter of the head (TPS25200) | another part, or by hand | no free one. No legs on the case: joints cannot be seen |
| USB-C socket | by hand, $3.09 | gaps of 0.27 mm next to 5 V, and before the fuse |
| Processor (nRF52832), 32 MHz crystal | another part, or by hand | no free one. No legs |
| Motion sensor (MMA8452Q) | MPU-6050, the only free one | $20.19 each instead of $3.15: about $31 more for two bands, fee already taken off |
| Motion sensor | SC7A20HTR, C19274408, about $0.29 | keeps the fee. Saves about $6 on parts, needs a new footprint and a new program. Worth a look when the MMA8452Q runs out (it is no longer made) |
| Both boards in one panel | one order instead of two | JLCPCB [charges extra](https://jlcpcb.com/help/article/in-what-cases-will-there-be-charged-extra) for different designs, for assembly panels too. The nubs of the panel would sit at edges with 0.25 mm of room |

Rule for the next try: a protection part is only swapped when the new limits are at least as tight, an open or bad joint is still noticed, and the joint can be seen or measured.
