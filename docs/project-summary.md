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

A design for (1) and (2) is complete. Commissioning raised **three separate problems**, and
as of 2026-12-28 **all three are closed** — the supply, the ground loop and the undrivable
coil. One new fault took their place: **a per-unit line on every I MON**, worst by 12–15× on
LD5CHA 2, which is **not coil current**. See §5.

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
2026-12-23. Neither is characterised. The bias coil would not accept control at all until its
winding was repaired on 2026-12-28 — see §5.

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

> **Status 2026-12-28.** All three commissioning problems are now **closed**, and the final
> characterisation found **one new fault** in their place. The sections below are rewritten
> against the bench results rather than the hypotheses. Full write-ups:
> [measurements/2026-12-28-grounding-fix/](../measurements/2026-12-28-grounding-fix/) and
> [measurements/2026-12-28-final-characterization/](../measurements/2026-12-28-final-characterization/).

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
edges and not at the peaks. H1 (compliance saturation) was carried forward as the leading
explanation for the undrivable coil and turned out to be **wrong** — the cause was shorted
turns. H3 (loop instability) was untested then and is **still untested** — the 346 kHz line
below looked like it at first, but it is not current, so whether any loop is oscillating is
exactly the open question.

> ⚠️ The wall adapter must not come back, for any coil.

### ✅ Closed — the 58 kHz was a ground loop, and bonding earth to J1:4 only removed it

Full analysis: **[analysis/monitor-noise.md](analysis/monitor-noise.md)** ·
2026-12-23 data: [measurements/2026-12-23-driver-noise/](../measurements/2026-12-23-driver-noise/) ·
the fix: [measurements/2026-12-28-grounding-fix/](../measurements/2026-12-28-grounding-fix/)

Both LD10CHAs showed a spike train on **SET MON and I MON alike** at **57.5–58.8 kHz**,
stable to 0.9 % across three coils and two drivers. The case that it was **not coil current**
rested on four independent arguments, and they are worth keeping because they are what
pointed at the ground node:

| | Argument |
|---|---|
| (a) | At 58 kHz a 3.8 mH coil is **1.38 kΩ**. From a 12 V rail the current cannot ripple by more than **8.7 mA** — the monitors claimed **42×** that |
| (b) | **SET MON carried it at 92 mV, larger than I MON's 32–40 mV**, and demonstrably the *same event*: envelope cross-correlation **r = 0.92–0.97 on all six channel pairs, every one at zero lag**, across two different drivers. Independent signal paths cannot do that — they share only the **ground node**. The datasheet confirms the mechanism: **J1:4 and J5:2 are internally connected**, one node on five pins (p. 4). See [reference/board-layout.md](reference/board-layout.md) |
| (c) | The experiment-control output, probed directly, was **flat** |
| (d) | The LD10CHA's own spec is **22 µA RMS noise current at 100 kHz** (p. 6) — **5.5 µV** on I MON. We saw 92 mV, about **17 000×** the driver's entire rated output noise |

**The cure was the one that argument predicts.** Bonding protective earth to **J1:4 only** —
the single GND pin the datasheet allows to carry current — removes the line entirely: at
57.5 kHz the amplitude falls from **4.2× the broadband floor to 0.6–1.0×**, and SET MON from
**92 mV to 14 mV pk-pk**. Confirmed on **all four coils and all four drivers** in the final
characterisation; three of them now sit at the scope's resolution floor.

> **It was the grounding, not the supply.** The 58 kHz is already gone on the unit that still
> has the switching wall adapter fitted, which rules out the shared-converter story this
> summary previously set up. A clean 5 V bought a further 1.44× on top, but it was not the
> cause.

Two caveats, both recorded rather than resolved: the fix/control comparison sat on **two
different scopes**, and every record is **screen-decimated to 5 MS/s**, so whether 58 kHz was
the true rate or an alias was never settled — and no longer can be.

### ✅ Closed — the undrivable coil was scratched enamel, not inductance

Full analysis: **[analysis/undrivable-coil.md](analysis/undrivable-coil.md)**

The **small bias coil** gave the driver no authority over the current, and **a different
LD10CHA behaved identically** — which ruled out the driver and put the cause in the load or
the wiring. The cause was **damaged insulation on the magnet wire, shorting turns**;
re-wrapping with 3M tape restored control, and on 2026-12-28 the coil ran normally at
**598 mA** alongside the other three.

The bench note had attributed it to inductance. **Inductance cannot do this** — at DC an
inductor is a short, and even 1 H settles in 100 ms with 10 V of headroom — and that half of
the analysis held up. What it got wrong was the **ranking**: the supply dropping into
constant-current mode was read as "a low-resistance path **to ground**", promoting a short to
earthed metal and a shared return bus above the winding itself. A turn-to-turn short puts the
supply into CC just as well, and it is internal to the load, which is exactly why swapping
drivers changed nothing. **Next time, check continuity turn-to-turn first** — cheaper, and it
discriminates.

### 🔴 Open — a per-unit line on every I MON, worst on LD5CHA 2

Found by the final characterisation and then reframed by a second pass over the same data
([analyze_imon_lines.py](../measurements/2026-12-28-final-characterization/analyze_imon_lines.py)).
**Every I MON carries its own line at its own frequency**, and LD5CHA 2's is 12–15× the worst:

| coil | driver | I MON line | ÷ floor | SET MON | I / SET |
|---|---|---|---|---|---|
| along-cell shim | LD10CHA 1 | 100.0 kHz | 7.1× | 0.016 mV | 111× |
| **small bias coil** | **LD5CHA 2** | **345.8 kHz** | **335×** | 4.771 mV | 9.2× |
| 3D MOT bottom | LD5CHA 1 | 166.7 kHz | 20.6× | 0.256 mV | 14.1× |
| 3D MOT top | LD10CHA 2 | 154.2 kHz | 19.1× | 0.038 mV | 79.0× |

**It is not current — and the reason is the series diode.** I MON on LD5CHA 2 claims 88 mA;
pushing that through 3.8 mH at 346 kHz needs **728 V** across the winding against a 12 V rail,
**61× over the ceiling**. The escape route is a capacitive bypass, which needs **3.4 nF** —
and the clamp **is fitted on every channel** (bench, 2026-12-29; two notes in this repo said
otherwise and were wrong). But it is `D1` **in series** with the TVS, and series capacitance
is dominated by the smaller part:

| across J1:1–J1:2 | C | \|Z\| at 346 kHz | carries at 12 V |
|---|---|---|---|
| **`D1` + TVS in series — as designed** | **50–150 pF** | 3.1–9.4 kΩ | **1.3–3.8 mA** |
| a *bare* TVS — **not** what is fitted | 2.5–6.5 nF | 153 Ω | **78 mA** |

A bare TVS would account for the 88 mA almost exactly, so **which of the two is on the
terminal block decides this**, and a **DMM diode test across J1:1–J1:2 settles it in 30
seconds** — open both ways is the series pair. `D1` was specified to stop Schottky leakage
stealing coil current; keeping nanofarads off the load is a second benefit nobody claimed for
it. *(This also retracts the earlier reasoning here, which rested on no clamp being fitted at
all.)*

**Nothing in the lab moves it.** Immune to the grounding fix that killed the 58 kHz
completely, and immune to a clean linear 5 V — LD10CHA 2 reads 154.2 kHz with it (28.9×
floor) and 154.2 kHz without (19.1×). The load is out too: the bias winding now passes
continuity with no short, and the loop holds **597.5 mA against a 598 mA setpoint**. And the
MOSFET swap is out: **LD5CHA 1 had the same repair and sits at 0.3× floor** at 345.8 kHz.

**The frequency tracks the coil, not the driver** — and this needs no assumption about any
capacitance. The **two nominally identical MOT coils land 8 % apart** (166.7 and 154.2 kHz)
across *two different driver models*, two different monitor gains and 2× different setpoints,
while the *same* driver model on *different* coils lands **1.5–2.1× apart**.

**Leading cause: the loop going unstable at the load's own parallel resonance** — the winding
against its self-capacitance plus the clamp's 50–150 pF. At parallel resonance the load
impedance is *high*, so the pass element can push almost no current there (the 1–3 mA ceilings
stand) **but the voltage at LDC swings hard**, and that swing couples into the monitor nodes —
I MON worst, because it sits across the sense element at the bottom of the swing. Note that
**I MON ≫ SET MON is the opposite of the 58 kHz signature**, where SET MON led: a shared-ground
disturbance raises both monitors together, something in the sense path does not. So **the
oscillation is real, its frequency is real and set by the coil, the LDC swing is real — and
the 88 mA is not.**

> ⚠️ **One line in `final-design.md` needs a frequency qualifier.** It calls the
> reverse-biased clamp "invisible to the circuit". At DC, yes — at the loop crossover it is
> **50–150 pF across the coil**, comparable to the winding's own self-capacitance and enough
> to set this resonance with it.

> **The same trap as the 368 mA.** 2 A/V calibrates the **sense path**. Anything generated
> downstream of the sense element — in the buffer, on the monitor pin, in the cable — is not
> current, and multiplying it by 2 A/V gives a number in amps that is not a current.

⭐ **Three predictions, cheapest first.** (1) **Measure L with an LCR meter** — f₀ = 1/(2π√(LC))
implies 2–5 mH for the bias coil, 9–27 mH per MOT coil and 25–63 mH for the shim at
C = 40–100 pF; if they land near that for one common C the tank is confirmed, **and this
project finally has coil inductances**. (2) **Probe LDC differentially** alongside I MON — it
should be swinging *volts* while I MON claims 88 mA; **if LDC is quiet the model is wrong**.
(3) **Lift one leg of the clamp** on one channel and re-measure — if f₀ moves, the clamp
capacitance is part of the tank. Low current, no fast ramp.

> ⚠️ **No frequency in any of these records can be trusted.** Every trace on both scopes
> carries a sampling image at exactly **fs/2 − f**, at 26–47 % of the line, which a correctly
> sampled real tone cannot produce and harmonics do not explain. The true lines could be at
> 2.154 MHz or above. **This applies retroactively to the 58 kHz** — its true frequency is
> permanently unrecoverable from the 2026-12-23 records. One single-shot capture at full
> sample rate, no screen decimation, settles it for good.

> 🔮 **Never replace `D1` + TVS with a bare TVS.** The series diode is the only thing holding
> the clamp's contribution at 50–150 pF instead of 2.5–6.5 nF. Dropping it would put ~100×
> more capacitance across the coil, move the resonance **10× lower** — straight into the loop
> bandwidth — and open the one path by which this line could become real current. If `D1` ever
> shorts, the same thing happens by itself, which makes the 30-second diode test worth
> repeating after any work on the terminal block.

**What it costs: nothing in field terms.** Even the absolute ceiling is 1.45 mA out of
598 mA = **0.24 %**, before eddy-current shielding. What it costs is what the 58 kHz cost —
the monitors are not trustworthy on that channel.
→ [measurements/2026-12-28-final-characterization/](../measurements/2026-12-28-final-characterization/)

### ⚠️ Still unmeasured after three bench sessions

**No coil R or L has ever been measured.** Every number in §2 is geometry and wire gauge. The
2026-12-28 continuity work measured the *board* — the five GND pins are one node, the case is
isolated from it — but not a single winding. The choice of V+, the TVS selection and any
quantitative statement about ripple all still depend on it, and step 2 of the bench plan
exists to fix it.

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
| 2026-12-26 | 11 Hz distortion cause **unknown**, three live hypotheses | **H2 — supply sag, confirmed** | Bench supplies fixed it. H1 was carried forward for the undrivable coil and is now **excluded** — shorted turns, 2026-12-28. H3 is **still untested**: the 346 kHz line resembles it but is not current |
| 2026-12-28 | 346 kHz on LD5CHA 2 is "a loop oscillation seen by the sense resistor, current circulating through the winding's parasitic capacitance" | **Retracted — it is not current anywhere** | 88 mA through 3.8 mH at 346 kHz needs 728 V against a 12 V rail, and the bypass needs 3.4 nF where the node carries tens to low hundreds of pF. The parasitic path is one to two orders of magnitude short. See §5 |
| 2026-12-28 | "No clamp is fitted" — used to rule out the nanofarad bypass | **Wrong: the clamp is fitted on every channel** | Confirmed on the bench 2026-12-29. The repo asserted both this and, in undrivable-coil.md candidate 7, that a diode + TVS pair *was* fitted but unconfirmed. The conclusion survives on a better reason — `D1` in series holds the clamp to 50–150 pF — but it was being justified by a false premise |
| 2026-12-28 | 346 kHz is the I MON buffer oscillating into cable capacitance | **Retracted — the frequency tracks the coil** | Two nominally identical MOT coils land 8 % apart across two different driver models; the same driver model on different coils lands 1.5–2.1× apart. A monitor buffer cannot know the coil's inductance. Now read as the loop going unstable at the load's parallel resonance |
| 2026-12-28 | 346 kHz treated as a frequency | **Unverifiable from these records** | Every trace on both scopes carries a sampling image at fs/2 − f at 26–47 % of the line. The true line may be at 2.154 MHz or above — and the same now applies retroactively to the 58 kHz |
| 2026-12-28 | LD5CHA 2 framed as a one-off hardware fault | **It is a family** | Every I MON carries its own line — 100 / 154 / 167 / 346 kHz, one per unit, surviving both the grounding fix and a clean linear 5 V. LD5CHA 2 is the same thing 12–15× larger |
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
