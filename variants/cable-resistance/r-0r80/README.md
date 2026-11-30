# R_cable = 0.80 Ω — the design baseline

This is the case the rest of the repository is built on. Everything in `docs/` assumes it.

**Provenance: measured, but indirectly.** A whole-circuit resistance reading of ≈2 Ω, minus the
0.19 Ω coil, leaves ≈0.8 Ω in the cables and connections. It has never been confirmed with a
four-wire measurement of the cable run on its own.

![R_cable = 0.80 ohm](figures/r-0r80.png)

Source: [../cable_resistance.py](../cable_resistance.py) · [outputs/r-0r80.txt](outputs/r-0r80.txt)

| At V+ = 12 V | |
|---|---|
| Loop resistance R | **0.99 Ω** |
| τ = L/R | 384 µs |
| LDC steady at 2.5 A | 9.53 V (7.53 V of compliance margin) |
| **Driver dissipation** | **23.81 W — 95 % of the 25 W no-airflow rating** |
| Cable dissipation | 5.00 W |
| Coil dissipation | 1.19 W |
| Total | 30.00 W |
| Ramp-up 0 → 2.5 A | 109 µs |
| **Ramp-down to 10 %** | **96 µs** |
| Fault freewheel to 10 % | 69 µs |
| Peak LDC on the working ramp | 20.95 V |
| Clamp threshold | 23.07 V |
| V+ that hits 25 W / 35 W | 12.47 V / 16.48 V |

## What this case is good at

**The 5 W in the cables is doing useful work.** It is 5 W that does *not* have to leave the
driver package. At 12 V the driver is already at 95 % of its no-airflow rating with that help;
without it, it would be at 108 %. The cable resistance is free, distributed ballast — the one
piece of this design nobody specified and nobody has to pay for.

## What it costs

- **12 V is only 0.47 V below the 25 W thermal wall** (which lands at 12.47 V). That margin is
  why the 40 mm fan is a core part and not an optional extra — 5.5 CFM moves the wall to 16.48 V.
- Ramp-up is 109 µs, about 8 µs slower than a 0.30 Ω loop would manage at the same rail. In
  exchange the driver runs 3.1 W cooler, which is the better side of that trade.

See [../README.md](../README.md) for the comparison against other cable resistances and the
reasoning behind the verdict.
