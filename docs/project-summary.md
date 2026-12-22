# MOT Coil Driver — Project Summary

**Last updated:** 2026-12-22 · Companion document: [Bench Plan](bench-plan.md)

---

## 1. What this project is

Driving **3D MOT magnetic coils** from a Wavelength **LD10CHA** laser-diode driver — an
off-label use, since the driver is designed for resistive laser-diode loads and its
datasheet never addresses inductive ones.

Two things were needed:

1. **Protection** — bound the inductive voltage kick on the LDC pin, which has no published
   maximum rating and no internal clamp.
2. **Ramp speed** — turn the field off as fast as the driver can safely tolerate, while the
   current monitor stays trustworthy.

A design for (1) and (2) is complete. **A separate problem has since appeared during
commissioning and is not yet solved** — see §5.

---

## 2. Hardware

### Driver — Wavelength LD10CHA

All values verified against the LDxCHA series datasheet (2024 edition), per-model column.

| Parameter | Value |
|---|---|
| Max output current | 10 A |
| Supply V+ | 5–30 V |
| Compliance | always **V+ − 2 V** |
| **MOD INPUT (CC mode)** | **2 A / V** |
| **I MON** | **4 A / V** |
| I SET MON / I LIM MON | 4 A / V |
| Monitor accuracy | 0.64 % of full scale |
| Max internal dissipation | **50 W** no airflow · **70 W** with 5.5 CFM (25 °C) |
| Recommended heatsink | **MULTI-HTSK-HI** |
| Bandwidth | 660 kHz (resistive load) |
| MOD INPUT damage threshold | ≤ −3 V or ≥ +8 V |
| Supply sizing requirement | ≥ **1.1 ×** max drive current |
| **Max LDC voltage** | **not specified** |
| **Internal output clamp** | **none** |

### Coils

Both are pairs. **Neither has been measured — these are estimates from geometry and wire
gauge, and confirming them is the top priority of the next bench session.**

| | Rectangular | Oval |
|---|---|---|
| Dimensions | 200 × 90 mm, pair 30 mm apart | 80 × 40 mm |
| Wire | 22 AWG | 18 AWG |
| Turns | unknown (≈130 inferred) | ≈300 total |
| Perimeter per turn | 580 mm | 194 mm |
| Resistance per turn | **30.7 mΩ** | 4.1 mΩ |
| **Estimated R** | **≈4.0 Ω cold / 4.8 Ω hot** | **≈1.2 Ω cold / 1.4 Ω hot** |
| **Estimated L** | **≈3.8 mH** | **≈5.8 mH** |
| Max current at V+ = 12 V | **≈2.1–2.5 A** ⚠️ | ≈7.1 A ✓ |
| Status | **problematic** | believed OK, untested |

The rectangular coil is the problem child: a long turn (580 mm) in thin wire (22 AWG) gives
it over 7× the resistance per turn of the oval coil.

### Supply

**12 V / 3 A wall adapter.** Under suspicion — see §5.

---

## 3. The governing physics

Three results drive the design. They are general, not specific to one coil.

**(a) Ramp time is voltage divided into flux.**

> **t ≈ L·I₀ / ΔV**

Every microsecond of ramp-down must be bought with volts on an unrated pin.

**(b) A constant-voltage clamp is the optimal trajectory.** Under a ceiling LDC ≤ V_max, the
fastest possible decay holds LDC *at* the ceiling throughout — exactly what a clamp does.
No setpoint shape beats it.

**(c) A series resistor buys no ramp-down speed.** For a commanded linear ramp,
LDC(t) = V+ − i·R + L·I₀/T peaks at the **end**, where i → 0 and the i·R term has vanished.
R drops out. A series resistor only relocates heat.

**(d) Total dissipation is exactly V+ · I₀**, regardless of topology. R_loop decides only
where the heat lands, never how much there is.

---

## 4. The protection design (complete)

**Two leaded parts in the driver's J1 terminal block: D1 in series with a TVS, cathode to
cathode, across J1:2 (LDA) and J1:1 (LDC).**

- **Normal operation** — LDA sits above LDC, D1 is reverse-biased, the clamp is invisible.
- **Ramping** — as long as LDC stays below the clamp, the driver remains in regulation and
  **I MON reads true coil current**.
- **Fault** — current freewheels LDC → D1 → TVS → LDA and the excursion stops at the clamp.

**Why two parts:** a bare diode clamps at 0.95 V, which makes the decay slow (L/R). A bare
TVS cannot be used alone — it would conduct in the wrong direction in normal operation.
**D1 provides the blocking; the TVS sets the clamp level.**

### Why I MON forces the clamp to sit above the working ramp

**I MON measures driver current, not coil current.** The moment the clamp conducts, the coil
freewheels through D1 and the TVS, bypassing the driver — so **I MON collapses to ~0 while
the coil is still fully energised.**

A clamp-assisted decay would be faster, but the experiment needs valid readback. The clamp
is therefore sized *above* the working ramp and becomes fault-only protection.

### TVS selection by supply voltage

Clamp threshold = V+ + V_br + V_f, which must stay below the 28 V compliance figure.

| V+ | TVS | Clamp fires at |
|---|---|---|
| 12 V | 1.5KE10A | 22.9 V |
| 15 V | 1.5KE10A | 25.9 V |
| 18 V | 1.5KE6.8A | 25.8 V |
| 20 V | 1.5KE6.8A | 27.8 V (tight) |

⚠️ At 18 V the 1.5KE10A would clamp at 28.9 V — too high.

### Parts

| Ref | Part | Notes |
|---|---|---|
| D1 | MUR460 or 1N5408 | **Silicon, never Schottky** — Schottky leakage reaches tens of mA hot, in parallel with the coil |
| TVS | 1.5KE10A or 1.5KE6.8A | **Unidirectional.** `1.5KE10CA` with a "C" is bidirectional and would short the coil |
| — | Barrier terminal block | Holds both parts cathode-to-cathode across J1:1–J1:2 |

Full ordering detail: [order-list.md](order-list.md).

---

## 5. 🔴 Open problem — commissioning fault

**Symptoms observed on the rectangular coil:**

- The current cannot be held steady; it jumps intermittently
- An 11 Hz sine on MOD INPUT comes out distorted
- **The distortion sits on the rising and falling edges, not at the peaks**
- The reported error is much larger than the modulation input
- One monitor trace appears flat while the command is clearly modulating

**The TVS has been removed** and the fault persists, so the clamp is not the cause.

### What has been ruled out

| Candidate | Status |
|---|---|
| Bandwidth / ωL | **Excluded.** At 11 Hz the coil is 97 % resistive; L·di/dt is only ≈0.24 V |
| TVS conducting periodically | **Excluded.** Needs > 2.5 kHz; also physically removed |
| Driver thermal foldback | **Unlikely.** 23.8 W is only 48 % of the LD10CHA's 50 W limit |

### Live hypotheses

| # | Hypothesis | Supporting evidence |
|---|---|---|
| **H1** | **Compliance saturation** — coil R too high, driver runs out of voltage and the loop opens | R ≈ 4.8 Ω hot needs V+ ≥ 14 V; only 12 V available. Explains flat monitor, large error, intermittent jumps |
| **H2** | **Supply sag** — the adapter's loop is too slow and cannot sink current | Edge-localised distortion is di/dt-correlated. 3 A rating only supports ≈2.7 A of output |
| **H3** | **Loop instability** | Not yet testable; check only after H1 and H2 are excluded |

H1 and H2 are not mutually exclusive, and both may need fixing.

### Planned fixes, cheapest first

1. **2200 µF + 0.1 µF across the V+ rail** at the J1 terminal (a capacitor on the **supply**,
   never across the coil)
2. **Replace the wall adapter** with a bench supply, 12–18 V, ≥5 A, linear preferred
3. **Raise V+ to 18 V** for the rectangular coil — the LD10CHA's 50 W budget absorbs this easily
4. **Reinstall the clamp** with the TVS matched to the final V+

Full procedure: **[Bench Plan](bench-plan.md)**.

### Separate concern — the coil is thermally overloaded

At 2.5 A through ≈4.8 Ω the rectangular coil dissipates **≈30 W**, and 22 AWG at 2.5 A is
**7.7 A/mm²** — roughly twice what an uncooled winding should carry. Raising V+ lets the
driver keep up but does nothing for this. The real fix is **more turns at lower current**
(same ampere-turns; P = I²R, so halving the current quarters the heat) or thicker wire.

There is also a positive feedback path: coil heats → R rises at 0.39 %/K → more voltage
needed → closer to saturation, while P = I²R keeps climbing. Only cooling stabilises it.

---

## 6. Corrections log

Mistakes found and fixed. Recorded so nobody acts on the superseded numbers.

| Date | Was | Now | Impact |
|---|---|---|---|
| 2026-12-22 | Assumed **LD5CHA** | Actually **LD10CHA** | MOD IN 1→**2 A/V**, I MON 2→**4 A/V**, dissipation 25→**50 W**, heatsink MULTI-HTSK→**-HI**. All earlier current readings were **half** the true value |
| 2026-12-22 | Fan required | **Not required** | Was based on the LD5CHA's 25 W limit. At 50 W the margin is ample |
| 2026-12-22 | L = 0.38 mH | **≈3.8 / 5.8 mH** | Ramp times scale with L: the designed 96 µs becomes ≈0.9–1.5 ms |
| earlier | Compared method A at 8 V vs B at 12 V | Compared at a common rail | At equal V+ both give identical peak LDC and identical total heat. The series resistor's apparent advantage was an artifact |
| earlier | Claimed 1.5KE6.8A leakage disqualified it | Retracted | D1 blocks in steady state, so there is no leakage at all. The real reason to prefer the 10 V part is its higher standoff |

> ⚠️ **Documents not yet updated for the LD10CHA correction:** `design-summary.md`,
> `final-design.md`, `order-list.md`, `alternatives/series-resistor.md`,
> `alternatives/method-comparison.md`, `reference/driver-datasheet-check.md`,
> `reference/clamp-sizing-and-imon.md`. They still carry LD5CHA
> transfer functions, the 25 W limit, and L = 0.38 mH. **This document and the bench plan
> are the current ones.**

---

## 7. Known unknowns

- **No published maximum LDC voltage.** Every clamp level is a judgement call below the
  28 V compliance figure. Worth asking Wavelength support directly — it is the single piece
  of information that would most improve the design.
- **The datasheet is silent on inductive loads**, minimum load resistance, and loop
  compensation. If H3 survives the bench plan, this becomes a support question.
- **No coil has been measured.** Every R and L in §2 is an estimate.
- **The waveform diagnosis rests on one low-resolution screenshot** at 100 ms/div, where a
  full cycle occupies less than one division.
- **Eddy currents are not modelled.** In a metal vacuum chamber the *field* may decay far
  more slowly than the current, which could make the ramp-speed work moot. If the experiment
  cares about field decay, measure that directly.
