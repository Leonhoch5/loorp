# Cost report

$47.99 is only the bill for the boards at JLCPCB. This is the whole picture. Prices of 22 to 27 December 2026. **P** = price list, **A** = assumption. $1 = €0.89, the rate of an eBay page used here.

## One device, if you build two

| | Per device | |
|---|---|---|
| **Boards:** band 1/2 of 5, pack 1/2 of 5 | $2.00 | P |
| **Assembly of the band:** setup, stencil, special parts, placement | $12.90 | P |
| **Parts on the band** | $9.10 | P |
| Memory chip, soldered by you | $2.57 | P |
| **Parts of the pack**, soldered by you | $2.40 | P |
| Thermistor, 100k | $0.30 | A |
| **Cells:** 402020 with protection ($3.45, P), 502530 with protection ($5, A) | $8.45 | |
| **Mechanics:** motor $1.50, wire and ferrite $3, strap $5, filament, resin and glue $1.50 | $11.00 | A |
| **Together, before shipping and tax** | **about $49** | |

So one device costs about $50 in material **only because the fixed costs are shared by two**. If only one of the two works, it costs nearly twice as much.

## What a first order really costs in Germany

Since July 2026 the EU charges €3 duty for each customs number in a parcel, and since November another €2 handling for each line ([JLCPCB](https://jlcpcb.com/help/article/eu-customs-reform-faq)). A bag of mixed parts from China has many customs numbers.

| | A: you solder the pack | B: JLCPCB solders everything |
|---|---|---|
| JLCPCB | $48 | $77 |
| Spare parts JLCPCB adds | $1 to 3 (A) | $2 to 6 (A) |
| Shipping | $10 (A) | $10 (A) |
| Loose electronic parts from China | $10 | none |
| Their shipping and duty, 5 numbers | $36 (A) | none |
| Duty and handling for the boards | $6 (A) | $6 (A) |
| VAT 19 % | about $20 | about $18 |
| Cells, motor, strap and so on for two | $39 | $39 |
| **Together, for two devices** | **about $170** | **about $155** |

**B is probably cheaper in total and much easier, although it breaks the $50 limit at JLCPCB.** Or keep A and buy the pack parts in a shop inside the EU, where the duty does not apply. Look at the real numbers in the cart before you decide: shipping and the number of customs lines are assumptions.

A tool you may not have: an SWD programmer, about $12 (A).

## Later: a small series (rough)

| Per device | 100 pieces | 1,000 pieces |
|---|---|---|
| Parts, band and pack | $10.10 | $8.50 |
| Assembly at the same prices | $1.00 | $0.65 |
| Boards | $1.20 (A) | $0.70 (A) |
| Cells, motor, coils, strap, case | $14 (A) | $9 (A) |
| Work: coils, glue, flash, test, 30 and 15 minutes | not included | not included |
| **Material** | **about $26** | **about $19** |

Not in there: a motion sensor that is still made, approvals (radio, battery transport, EMC: easily five figures), rejects, returns.

## Where money can be saved

| Idea | Saves | Loses |
|---|---|---|
| Leave out the infrared LED | $3.13 an order | blood oxygen, which is only a rough guess anyway |
| Smaller memory chip | nothing: the 16 MB one is the only one found without the $3.07 fee | |
| One cell size for band and pack | about $1 | pack fills the band only 0.4 times |
| No pack, charge by wire | about $15 a device | the main idea of the project |

**Not a place to save:** cells without protection board, no thermistor, no fuse.
