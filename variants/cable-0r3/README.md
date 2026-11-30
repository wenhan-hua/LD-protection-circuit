# Variant: cable resistance 0.3 Ω

**Baseline** (the main repo): cables ≈ **0.80 Ω**, so R_loop = 0.99 Ω
**This variant:** cables = **0.30 Ω**, so R_loop = 0.49 Ω

Everything else is identical — same coil (L = 0.38 mH, 0.19 Ω), same 2.5 A, same
1.5KE10A + D1, same V+ = 12 V. Only the cabling changes: shorter runs, thicker wire,
or better crimps.

Regenerate with:

```sh
cd variants/cable-0r3
../../.venv/bin/python compare_cable_resistance.py
```

→ [figures/cable-resistance-comparison.png](figures/cable-resistance-comparison.png) ·
[outputs/comparison.txt](outputs/comparison.txt)

---

## Headline

**Better cables make the driver hotter, not cooler, and they are not worth fitting.**

At V+ = 12 V the driver goes from **23.8 W (95% of its no-airflow rating) to 26.9 W
(108%)**. The ramp speeds barely move. This is [design-summary.md](../../docs/design-summary.md)
§5 — "shortening or thickening the cables would make the driver hotter" — turned into numbers.

![comparison](figures/cable-resistance-comparison.png)

## The numbers

| | baseline 0.80 Ω | variant 0.30 Ω | |
|---|---|---|---|
| Loop resistance R | 0.99 Ω | 0.49 Ω | |
| τ = L/R | 384 µs | 776 µs | 2× longer |
| **LDC steady at 2.5 A** | 9.53 V | **10.78 V** | +1.25 V |
| Compliance margin | 7.53 V | 8.78 V | better |
| **Driver dissipation** | **23.81 W** (95%) | **26.94 W** (108%) | **+3.12 W, worse** |
| Cable dissipation | 5.00 W | 1.88 W | −3.12 W |
| Coil dissipation | 1.19 W | 1.19 W | same |
| **Total dissipation** | **30.00 W** | **30.00 W** | **same** |
| Ramp-up 0 → 2.5 A | 109 µs | 101 µs | 7% faster |
| **Ramp-down to 10%** | **96 µs** | **96 µs** | **same** |
| Fault freewheel to 10% | 69 µs | 73 µs | 6% slower |
| Peak LDC on the ramp | 20.95 V | 20.95 V | same |
| Clamp threshold | 23.07 V | 23.07 V | same |
| Compliance floor on V+ | 4.47 V | 3.23 V | better |
| **V+ that hits 25 W** | **12.47 V** | **11.22 V** | **−1.25 V, worse** |
| V+ that hits 35 W | 16.48 V | 15.22 V | worse |

## Why the heat gets worse

Total dissipation is **V+ · I₀ = 30 W no matter what**. R_loop only decides how it splits,
and the driver gets whatever the cables don't take:

$$P_{\text{driver}} = \text{LDC} \times I_0 = (V^+ - I_0 R)\,I_0$$

Take 0.5 Ω out of the cables and you take `I₀²·0.5 = 3.1 W` out of the cables — straight into
the driver, which is the one component in the loop with a hard thermal limit and no heatsink
of its own. **The 0.8 Ω is acting as free, distributed ballast.** It is dissipating 5 W in
copper that would otherwise be dissipated in a TO-220-ish package.

The same shift moves the thermal ceiling on V+ **down** by `I₀·ΔR = 1.25 V`, which is why
12 V stops being usable: it was 95% of the no-airflow rating, and becomes 108%.

## Why the ramps barely move

- **Ramp-down is identical — 96 µs.** This is result (c) in §4: for a commanded linear ramp,
  `LDC(t) = V+ − i·R + L·I₀/T` peaks at the **end**, where `i → 0` and the `i·R` term has
  vanished. **R drops out of the peak**, so the overshoot and therefore the ramp time don't
  depend on it at all.
- **Ramp-up gains 7%** (109 → 101 µs). Lower R raises the current the driver is "aiming at",
  `i_f = (V+ − 2)/R`, from 10.1 A to 20.4 A — but you're still only taking the first slice of
  a bigger exponential, so the gain is modest.
- **The fault decay gets 6% *slower*** (69 → 73 µs). Resistance helps a freewheeling coil shed
  current; removing it removes that help. Minor, and only matters in a fault.

## The honest comparison: equal driver heat

Comparing at a fixed 12 V flatters the baseline, because the variant is simply running hotter.
Derate the variant's rail until the driver sees the same 23.8 W:

| | V+ | driver P | ramp-up |
|---|---|---|---|
| baseline | 12.00 V | 23.81 W | **109 µs** |
| variant | **10.75 V** | 23.81 W | **117 µs** |

**At equal driver heat the variant is 7% *slower* on ramp-up** — the one thing it was supposed
to improve. The lower R lets you reach a given current faster at a given rail, but you have to
give back more rail than you gained.

## Verdict

**Don't fit it.** Better cabling costs money and effort to make the driver hotter, lose 1.25 V
of thermal headroom, slow the fault decay slightly, and — once you correct for the extra heat —
slow the ramp-up too. Ramp-down, the quantity this whole project exists to optimise, does not
change by a single microsecond.

The two places it would genuinely help:

- **If you were thermally limited at the cables rather than the driver** — long thin runs
  getting warm, or a cable drop large enough to threaten compliance at low V+. Neither applies
  at 0.8 Ω and 5 W.
- **If you dropped V+ along with R.** The only way to reduce *total* heat is to lower the rail.
  At V+ = 10.75 V the variant puts 23.8 W in the driver and 26.9 W total — strictly better than
  the baseline's 30 W, at the cost of 8 µs of ramp-up. That is a real option, but the saving
  comes from the lower rail, **not** from the better cables.

## Caveats

- 0.30 Ω is an assumption, not a measurement. The baseline's 0.8 Ω was itself inferred
  (whole-circuit reading ≈ 2 Ω, coil 0.19 Ω) — confirm either figure with a four-wire
  measurement before acting on 3 W.
- Driver dissipation assumes the datasheet's 25 W / 35 W figures at 25 °C ambient. Both derate
  with ambient temperature; the operating range is 0–40 °C.
- The clamp numbers (23.07 V, 96 µs) carry the TVS's ±5% exactly as in the baseline — this
  variant changes nothing about them.
