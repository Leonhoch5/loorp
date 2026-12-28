# Versions of the band with magnetic charging

## Prototype 3.1, 29 December 2026 (branch `v0.2`)
- **A dead U8 can no longer silence the heat and current trips.** The spare half of U10 opens the charging switch directly; one more resistor (R47). The same path covers a fault memory whose release line is stuck low.
- Copper on both boards 0.30 mm from the edge (was 0.23), Q6 moved from 0.10 to 0.44 mm.
- **Order files of band and head are new.** Both boards carry the mark 3.1. The files of prototype 3 stay in git at `9da71be`; do not mix them.
- Pod: 1.3 mm recess under the strap bars, rounded bar edges, L symbol raised 0.3 mm on the lid. Outside size unchanged except for the symbol.
- Skin plate: three spots with more room for the parts.
- [GATE.md](GATE.md): last engineering gate with separate verdicts. New checks: pair check from the net lists, mechanics, copper shapes against the board file.
- [branding/](branding/README.md): symbol, wordmark, renders.

## Prototype 3, 28 December 2026 (branch `v0.2`, commit `9bef777`)
- Second current limit for the cell: trips at 38 to 53 mA, without a processor. A broken charger could push 161 mA into a 60 mA cell before.
- Charge current 25 to 33 mA instead of 44 to 58.
- Base of the head reaches under the whole pod: no charging on the wrist.
- Flat film sensors instead of beads that did not fit and are no longer made.
- Band board 42 x 22 mm, pod 45.1 x 25.1 x 10.25 mm: room for the largest cell with its wires.
- Cell pads next to their protection parts, copper areas for a short circuit.
- All pairs of parts at least 0.30 mm apart, every pair checked against JLCPCB's table.
- [AUDIT.md](AUDIT.md) with separate verdicts for boards, cell, charging safety and mechanics.
- Files of the charging head board: unchanged.

## Prototype 2, 28 December 2026 (commit `8e6915b`)
- Head without processor, heartbeat, stored faults, swapped-cell protection, contact cover, charging program.
