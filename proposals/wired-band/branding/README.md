# loorp branding

![Logo sheet](logo/logo_sheet.png)

## The idea

**One strap, folded once, is an L.** The slit is the edge of the upper layer, the 45° corner is the fold. It says strap, L and movement in two shapes, and it is the thing you really do when you put the band on: the strap goes over the bar and folds back.

It has no wave, no pulse line and no heart, and it does not look like the mark of another band that I know of. **No trademark search was done.** Do one before selling anything under this name.

## Files

| | Black | White |
|---|---|---|
| Symbol, 24 px or 12 mm and up | [svg](logo/symbol_black.svg), [png](logo/symbol_black.png) | [svg](logo/symbol_white.svg) |
| Small symbol, 12 to 24 px, 5 to 12 mm | [svg](logo/symbol_small_black.svg) | [svg](logo/symbol_small_white.svg) |
| Solid symbol, smaller than that | [svg](logo/symbol_solid_black.svg) | [svg](logo/symbol_solid_white.svg) |
| Wordmark | [svg](logo/wordmark_black.svg), [png](logo/wordmark_black.png) | [svg](logo/wordmark_white.svg) |
| Lockup, symbol above wordmark | [svg](logo/lockup_black.svg) | [svg](logo/lockup_white.svg) |
| App icon | [svg](logo/app_icon.svg), [png](logo/app_icon.png) | |
| For engraving or milling, outline only | [svg](logo/symbol_engraving.svg) | |

All are drawn from numbers by [`logo/make_logo.py`](logo/make_logo.py). The CAD of the pod takes the symbol from the same script.

## Rules

- One colour: Ink `#111214`, or white on dark. No gradient, no shadow, no outline.
- Clear space: one strap width (24 of 84 units) on every side.
- Symbol **above** the wordmark, never directly beside it: that reads "LLOORP".
- Do not rotate, slant or mirror it. Do not close the slit by hand: take the solid version.
- In a sentence the name is written `loorp`. The wordmark is drawn in capitals.

| Colour | | Use |
|---|---|---|
| Ink | `#111214` | logo, text |
| Paper | `#F4F3F0` | background |
| Graphite | `#2A2C30` | pod, dark surfaces |
| Steel | `#7C8188` | second text, large sizes only on Paper |
| Signal | `#1FA85B` | live data only, never in the logo. It stands for the green light of the sensor |

Type: **Inter**, SemiBold for headlines, Regular for text (free, SIL Open Font License).

## The symbol on the pod

9.0 x 6.6 mm in the middle of the lid, raised 0.3 mm, small version of the symbol. It stands upright when the arm points away from you. The lid keeps its full 0.9 mm below, no sensor, contact or antenna is touched, and the board was not changed for it. The pod is 10.75 mm thick there instead of 10.45.

It is printed in one piece with the pod, so it comes out **black on black**. The pictures show it filled with white paint: wipe paint over it, then rub the flat top clean the other way round, or use a paint pen. Black on black is the quieter version and costs nothing.

## The strap in the pictures

Woven nylon, black, 20 mm wide, about 1.3 mm thick, one piece. Each end goes up through its slot, over the bar and back onto itself, held by hook and loop, with two seams. For wearing it has to be **elastic** nylon, because the strap presses the light sensor onto the skin. The strap is a standard part to buy; only the pod is ours.

## Pictures

**All of these are renders. No device has been built, so there is no photo.**

| | |
|---|---|
| ![Hero](renders/hero.jpg) | ![Three-quarter view](renders/three_quarter.jpg) |
| Band | From the side of the charging contacts |
| ![Top](renders/top.jpg) | ![Side](renders/side.jpg) |
| Top, with the symbol | Side. Drawn with the older 0.8 mm board: 10.25 mm, now 10.45 |
| ![Underside](renders/underside.jpg) | ![Charging head](renders/charging.jpg) |
| Skin side: two light sensors, five lamps between them, strap laid open | Charging head and pod, both contact sides, strap taken off. The band must be **off the wrist** to charge |
| ![Set](renders/complete.jpg) | ![Exploded view](renders/exploded.jpg) |
| One complete set | From the top: pod with symbol, contacts and magnets, film sensors, cell, motor, board, skin plate |

### Where they come from, and where they differ from the CAD

Pod, skin plate, contacts, magnets, cell, motor, charging head: tessellated from [`case/wired_case.py`](../case/wired_case.py), not one size changed. The board comes out of KiCad with its real parts, tracks and print. The path tracer, the materials and the light are in [`tools/`](tools), written for this project. How to run it: [`tools/README.md`](tools/README.md).

| Shown | Real |
|---|---|
| Symbol in white | printed black, white only after painting |
| Smooth matt surface | a resin or PETG print shows fine layers |
| Strap: shape, weave, stitching | my model of a strap you can buy. Not part of the CAD |
| Clear resin in the three windows | the CAD has the openings, the resin is poured by hand |
| Gold contacts | plating is open. Gold does not survive sweat |
| Contacts and magnets float beside the pod in the exploded view | they are glued into the side wall |
| Exploded view without strap, wires, foam, glue | they exist, see [the wiring picture](../images/wiring.png) |
| Chip U8 | the library has no 3D shape for it. It faces the skin side and is not seen |
| Contact cover for wearing | not shown, because it would hide the contacts: [picture](../images/cover_on.png) |

Nothing is hidden to make it look better: the slot between pod and strap, the raised contact field on one side and the full thickness are visible.
