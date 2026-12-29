# 2026-12-28 — final characterisation: all four coils

Source: Notion page
[*12.23 -28.26 | LD driver tests continued*](https://judicious-cough-721.notion.site/12-23-28-26-LD-driver-tests-continued-43fe51947328802b8855cea6d14452c9),
*final characterzation* section. CSVs copied here because Notion attachment URLs are signed
and expire.

All four coils driven at once, both scopes at the 2026-12-23 timebase (1200 pts, dt = 200 ns,
239.8 µs, 5 MS/s decimated from 250 MS/s), so every number is directly comparable to
[2026-12-23](../2026-12-23-driver-noise/) and to the
[12-28 grounding fix](../2026-12-28-grounding-fix/).

**Headline:** the 58 kHz ground loop is **gone on all four coils and all four drivers** —
closed. **One line remains on LD5CHA 2 at an apparent 346 kHz**, 335× its own noise floor,
and it is **not current anywhere** — see §5, which is revised.

> **Revised 2026-12-28, later the same day.** This page first called the 346 kHz "a loop
> oscillation seen by the sense resistor, with current circulating through the winding's
> parasitic capacitance". **That explanation is retracted** — the parasitic path is three
> orders of magnitude too small to carry it. Two further findings arrived with the retraction:
> **every I MON on every driver carries its own line at its own frequency** (100 / 154 / 167 /
> 346 kHz), surviving both the grounding fix and a clean linear 5 V; and **every trace on both
> scopes carries a sampling image at fs/2 − f**, so no frequency in these records can be
> trusted. Worked through in [analyze_imon_lines.py](analyze_imon_lines.py) →
> [outputs/imon-lines.txt](outputs/imon-lines.txt).

![final characterisation](figures/final-characterization.png)

Source: [analyze_final.py](analyze_final.py) ·
[outputs/final-analysis.txt](outputs/final-analysis.txt) ·
paste-ready: [notion-final-characterization.md](notion-final-characterization.md)

---

## The configuration

From the Notion table, not inferred. **Note the two different monitor gains** — mixing them
up halves or doubles every current in this file.

| Coil | Driver | State | Scope | SET / I MON | Gain | Setpoint |
|---|---|---|---|---|---|---|
| 3D MOT bottom | LD5CHA 1 | MOSFET replaced, fixed earlier | 10.0.0.23 | CH1 / CH2 | **2 A/V** | 627 mA |
| 3D MOT top | LD10CHA 2 | unmodified | 10.0.0.23 | CH3 / CH4 | **4 A/V** | 1220 mA |
| Along cell shim | LD10CHA 1 | unmodified | 10.0.0.21 | CH1 / CH2 | **4 A/V** | 1195 mA |
| Small bias coil | LD5CHA 2 | MOSFET replaced, fixed later | 10.0.0.21 | CH3 / CH4 | **2 A/V** | 598 mA |

> The odd/even = SET/I convention is taken from the page. It **cannot be verified from the
> data this time**: all eight traces are a steady DC hold at ~+0.30 V, so neither monitor
> is driven negative and the zero-clamp signature used in the earlier sessions does not
> apply. If the convention is wrong anywhere, the SET/I labels swap — but none of the
> conclusions below depend on which of the pair is which, because they are all either
> per-coil or driven by the I MON channel that is 10× above everything else.

Also recorded on the page: the **bias shim coil fault is resolved** — scratched enamel on
the magnet wire, re-wrapped with 3M tape. That closes the "undrivable coil" question from
2026-12-23 ([docs/analysis/undrivable-coil.md](../../docs/analysis/undrivable-coil.md)),
and it was a winding fault, not inductance and not the driver.

---

## 1. Error amplitude

| Coil / monitor | pk-pk | rms | → current | of setpoint | rms/LSB | levels |
|---|---|---|---|---|---|---|
| 3D MOT bottom SET MON | 28.0 mV | 5.99 mV | 11.99 mA | 1.91 % | 1.50 | 8 ⚠️ |
| 3D MOT bottom I MON | 20.0 mV | 4.58 mV | 9.16 mA | 1.46 % | 1.14 | 6 ⚠️ |
| 3D MOT top SET MON | 20.0 mV | 4.10 mV | 16.41 mA | 1.35 % | 1.03 | 5 ⚠️ |
| 3D MOT top I MON | 20.0 mV | 4.46 mV | 17.85 mA | 1.46 % | 1.12 | 6 ⚠️ |
| Along cell shim SET MON | 32.0 mV | 5.54 mV | 22.18 mA | 1.86 % | 1.39 | 9 ⚠️ |
| Along cell shim I MON | 24.0 mV | 5.21 mV | 20.85 mA | 1.75 % | 1.30 | 7 ⚠️ |
| **Small bias coil SET MON** | 80.0 mV | 11.71 mV | 23.43 mA | 3.92 % | 2.93 | 21 |
| **Small bias coil I MON** | **104.0 mV** | **33.80 mV** | **67.61 mA** | **11.31 %** | **8.45** | 27 |

> ⚠️ **Six of eight rows are resolution-limited.** Both scopes ran 100 mV/div → **LSB =
> 4.0 mV**, twice as coarse as the earlier 12-28 zoomed pair. At 4 A/V that is **16 mA per
> code**. Pure quantisation noise alone is LSB/√12 = 1.15 mV rms, and those six traces are
> only 1.0–1.5 LSB over 5–9 distinct levels. **Read them as upper bounds, not measurements.**

Only the small bias coil is genuinely resolved, and it is an order of magnitude worse than
everything else.

## 2. DC setpoint error

| Coil | SET MON | I MON | error | rel | monitor tolerance |
|---|---|---|---|---|---|
| 3D MOT bottom | 613 mA | 627 mA | +13.6 mA | +2.22 % | ±32 mA — within |
| 3D MOT top | 1216 mA | 1220 mA | +4.5 mA | +0.37 % | ±64 mA — within |
| Along cell shim | 1214 mA | 1195 mA | −19.2 mA | −1.58 % | ±64 mA — within |
| Small bias coil | 601 mA | 598 mA | −3.4 mA | −0.57 % | ±32 mA — within |

All four sit inside the datasheet's **±0.64 % of full scale** monitor tolerance, so none of
this is demonstrably a regulation error — it is indistinguishable from monitor offset. Note
the tolerance is on **full scale**, i.e. ±64 mA on an LD10CHA even when running 1.2 A. To do
better than ~5 % at this setpoint you need a calibrated external sense, not I MON.

## 3. The 58 kHz is gone — on all four coils

Amplitude at 57.5 kHz ÷ each trace's own broadband floor. A real line stands above 1.0.

| | SET MON | I MON |
|---|---|---|
| 3D MOT bottom | 0.7× | 0.6× |
| 3D MOT top | 0.3× | 0.5× |
| Along cell shim | 0.2× | 0.5× |
| Small bias coil | 0.5× | 1.1× |
| *2026-12-23, before the fix* | ***4.2×*** | — |

On 12/23 all six traces locked to 57.5 kHz within 0.9 %. Nothing is left anywhere.
**Closed.**

## 4. Error frequency

| Coil / monitor | power in lines | three strongest |
|---|---|---|
| 3D MOT bottom I MON | 41.8 % | 166.7 kHz (21×), 170.8 kHz (12×), 154.2 kHz (11×) |
| 3D MOT top I MON | 41.3 % | 154.2 kHz (18×), 158.3 kHz (15×), 312.5 kHz (10×) |
| Along cell shim I MON | 4.4 % | 100.0 kHz (7×), 300.0 kHz (5×), 200.0 kHz (4×) |
| **Small bias coil I MON** | **99.3 %** | **345.8 kHz (322×)**, 350.0 kHz (200×), 341.7 kHz (127×) |
| all four SET MON | 0–6 % | nothing above ~10× |

Three coils are broadband-dominated — no line clears ~20×, consistent with quantisation plus
front-end noise. Their I MON lines (100.0, 154.2, 166.7 kHz) differ per unit, have no SET MON
twin, and 12/23 already showed 166.7 kHz, so **they predate every fix made this week**.

## 5. 🔴 The one open fault — LD5CHA 2, and it is not current

99.3 % of that channel's entire noise power is one line and its harmonics.

| harmonic | frequency | amplitude | ÷ floor |
|---|---|---|---|
| h1 | 345.8 kHz | 44.10 mV | **335×** |
| h2 | 691.6 kHz | 7.75 mV | 55× |
| h3 | 1037.4 kHz | 3.75 mV | 27× |
| h4 | 1383.2 kHz | 1.19 mV | 8.5× |
| h5 | 1729.0 kHz | 2.32 mV | 16× |

The amplitude is stable to 0.5 % across four 60 µs blocks of the record (43.3 / 43.4 / 43.2 /
43.4 mV), so it is a steady limit cycle, not a ring following an edge. The phase drifts −231°
over the 240 µs, which puts the line nearer **343 kHz** than 345.8.

### 5a. It is not real current — not in the coil, and not through any bypass

I MON reports 44.1 mV × 2 A/V = **88 mA amplitude**. To push that through an inductor you
need V = I·ωL, and the largest voltage anywhere is the 12 V rail:

| coil inductance | \|Z\| at 346 kHz | max ripple at 12 V | claim / ceiling |
|---|---|---|---|
| 0.38 mH (smallest winding in the lab) | 826 Ω | 14.5 mA | 6× |
| **3.8 mH (rectangular MOT estimate)** | **8256 Ω** | **1.45 mA** | **61×** |
| 5.8 mH (oval coil estimate) | 12 602 Ω | 0.95 mA | 93× |

**Carrying 88 mA through 3.8 mH needs 728 V across the winding.** Even against the
*smallest* inductance in the lab the ceiling is 6× below what I MON reports.

> ⚠️ **Retracted.** The first version of this section accepted that much and then explained
> the line as real current "circulating through the winding's parasitic capacitance and the
> output network, bypassing the inductance". **That does not survive the arithmetic**, and it
> is the obvious escape route, so it has to be costed rather than asserted:
>
> | path | C | \|Z\| at 346 kHz | carries at a *full* 12 V swing |
> |---|---|---|---|
> | coil self-capacitance | ~100 pF | 4.6 kΩ | 2.6 mA |
> | 4 m of coax | ~400 pF | 1.2 kΩ | 10.4 mA |
> | **needed for 88 mA** | **3.4 nF** | **136 Ω** | — |
>
> 3.4 nF is **10–30× more capacitance than exists on that node**, and it would additionally
> need the LDC node swinging the entire rail at 346 kHz. Decisively: **no clamp is fitted**
> ([docs/analysis/monitor-noise.md](../../docs/analysis/monitor-noise.md)), so the one
> component that could supply nanofarads is not in the circuit. **The 88 mA is not current
> through the winding, not through a bypass, not anywhere.**

> ✅ **Corrected 2026-12-29 — the clamp is fitted, on every channel.** This section was
> written on the repo's claim that it was not, and that premise was wrong. **The conclusion
> survives, on a better reason:** the clamp is `D1` **in series** with the TVS, and series
> capacitance is dominated by the smaller part — the diode.
>
> | across J1:1–J1:2 | C | \|Z\| at 346 kHz | carries at 12 V |
> |---|---|---|---|
> | **`D1` + TVS in series — as designed** | **50–150 pF** | 3.1–9.4 kΩ | **1.3–3.8 mA** |
> | a *bare* TVS — **not** what is fitted | 2.5–6.5 nF | 153 Ω | **78 mA** |
>
> A bare TVS would account for the 88 mA almost exactly, so **which of the two sits on the
> terminal block decides this question**, and a **DMM diode test across J1:1–J1:2 settles it in
> 30 seconds**: open both ways is the series pair; ~0.7 V one way and open the other is a bare
> TVS. `D1` was specified to stop Schottky leakage stealing coil current — keeping nanofarads
> off the load is a second benefit nobody claimed for it.
>
> 🔮 **So the forward warning inverts: never substitute a bare TVS, and re-run the diode test
> after any work on the terminal block.** Losing `D1` — by substitution or by a short — puts
> ~100× more capacitance across the coil and moves the resonance 10× lower, into the loop
> bandwidth.

### 5b. 346 kHz may not even be the frequency — these records cannot say

A correctly sampled real tone puts **nothing** at fs/2 − f. Every trace, both scopes, carries
exactly that:

| driver | I MON line | mirror at fs/2 − f | mirror | ÷ line | ÷ floor |
|---|---|---|---|---|---|
| LD10CHA 1 | 100.0 kHz | 2400.0 kHz | 0.83 mV | 0.470 | 3.3× |
| **LD5CHA 2** | **345.8 kHz** | **2154.2 kHz** | **11.48 mV** | **0.260** | **87×** |
| LD5CHA 1 | 166.7 kHz | 2333.3 kHz | 1.02 mV | 0.282 | 5.8× |
| LD10CHA 2 | 154.2 kHz | 2345.8 kHz | 1.07 mV | 0.355 | 6.8× |

Harmonics do not land there either (2154.2 / 345.8 = 6.23, not an integer), so this is a
sampling image — an interleaved or sample-dropping acquisition, not anything physical. At
26–47 % of the line it is far too large to ignore. **The true line could be 346 kHz, or
2.154 MHz, or an alias at 4.654 / 5.346 MHz, and a 1200-point 5 MS/s screen-decimated record
cannot distinguish them.** The same caveat applies retroactively to the 58 kHz, whose true
frequency is now permanently unrecoverable from the 2026-12-23 records.

**Fix: one single-shot capture at full sample rate, no screen decimation** (≥ 20 MS/s, ideally
undecimated). If the line moves, it was an alias.

### 5c. Every I MON has its own line, at its own frequency, per unit

This is what reframes the whole finding. LD5CHA 2 is not a different phenomenon:

| coil | driver | I MON line | amplitude | ÷ floor | SET MON | I / SET | *claims* |
|---|---|---|---|---|---|---|---|
| along-cell shim | LD10CHA 1 | 100.0 kHz | 1.77 mV | 7.1× | 0.016 mV | 111× | 7.1 mA |
| **small bias coil** | **LD5CHA 2** | **345.8 kHz** | **44.10 mV** | **335×** | 4.771 mV | 9.2× | *88.2 mA* |
| 3D MOT bottom | LD5CHA 1 | 166.7 kHz | 3.60 mV | 20.6× | 0.256 mV | 14.1× | 7.2 mA |
| 3D MOT top | LD10CHA 2 | 154.2 kHz | 3.00 mV | 19.1× | 0.038 mV | 79.0× | 12.0 mA |

Four units, **four different frequencies**, and on every one of them **I MON is 9–111× larger
than SET MON**. A disturbance on the shared ground raises both monitors together — that is
what the 58 kHz did, and there **SET MON led**. LD5CHA 2 is the same phenomenon 12–15× larger,
big enough to crosstalk onto its own SET MON, which is why its I/SET ratio is 9× and not 79×.

**And nothing moves it.** LD10CHA 1 reads 100.0 kHz in the grounding-fix session and 100.0 kHz
here. LD10CHA 2 reads 154.2 kHz **with a clean linear 5 V** (28.9× floor) and 154.2 kHz
without it (19.1×). The grounding fix that removed the 58 kHz completely did not touch either
line. **Per-unit frequency, repeatable across sessions and scopes, immune to both the
grounding fix and a clean supply** — that is not environmental and not a ground loop.

### 5d. What it most likely is, and the tests that decide

> ⚠️ **Revised 2026-12-29.** This section first led with *the I MON buffer limit-cycling into
> cable capacitance*. **Retracted** — the frequency tracks the **coil**, and a monitor buffer
> has no way to know the coil's inductance.

**The discriminator, which needs no assumption about any capacitance:**

| comparison | frequencies | apart |
|---|---|---|
| same **driver model**, different coils — LD5CHA 1 vs 2 | 166.7 / 345.8 kHz | **2.07×** |
| same **driver model**, different coils — LD10CHA 1 vs 2 | 100.0 / 154.2 kHz | **1.54×** |
| same **coil type** (the MOT pair), *different driver models*, different monitor gains, 2× different setpoints | 166.7 / 154.2 kHz | **1.081×** |

Two nominally identical MOT coils land **8 % apart on two different driver models**; the same
driver model on different coils lands 1.5–2.1× apart. **The frequency is set by the load.**

**Leading: the loop going unstable at the load's own parallel resonance** — the winding
against its self-capacitance plus the clamp's 50–150 pF. At parallel resonance the load
impedance is *high*, so the pass element can push almost no current there (the 1–3 mA ceilings
stand) **but the voltage at LDC swings hard**, and that swing couples into the monitor nodes —
I MON worst, because it sits across the sense element at the bottom of the swing.

**So: the oscillation is real, its frequency is real and set by the coil, the LDC voltage
swing is real — and the 88 mA is not.** Every observation is used: frequency per *coil*,
current impossibly large, I MON ≫ SET MON, immune to supply and ground.

If f₀ = 1/(2π√(LC)), each line implies an inductance — and **no coil L has ever been
measured**, so these would be the first numbers of any kind for it:

| coil | driver | f₀ | L at C = 50 pF | at 100 pF | at 150 pF |
|---|---|---|---|---|---|
| along-cell shim | LD10CHA 1 | 100.0 kHz | 50.7 mH | 25.3 mH | 16.9 mH |
| 3D MOT top | LD10CHA 2 | 154.2 kHz | 21.3 mH | 10.7 mH | 7.1 mH |
| 3D MOT bottom | LD5CHA 1 | 166.7 kHz | 18.2 mH | 9.1 mH | 6.1 mH |
| **small bias coil** | **LD5CHA 2** | **345.8 kHz** | **4.2 mH** | **2.1 mH** | **1.4 mH** |

The ordering is physical: the **small** bias coil comes out least inductive, and the two MOT
coils come out nearly equal. The project's geometry estimate for a MOT coil is 3.8 mH, so
these run 2–7× above it — which is itself worth knowing, since every ripple and TVS number in
the project is parametrised by L.

> **The trap this sets is the same one the 58 kHz set.** 2 A/V is a calibration of the **sense
> path**. Anything generated *downstream* of the sense element — in the buffer, on the monitor
> pin, in the cable — is not current, and multiplying it by 2 A/V yields a number in amps that
> is not a current.

**Still open: the regulation loop really oscillating** and coupling into both monitor buffers.
Not excluded, and it has one signature nobody has measured.

> ⭐ **Three predictions, cheapest first.**
> 1. **Measure L with an LCR meter.** If the four coils land near the table above for one
>    common C, the tank is confirmed *and* the project finally has inductances. If they do
>    not, this model is dead.
> 2. **Probe LDC differentially**, alongside I MON (the bench plan forbids single-ended
>    probing of LDC). It should be swinging **volts** at 345.8 kHz while I MON claims 88 mA.
>    **If LDC is quiet, the model is wrong** and the monitor-buffer hypothesis comes back.
> 3. **Lift one leg of the clamp** on one channel and re-measure. If f₀ moves, the clamp
>    capacitance is part of the tank. Low current, no fast ramp — that is the protection
>    coming off.

**Ruled out by evidence, not argument:**

| not the cause | why |
|---|---|
| the supply | a clean linear 5 V changes nothing — 154.2 kHz at 28.9× with it, 19.1× without |
| the grounding | the fix that killed the 58 kHz entirely did not touch this |
| the load | the bias winding now passes continuity with no short, and the loop holds **597.5 mA against a 598 mA setpoint** |
| the MOSFET swap | LD5CHA 1 had its MOSFET replaced too and sits at **0.3× floor** at 345.8 kHz |
| the monitor buffer | the frequency tracks the coil, and a buffer cannot know the coil's inductance |
| the environment | the other seven traces read 0.2–1.2× floor there, across two scopes and three other drivers |

**What it costs: nothing in field terms.** Even the absolute ceiling is 1.45 mA out of 598 mA
= **0.24 %**, before any eddy-current shielding. What it costs is what the 58 kHz cost — the
monitors are not trustworthy on that channel.

---

## 6. Impact on a caesium qubit

Chain: δI → δB = (dB/dI)·δI → δν → accumulated phase.

For a **coherent tone** at frequency *f* with frequency-amplitude δν, the phase accumulated
over a free evolution of **any** duration *T* is bounded by

> **φ_max = 2·δν / f**  radians

because the oscillation integrates to at most one half-period's worth of phase. The bound
does not grow with *T*. This is the whole reason fast noise is benign and slow noise is not.

| transition | sensitivity |
|---|---|
| clock \|3,0⟩→\|4,0⟩ | second-order Zeeman, 427.45 Hz/G² → dν/dB = 854.9·B Hz/G |
| magnetically sensitive (g_F = ¼) | first-order Zeeman, **349.9 kHz/G** |

> ⚠️ **dB/dI has never been measured for any of these coils.** The table is parametrised by
> it; scale linearly once you have the number.

**δI = 1 mA (realistic ceiling at 346 kHz)**

| dB/dI | δB | clock @ 1 G | sensitive (g_F=¼) |
|---|---|---|---|
| 10 G/A | 10 mG | 8.6 Hz → φ = 4.9e−5 rad | 3.5 kHz → φ = **2.0e−2 rad** |
| 50 G/A | 50 mG | 42.8 Hz → φ = 2.5e−4 rad | 17.5 kHz → φ = **1.0e−1 rad** |

**δI = 14.5 mA (absolute worst case)**

| dB/dI | δB | clock @ 1 G | sensitive (g_F=¼) |
|---|---|---|---|
| 10 G/A | 145 mG | 124 Hz → φ = 7.2e−4 rad | 50.7 kHz → φ = 2.9e−1 rad |
| 50 G/A | 725 mG | 620 Hz → φ = 3.6e−3 rad | 254 kHz → φ = **1.5 rad** |

**The two transitions get different answers:**

- **Clock pair — safe with room to spare.** φ ≤ 3.6e−3 rad even in the worst row, 2.5e−4 at
  the realistic ceiling. The second-order Zeeman coefficient is ~400× weaker than the
  first-order one, and 346 kHz costs another factor 1e−5 in the phase integral.
- **Magnetically sensitive — not negligible.** 0.02–0.10 rad at the realistic ceiling,
  reaching ~1.5 rad on the most pessimistic assumptions. 0.1 rad is roughly a 0.5 % contrast
  loss per free-evolution period; 1.5 rad would be fatal. **This is the one place the
  346 kHz could actually reach the physics** — a direct argument for running qubits on the
  clock pair, or fixing the oscillation, or both.

## 7. ⚠️ The band that matters is the one this record cannot see

The record is **239.8 µs** long, so its lowest resolvable frequency is **4.17 kHz**.
Mains and its harmonics, thermal drift, 1/f, shot-to-shot setpoint wander — all invisible.
And φ_max = 2δν/f means **that is exactly where a given δI does the most damage**.

Turning the bound around — what δI is allowed for φ < 0.01 rad, at 50 G/A:

| frequency | transition | allowed δB | **allowed δI** |
|---|---|---|---|
| 60 Hz | clock @ 1 G | 0.35 mG | **7.0 µA** |
| 60 Hz | sensitive | 0.86 µG | **17 nA** |
| 1 kHz | clock @ 1 G | 5.9 mG | 117 µA |
| 1 kHz | sensitive | 14 µG | 0.29 µA |
| 346 kHz | clock @ 1 G | 2.0 G | 40 mA |
| 346 kHz | sensitive | 4.9 mG | 99 µA |

At mains the clock pair needs δI below ~7 µA and a sensitive transition below ~20 nA. **This
capture has an LSB of 8–16 mA** — three to six orders of magnitude away from being able to
answer the question. That is not a criticism of the capture: it was taken to hunt a 58 kHz
line, and it settled that. It does mean **the qubit-relevant measurement has not been made
yet.**

---

## Verdict

| | |
|---|---|
| ✅ | **58 kHz ground loop** — gone on all four coils, all four drivers. Closed. |
| ✅ | **Bias shim coil** — scratched enamel, re-wrapped. The undrivable-coil question is closed, and it was a winding fault. |
| ✅ | **3D MOT top/bottom, along-cell shim** — at the scope's resolution floor; nothing suggests anything is wrong |
| ✅ | **DC setpoint** — all four inside ±0.64 % FS monitor tolerance |
| 🔴 | **LD5CHA 2** — a line at an apparent 346 kHz, 335× floor, 99 % of channel noise power. **Not current anywhere** (61× over the inductive ceiling, and no bypass exists). Leading cause: the I MON buffer oscillating into cable capacitance |
| 🔴 | **Every I MON carries its own line** — 100 / 154 / 167 / 346 kHz, one per unit, surviving both the grounding fix and a clean linear 5 V. Same family; LD5CHA 2 is 12–15× the worst |
| ⚠️ | **No frequency in this record can be trusted** — every trace carries a sampling image at fs/2 − f at 26–47 % of the line |
| ⚠️ | **DC–4 kHz has never been measured on any coil** — and it is the band that sets coherence |

## Next

1. ⭐ **Probe LDC and I MON simultaneously on LD5CHA 2, LDC differentially.** Ten minutes,
   and it decides the whole question: a real loop oscillation must put a real voltage swing
   on LDC, so **quiet LDC + 88 mV on I MON means the oscillation is in the monitor buffer,
   downstream of the sense element.** Everything below is conditional on this.
2. ⭐ **Settle the frequency.** One single-shot capture at full sample rate, no screen
   decimation (≥ 20 MS/s, ideally undecimated). Every trace here carries an image at
   fs/2 − f, so 346 kHz may be an alias of 2.154 MHz or higher. This also retroactively
   settles the 58 kHz alias question, which the 2026-12-23 records left permanently open.
3. **The cheap buffer test:** 100 Ω – 1 kΩ in series with the I MON pin *at the driver*, or
   read the pin directly with a 10× probe and no coax. If the line collapses it was the
   buffer driving cable capacitance. Safe in a way filtering is not — it is entirely outside
   the control loop.
4. **Swap test** — the method that already exonerated the driver once. Move the bias coil to
   LD5CHA 1 and a quiet coil onto LD5CHA 2. If the line follows the *driver*, the load and
   the wiring are both out, and the winding already passes continuity.
5. **Only if LDC really swings:** it is compensation. Compare the replaced MOSFET's part
   number against the original (different C_iss / g_fs moves the crossover) and check the
   gate-drive lead length, then check stability across setpoint and temperature. Note the
   control case — LD5CHA 1 had the same repair and sits at 0.3× floor at 345.8 kHz.
6. **Measure the low-frequency band.** This is now the highest-value measurement in the
   project and nothing in three sessions has touched it. 1–10 s record, DC-coupled for the
   setpoint plus AC-coupled at high gain for the ripple, or a dedicated current transducer.
   Target resolution ~1 µA to be meaningful for the clock pair.
7. **Measure dB/dI for every coil.** Every qubit number above is parametrised by it. A
   Hall probe and a current sweep is an afternoon.
8. **Re-capture the three quiet coils at a finer V/div.** At 100 mV/div they are
   resolution-limited and we only have upper bounds.
9. **Before fitting the clamp**, measure the loop with and without it. A `1.5KE` TVS adds
   1–5 nF across the coil, which at 346 kHz is 90–460 Ω — the nanofarad bypass that does not
   exist today and the only path by which this line could ever become real current.

Background: [docs/analysis/monitor-noise.md](../../docs/analysis/monitor-noise.md) ·
[docs/reference/board-layout.md](../../docs/reference/board-layout.md) ·
previous sessions: [2026-12-23](../2026-12-23-driver-noise/) ·
[2026-12-28 grounding fix](../2026-12-28-grounding-fix/)
