# Versions of the band with magnetic charging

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
