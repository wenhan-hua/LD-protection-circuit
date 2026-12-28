# MOT Coil Driver — Project Summary

**Last updated:** 2026-12-26 · Companion documents: [Bench Plan](bench-plan.md) ·
[2026-12-23 session](../measurements/2026-12-23-driver-noise/)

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

A design for (1) and (2) is complete. Commissioning then raised **three separate problems**,
one of which is now closed and two of which are open — see §5.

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
| Max internal dissipation | **50 W** no airflow · **70 W** with **12 CFM** (25 °C) |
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

A third winding, the **small bias coil**, and a **glass-cell axis shim** were also driven on
2026-12-23. Neither is characterised. The bias coil is the subject of §5, Open 2.

The rectangular coil is the problem child: a long turn (580 mm) in thin wire (22 AWG) gives
it over 7× the resistance per turn of the oval coil.

### Supply

**Bench supplies, 2026-12-23 onward.** The original 12 V / 3 A wall adapter was the cause of
the commissioning fault and **must not come back** — see §5.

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

## 5. Commissioning — what is closed and what is open

### ✅ Closed — the 11 Hz distortion was the supply

The original commissioning fault (current could not be held steady; an 11 Hz sine came out
distorted on its **rising and falling edges**; the reported error far exceeded the
modulation; one monitor looked flat) is **resolved**. On 2026-12-23 the 12 V / 3 A wall
adapter was replaced with **bench supplies throughout**, and the drivers now reproduce
square-wave modulation with clean flat tops and fast edges
([screenshot](../measurements/2026-12-23-driver-noise/data/screenshots/01-drivers-working.png)).

**H2 (supply sag) is confirmed.** The adapter's 3 A rating only supported ≈2.7 A of output
once the control electronics were accounted for, and its regulation loop could neither
follow nor sink the di/dt at the edges — which is exactly why the distortion sat on the
edges and not at the peaks. H1 (compliance saturation) is **not** excluded and remains the
leading explanation for §5.2; H3 (loop instability) is untested.

> ⚠️ The wall adapter must not come back, for any coil.

### 🔴 Open 1 — 58 kHz spike train on every monitor pin

Full analysis: **[analysis/monitor-noise.md](analysis/monitor-noise.md)** ·
data and figures: [measurements/2026-12-23-driver-noise/](../measurements/2026-12-23-driver-noise/)

Both LD10CHAs show a spike train on **SET MON and I MON alike**, at **57.5–58.8 kHz**,
stable to 0.9 % across three different coils and two different drivers, with harmonics past
300 kHz. Each event is a <0.4 µs edge, +53 mV, followed by a slow sawtooth recovery. Read
through the 4 A/V monitor gain it looks like up to **368 mA peak-to-peak**.

**It is not coil current.** Three independent arguments:

| | Argument |
|---|---|
| (a) | At 58 kHz a 3.8 mH coil is **1.38 kΩ**. From a 12 V rail the current cannot ripple by more than **8.7 mA** — the monitors claim **42×** that |
| (b) | **SET MON carries it at 92 mV, larger than I MON's 32–40 mV**, and demonstrably the *same event*: envelope cross-correlation **r = 0.92–0.97 on all six channel pairs, every one at zero lag**, across two different drivers. Independent signal paths cannot do that — they share only the **ground node**. The datasheet confirms the mechanism: **J1:4 (high current return) and J5:2 are internally connected**, one node on five pins (p. 4). See [reference/board-layout.md](reference/board-layout.md) |
| (c) | The experiment-control output, probed directly, is **flat** |
| (d) | The LD10CHA's own spec is **22 µA RMS noise current at 100 kHz** (p. 6) — **5.5 µV** on I MON. We see 92 mV, about **17 000×** the driver's entire rated output noise |

So the disturbance enters between the MOD INPUT connector and the monitor buffers — the
driver's internal reference, its ground, or the measurement. The 58 kHz rate, the fixed
clock and the fast-edge/slow-sawtooth shape point at a **switch-mode converter** shared by
everything on the bench; the LDxCHA output stage is linear and has no 58 kHz of its own.

**Consequence:** the *field* is quiet to better than 0.8 %. What the noise actually costs us
is that **the monitors are unreadable** — drift, overshoot and slow ramps cannot be measured
through 368 mA of apparent hash, and the bench plan needs exactly those measurements.

First two steps, before any filtering: **short the probe tip to its own ground clip** at the
monitor connector (if 58 kHz survives, it is a ground loop in the measurement), then
**command the same current without the expt-ctrl box** — the "expt ctrl off" reference also
means zero current, so the on/off comparison changes two things at once.

### 🔴 Open 2 — one coil cannot be controlled at all

Full analysis: **[analysis/undrivable-coil.md](analysis/undrivable-coil.md)**

The **small bias coil** (identified on the bench as the rectangular-geometry winding) gives
the driver no authority over the current. **A different LD10CHA behaves identically**, which
rules out a faulty driver and puts the cause in the load or the wiring.

The bench note attributes it to inductance. **Inductance cannot do this.** At DC an inductor
is a short; L only sets how fast the current may change, and even 1 H settles in 100 ms with
10 V of headroom. What does produce "connect it and there is no control":

| # | Candidate | Settled by |
|---|---|---|
| **1** | **Compliance saturation** — R too high for V+ − 2 V. A many-turn thin-wire bias coil easily reaches tens of Ω; at 20 Ω the driver runs out of voltage at 0.5 A | **DMM the coil** |
| 2 | **LIM trimpot below the setpoint** — the driver holds the limit and ignores MOD INPUT | read I LIM MON × 4 |
| 3 | **Open or high-resistance connection** — SET MON at setpoint, I MON ≈ 0 | DMM continuity |
| 4 | **Loop instability** into a high-Q winding — the only route by which inductance matters, and the cure is damping, not rewinding | scope LDC differentially |
| 5 | **Shared return between the two drivers** — the output is not isolated, so two loops fight through a common conductor. Matches the word "override" | continuity between the drivers' terminals |
| 6 | Short to the chamber | DMM coil to chamber ground |

Candidate 1 is the leading suspect and **one DMM reading settles it.** Which brings us to:

### ⚠️ Still unmeasured after two bench sessions

**No coil R or L has ever been measured.** Every number in §2 is geometry and wire gauge.
Step 2 of the bench plan exists to fix this and has still not been run. Both open problems
above, and the choice of V+, and the TVS selection, all depend on it.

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
| 2026-12-26 | 11 Hz distortion cause **unknown**, three live hypotheses | **H2 — supply sag, confirmed** | Bench supplies fixed it. H1 is still open as the explanation for §5 Open 2; H3 is untested |
| 2026-12-26 | Bench note: the undrivable coil has "inductance too high" | **Inductance cannot cause loss of DC control** | At DC an inductor is a short; even 1 H settles in 100 ms at 10 V. Chasing it means rewinding a coil that is probably fine. See [analysis/undrivable-coil.md](analysis/undrivable-coil.md) |
| 2026-12-26 | 58 kHz on I MON read as ≈368 mA of current ripple | **Not current at all** | The coil is 1.38 kΩ at 58 kHz; the physical ceiling from a 12 V rail is 8.7 mA. SET MON, which carries no current, shows it larger still. See [analysis/monitor-noise.md](analysis/monitor-noise.md) |
| 2026-12-27 | Claimed the bias coil was tested differently from the coils that work | **Retracted — every coil got the same −1→+1 V sweep** | Written before the bench confirmed it. The unipolar point still stands on its own (all monitors are specified "range 0 to 2.5 V", so a negative command cannot be executed) but it is not what singles out this coil |
| 2026-12-27 | Undrivable coil: compliance saturation was the leading suspect | **Demoted. An unintended path from the winding to ground is now the leading suspect** | Connecting the coil to `LDA` alone drops the bench supply from CV into **CC**. `LDA` is internally `V+`, so current is reaching `GND` without passing through the pass element or the current sense. Compliance saturation needs a *high* resistance drawing a *small* current; CC needs a *low*-resistance path. Both cannot be true, and CC is the harder evidence |
| 2026-12-27 | Undrivable coil: "a short to the chamber bypasses *part* of the current" | **It destroys control completely** | `LDA` is internally connected to `V+`, so the load sits between the rail and `LDC`, and the sense element is only in the `LDC`→`GND` path. An earth contact on the LDC side routes current around the sense element, so the loop cannot see or correct it |
| 2026-12-27 | Mechanism given as the two-supply earth loop, generically | **A specific external GND–GND jumper, `J5`↔`J2`** | The supply-return loop is unavoidable (V+ = 12 V forces JP2 out). The removable fault is the jumper, and because `J2:2` is the modulation reference at 2 A/V it injects a **real current command**, not just a readout error |
| 2026-12-27 | Briefly stated the monitor returns were on `J1:4`, "the biggest problem" | **Retracted — they are on `J3:4`, which is correct** | Based on a verbal description that was then corrected. `J3:4` is the datasheet's designated monitor reference. The monitor readout reference was never the fault |
| 2026-12-27 | "Running bare on standoffs with no enclosure, monitors on unshielded flying leads" | **In an aluminium enclosure, monitors on panel BNC bulkheads** | Changes the cure: the question is now whether the BNC shells are bonded to the case, which would put circuit ground on the chassis at three points |
| 2026-12-26 | 70 W with **5.5 CFM** | 70 W with **12 CFM** | 5.5 CFM is the 2.5 A and 5 A models; the 10 A and 15 A models need **12 CFM** (datasheet p. 6). No practical impact — we run at 50 W with no airflow — but the number was wrong |
| 2026-12-26 | Monitor noise entry point unlocated | **J1:4 and J5:2 are the same internal node** | The datasheet says so twice (p. 4). One ground node on five pins, and we run two supplies whose returns meet on it. See [reference/board-layout.md](reference/board-layout.md) |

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
- **Where the 58 kHz comes from.** It is one clock shared by the whole bench; which box
  generates it has not been identified.
- **Whether 58 kHz is the true rate or an alias.** Every record so far is the scope's
  screen export, decimated to 5 MS/s. One full-memory single-shot capture at 200–500 ns/div
  would settle it, and would also give the spike's rise time and ring frequency.
- **Eddy currents are not modelled.** In a metal vacuum chamber the *field* may decay far
  more slowly than the current, which could make the ramp-speed work moot. If the experiment
  cares about field decay, measure that directly.
