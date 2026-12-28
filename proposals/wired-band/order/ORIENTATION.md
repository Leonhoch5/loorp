# Direction of every part

Made by `src/orientation.py` from the exported files. **Datasheet** = pin order of the maker, compared with our circuit. **On the board** = where pin 1 or the cathode lies, seen from the parts side with the writing upright (same as `check_directions.png`).

**How the angle was proven.** JLCPCB places its own library shape, and its zero angle differs from KiCad's. For each part number the pads of that shape were taken from public copies of the library (sources below). Turned to the angle in the CPL file, every pin must land on the pad with the same number. `src/check_placement.py` repeats this from the exported files. JLCPCB's own preview is still the last word: the library can change.

## Band

| Part | Maker's number | JLCPCB no. | Case | Datasheet | Pin 1 / cathode on the board | Angle in KiCad | Library turn | **Angle in CPL** | Largest pad error | State |
|---|---|---|---|---|---|---|---|---|---|---|
| D1 | SMF5.0CA | C19077498 | D | both ways round the same (CA type) | no direction | 180° | 0° | **180°** | 0.34 mm | **proven** |
| D2 | B5817WS | C7420329 | D | bar = cathode. B5817WS (maker Hongjiacheng) | right | 180° | 180° | **0°** | 0.01 mm | **proven** |
| D3 | BAT54CW | C22392482 | SOT-323 | 1, 2 = anodes, 3 = cathode. BAT54CW | top left | 0° | 180° | **180°** | 0.02 mm | **proven** |
| D6 | 1N5819WS | C191023 | D | bar = cathode. 1N5819WS | bottom | 90° | 0° | **90°** | 0.12 mm | **proven** |
| D7 | 1N4148WS | C2128 | D | bar = cathode. 1N4148WS | right | 180° | 0° | **180°** | 0.12 mm | **proven** |
| D8 | BAS70WS | C7502716 | D | bar = cathode. BAS70WS | bottom | 90° | 0° | **90°** | 0.09 mm | **proven** |
| LED1 | KT-0805G | C2297 | LED | cathode mark = minus | left | 0° | 0° | **0°** | 0.11 mm | **proven** |
| LED2 | KT-0805G | C2297 | LED | cathode mark = minus | left | 0° | 0° | **0°** | 0.11 mm | **proven** |
| LED3 | KT-0805G | C2297 | LED | cathode mark = minus | left | 0° | 0° | **0°** | 0.11 mm | **proven** |
| LED4 | KT-0603R | C2286 | LED | cathode mark = minus | left | 0° | 0° | **0°** | 0.04 mm | **proven** |
| LED5 | XL-1608IRC940 | C965886 | LED | cathode mark = minus | left | 0° | 0° | **0°** | - | **NOT PROVEN, check in the preview** |
| LED6 | KT-0805G | C2297 | LED | cathode mark = minus | right | 180° | 0° | **180°** | 0.11 mm | **proven** |
| LED7 | KT-0603R | C2286 | LED | cathode mark = minus | right | 180° | 0° | **180°** | 0.04 mm | **proven** |
| PD1 | BPW34S-Z | C67891 | Osram | wide lead = cathode. Osram BPW34S | bottom | 90° | 180° | **270°** | 0.00 mm | **proven** |
| PD2 | BPW34S-Z | C67891 | Osram | wide lead = cathode. Osram BPW34S | bottom | 90° | 180° | **270°** | 0.00 mm | **proven** |
| Q1 | BSS138 | C7420339 | SOT-23 | 1 = gate, 2 = source, 3 = drain. BSS138 | top left | 0° | 180° | **180°** | 0.08 mm | **proven** |
| Q2 | BSS138 | C7420339 | SOT-23 | 1 = gate, 2 = source, 3 = drain. BSS138 | top left | 0° | 180° | **180°** | 0.08 mm | **proven** |
| Q3 | BSS138 | C7420339 | SOT-23 | 1 = gate, 2 = source, 3 = drain. BSS138 | top left | 0° | 180° | **180°** | 0.08 mm | **proven** |
| Q4 | BSS138 | C7420339 | SOT-23 | 1 = gate, 2 = source, 3 = drain. BSS138 | top left | 0° | 180° | **180°** | 0.08 mm | **proven** |
| Q5 | BSS138 | C7420339 | SOT-23 | 1 = gate, 2 = source, 3 = drain. BSS138 | bottom left | 90° | 180° | **270°** | 0.08 mm | **proven** |
| Q6 | AO3401A | C15127 | SOT-23 | 1 = gate, 2 = source, 3 = drain. AO3401A | top left | 0° | 180° | **180°** | 0.28 mm | **proven** |
| Q7 | AO3401A | C15127 | SOT-23 | 1 = gate, 2 = source, 3 = drain. AO3401A | top left | 0° | 180° | **180°** | 0.28 mm | **proven** |
| Q8 | 2N7002W | C7420322 | SOT-323 | 1 = gate, 2 = source, 3 = drain. 2N7002W | top left | 0° | 180° | **180°** | 0.02 mm | **proven** |
| U1 | nRF52832-QFAA-R | C77540 | QFN-48-1EP_6x6mm_P0.4mm_ | pin 1 = DEC1, dot on the case. Nordic nRF52832 QFAA | bottom right | 180° | 270° | **90°** | 0.04 mm | **proven** |
| U2 | BQ21040DBVR | C202311 | SOT-23-6 | pin 1 = TS, 2 = OUT, 6 = IN. TI BQ21040 DBV | bottom right | 180° | 180° | **0°** | 0.21 mm | **proven** |
| U3 | XC6206P332MR-G | C5446 | SOT-23-3 | pin 1 = VSS, 2 = VOUT, 3 = VIN. Torex XC6206 SOT-23 | top left | 0° | 180° | **180°** | 0.14 mm | **proven** |
| U5 | MMA8452QR1 | C11360 | NXP | pin 1 = VDDIO, 14 = VDD, dot on the case. NXP MMA8452Q | top left | 0° | 0° | **0°** | 0.08 mm | **proven** |
| U6 | MCP6002T-I/SN | C7377 | SOIC-8 | pin 1 = OUT A, 4 = VSS, 8 = VDD. Microchip MCP6002 | top left | 0° | 270° | **270°** | 0.30 mm | **proven** |
| U7 | TMP302ADRLR | C2877557 | SOT-563 | pin 1 = TRIPSET0, 3 = OUT, 5 = VS. TI TMP302 | bottom left | 90° | 270° | **0°** | 0.01 mm | **proven** |
| U8 | SN74HCS74BQAR | C2919014 | DHWQFN-14-1EP_2.5x3mm_P0 | pin 1 = 1CLR, 7 = GND, 14 = VCC. TI SN74HCS74 BQA | top | 0° | 270° | **270°** | 0.04 mm | **proven** |
| U9 | LM393BIDDFR | C2866191 | TSOT-23-8 | pin 1 = 1OUT, 4 = GND, 8 = V+. TI LM393B DDF | top left | 0° | 270° | **270°** | 0.12 mm | **proven** |
| Y1 | XL7EL89CKI-111YLC-32M | C2965582 | Crystal_SMD_2016-4Pin_2. | pins 1 and 3 = crystal, same after half a turn | top left | -90° | 0° | **270°** | 0.00 mm | **proven** |
| Y2 | Q13FC13500004 | C32346 | Crystal_SMD_3215-2Pin_3. | no direction | no direction | 180° | 180° | **0°** | 0.00 mm | **proven** |

Parts without a direction (resistors, ceramic capacitors, inductor, fuse, thermistor). All capacitors are ceramic, none is polarised:

| Parts | Maker's number | JLCPCB no. | Case |
|---|---|---|---|
| C1 C11 C3 C5 | CL05A105KA5NQNC | C52923 | C_0402_1005Metric |
| C12 C13 C14 C23 C24 C27 C30 C32 C33 C35 C36 C7 C8 | CL05B104KO5NNNC | C1525 | C_0402_1005Metric |
| C15 | CL05A475MP5NRNC | C23733 | C_0402_1005Metric |
| C16 C17 | 0402CG120J500NT | C1547 | C_0402_1005Metric |
| C18 C19 | 0402CG180J500NT | C1549 | C_0402_1005Metric |
| C2 C29 C39 | 0402B102K500NT | C1523 | C_0402_1005Metric |
| C20 | 0402CG1R0C500NT | C1550 | C_0402_1005Metric |
| C25 | 0402CG220J500NT | C1555 | C_0402_1005Metric |
| C26 C31 C34 C37 | CL05B103KB5NNNC | C15195 | C_0402_1005Metric |
| C28 | CL10A226MQ8NRNC | C59461 | C_0603_1608Metric |
| C4 C6 | CL05A106MQ5NUNC | C15525 | C_0402_1005Metric |
| C9 | 0402CG101J500NT | C1546 | C_0402_1005Metric |
| F1 | JK-SMD0805-020-30V | C516070 | Fuse_0805_2012Metric |
| L1 | SDCL1005C3N9STDF | C14033 | L_0402_1005Metric |
| R1 | 0402WGF3303TCE | C25778 | R_0402_1005Metric |
| R10 R9 | 0402WGF3300TCE | C25104 | R_0402_1005Metric |
| R11 | 0402WGF2203TCE | C25767 | R_0402_1005Metric |
| R12 R25 R29 R3 R4 | 0402WGF1002TCE | C25744 | R_0402_1005Metric |
| R13 R34 | 0402WGF1001TCE | C11702 | R_0402_1005Metric |
| R14 R27 | 0402WGF2003TCE | C25764 | R_0402_1005Metric |
| R15 R2 R20 R22 R23 R24 R28 R31 R36 R8 | 0402WGF1003TCE | C25741 | R_0402_1005Metric |
| R16 | 0402WGF5102TCE | C25794 | R_0402_1005Metric |
| R17 | 0402WGF2201TCE | C25879 | R_0402_1005Metric |
| R18 R19 | 0402WGF100JTCE | C25077 | R_0402_1005Metric |
| R21 R32 R33 | 0402WGF4702TCE | C25792 | R_0402_1005Metric |
| R26 | 0402WGF5100TCE | C25123 | R_0402_1005Metric |
| R30 | 0402WGF1502TCE | C25756 | R_0402_1005Metric |
| R35 | 0402WGF5601TCE | C25908 | R_0402_1005Metric |
| R5 R6 | 0402WGF1004TCE | C26083 | R_0402_1005Metric |
| R7 | 0402WGF0000TCE | C17168 | R_0402_1005Metric |
| TH3 | NCP15XH103F03RC | C77131 | R_0402_1005Metric |

## Charging head

| Part | Maker's number | JLCPCB no. | Case | Datasheet | Pin 1 / cathode on the board | Angle in KiCad | Library turn | **Angle in CPL** | Largest pad error | State |
|---|---|---|---|---|---|---|---|---|---|---|
| D1 | SMF5.0CA | C19077498 | D | both ways round the same (CA type) | no direction | 90° | 0° | **90°** | 0.34 mm | **proven** |
| D2 | KT-0805G | C2297 | LED | cathode mark = minus | right | 180° | 0° | **180°** | 0.11 mm | **proven** |
| J1 | TYPE-C-31-M-17 | C283540 | USB_C_Receptacle_HRO_TYP | A12 at the right, opening over the board edge. HRO TYPE-C-31-M-17 | top right | 0° | 0° | **0°** | 0.12 mm | **proven**; centre moved 1.25 mm, look at its position |
| Q1 | AO3401A | C15127 | SOT-23 | 1 = gate, 2 = source, 3 = drain. AO3401A | top left | 0° | 180° | **180°** | 0.28 mm | **proven** |
| Q2 | 2N7002W | C7420322 | SOT-323 | 1 = gate, 2 = source, 3 = drain. 2N7002W | bottom right | 180° | 180° | **0°** | 0.02 mm | **proven** |
| U1 | ATTINY202-SSNR | C2052951 | SOIC-8 | pin 1 = VDD, 8 = GND, 6 = UPDI. Microchip ATtiny202 | bottom left | 90° | 270° | **0°** | 0.24 mm | **proven** |

Parts without a direction (resistors, ceramic capacitors, inductor, fuse, thermistor). All capacitors are ceramic, none is polarised:

| Parts | Maker's number | JLCPCB no. | Case |
|---|---|---|---|
| C1 | CL05A105KA5NQNC | C52923 | C_0402_1005Metric |
| C2 C3 | CL05B104KO5NNNC | C1525 | C_0402_1005Metric |
| F1 | JK-SMD0805-020-30V | C516070 | Fuse_0805_2012Metric |
| R1 R2 | 0402WGF5101TCE | C25905 | R_0402_1005Metric |
| R10 R9 | 0402WGF1001TCE | C11702 | R_0402_1005Metric |
| R3 R4 R6 R7 | 0402WGF1003TCE | C25741 | R_0402_1005Metric |
| R5 | 0402WGF4702TCE | C25792 | R_0402_1005Metric |
| R8 | 0805W8F100KT5E | C25271 | R_0805_2012Metric |

## Sources of the library shapes

| JLCPCB no. | Library shape | Proof | Found in |
|---|---|---|---|
| C77540 | QFN-48_L6.0-W6.0-P0.40-BL-EP3.8 | same part number | 3351666087/solar-vest |
| C202311 | SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | same library ID as a sister part (for example C10426); a public audit of another board with this very part (iandchasse/silkscreen-pcb) also found 180 | cjheath/jlcpreferred |
| C5446 | SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR | same part number | cjheath/jlcpreferred |
| C7377 | SOIC-8_L4.9-W3.9-P1.27-LS6.0-BL | same part number | cjheath/jlcpreferred |
| C2919014 | DQFN-14_L3.0-W2.5-P0.50-BL-EP | same part number | da1sh1n/Alvea |
| C15127 | SOT-23_L2_9-W1_3-P1_90-LS2_4-BR | same part number | lewipewi/harpy-board |
| C7420339 | SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR | same part number | cjheath/jlcpreferred |
| C7420322 | SOT-323-3_L2.0-W1.3-P1.30-LS2.1-BR | same part number | cjheath/jlcpreferred |
| C22392482 | SOT-323-3_L2.0-W1.3-P1.30-LS2.3-BR | same part number | cjheath/jlcpreferred |
| C2965582 | CRYSTAL-SMD_4P-L2_0-W1_6-BL | same part number | kf1375/ble6-usb-dongle |
| C32346 | FC-135R_L3.2-W1.5 | same part number, no polarity | gschuk/dumb-watch |
| C19077498 | SOD-123FL_L2.7-W1.8-LS3.8-BI | same part number, works both ways round | cjheath/jlcpreferred |
| C7420329 | SOD-323_L1.7-W1.3-LS2.5-FD | same part number; library: 1 = anode, bar on the right | cjheath/jlcpreferred |
| C191023 | SOD-323_L1.8-W1.3-LS2.5-RD | same part number; library: 1 = cathode | cjheath/jlcpreferred |
| C2128 | SOD-323_L1.8-W1.3-LS2.5-RD | same part number; library: 1 = cathode | cjheath/jlcpreferred |
| C7502716 | SOD-323_L1.7-W1.3-LS2.6-RD-1 | same part number; library: 1 = cathode, bar on the left | cjheath/jlcpreferred |
| C2297 | LED0805-R-RD | same part number; library: 1 = anode, 2 = cathode | cyberknet/water-sensor-cutoff |
| C2286 | LED-SMD_L1_6-W0_8-R-RD | same part number; library: 1 = anode, 2 = cathode | KreativeName1/Renault-PiDash |
| C283540 | USB-C-SMD_10P-P1.00-L6.8-W8.9 | same part number; the library centre lies 1.25 mm nearer to the contacts | Takazudo/zudo-pd |
| C67891 | SENSOR-TH_BPW34S-Z | same part number; library: 1 = anode, 2 = cathode with the wide pad; Osram: wide lead = cathode | slimcdk/kicad-libraries |
| C2052951 | SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL | same library ID as a sister part (for example C10640) | cjheath/jlcpreferred |
| C11360 | QFN-16_L3.0-W3.0-P0.50-TL_MMA8452QR1 | same part number | zOnlyKroks/pcb-consortium, Misc |
| C2877557 | SOT-5X3-6_W1.6-L1.2-P0.50-LS1.6-BL | same library ID, read from the file itself | cryptable/raspberry-sx, symbols |
| C2866191 | TSOT-23-8_L2.9-W1.6-P0.65-LS2.8-BL | same library ID, read from the file itself | anonsaber/pcie-to-m2, datasheets |
| C14033 | L0402 | same part number, no polarity | cjheath/jlcpreferred |
| C1550 | C0402 | same part number, no polarity | cjheath/jlcpreferred |
| C25767 | R0402 | same part number, no polarity | cjheath/jlcpreferred |
| C25778 | R0402 | same part number, no polarity | cjheath/jlcpreferred |
| C25908 | R0402 | same part number, no polarity | cjheath/jlcpreferred |

Library IDs per part number: public list in Averyy/pcbparts-mcp (October 2026). Two parts with the same ID use the same shape.

**LED5 (XL-1608IRC940):** no copy of its shape was found. Its angle is the one of the other 0603 LEDs. If it is wrong, only the blood oxygen measurement fails; nothing is damaged.
