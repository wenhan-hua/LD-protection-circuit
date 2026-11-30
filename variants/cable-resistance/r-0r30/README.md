# R_cable = 0.30 Ω — thicker or shorter cables

What would change if the cable run were re-done with heavier gauge, shorter runs, or better
crimps. **Verdict: don't fit it.** The full reasoning is in [../README.md](../README.md).

**Provenance: assumed.** This is a plausible target for a tidied-up run, not a measurement.

![R_cable = 0.30 ohm](figures/r-0r30.png)

Source: [../cable_resistance.py](../cable_resistance.py) · [outputs/r-0r30.txt](outputs/r-0r30.txt)

| At V+ = 12 V | | vs baseline |
|---|---|---|
| Loop resistance R | **0.49 Ω** | −0.50 Ω |
| τ = L/R | 776 µs | 2× longer |
| LDC steady at 2.5 A | 10.78 V (8.78 V of margin) | +1.25 V |
| **Driver dissipation** | **26.94 W — 108 % of the 25 W no-airflow rating** | **+3.12 W** |
| Cable dissipation | 1.88 W | −3.12 W |
| Coil dissipation | 1.19 W | same |
| Total | 30.00 W | **same** |
| Ramp-up 0 → 2.5 A | 101 µs | 7 % faster |
| **Ramp-down to 10 %** | **96 µs** | **same** |
| Fault freewheel to 10 % | 73 µs | 6 % slower |
| Peak LDC on the working ramp | 20.95 V | same |
| Clamp threshold | 23.07 V | same |
| V+ that hits 25 W / 35 W | 11.22 V / 15.22 V | −1.25 V |

## The short version

Total heat is fixed at `V+ · I₀ = 30 W`. Removing 0.5 Ω of cable does not remove heat — it moves
3.1 W **out of the copper and into the driver**, the one part with a hard thermal limit. At 12 V
that puts the driver **over** its no-airflow rating, and it drops the thermal ceiling on V+ by
`I₀·ΔR = 1.25 V`.

**Ramp-down does not move by a microsecond** (96 µs, same as every case), because a commanded
linear ramp peaks where `i → 0` and the `i·R` term has already vanished.

And at **equal driver heat** — derating this case to V+ = 10.75 V — its ramp-up is **117 µs
against the baseline's 109 µs**, 7 % slower at the one thing better cables were meant to buy.

## When it would be worth doing

Only if you dropped V+ at the same time. At V+ = 10.75 V this case runs 23.8 W in the driver and
26.9 W total, better than the baseline's 30 W, for 8 µs of ramp-up. But the saving comes from the
lower rail, not from the cables.
