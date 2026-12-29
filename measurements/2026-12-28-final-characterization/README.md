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
closed. Three coils sit at the scope's resolution floor. **One driver, LD5CHA 2, is
oscillating at 346 kHz** at 320× its own noise floor. By the inductive ceiling that is
≲1 mA of real current, so it is a driver fault rather than a field problem — but it is not
nothing for a first-order-magnetically-sensitive qubit.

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

## 5. 🔴 The one real fault — LD5CHA 2 oscillates at 346 kHz

99.3 % of that channel's entire noise power is one line and its harmonics.

| harmonic | frequency | amplitude | ÷ floor |
|---|---|---|---|
| h1 | 345.8 kHz | 44.10 mV | **315×** |
| h2 | 691.6 kHz | 7.75 mV | 55× |
| h3 | 1037.4 kHz | 3.75 mV | 27× |
| h4 | 1383.2 kHz | 1.19 mV | 8.5× |
| h5 | 1729.0 kHz | 2.32 mV | 16× |
| *2154 kHz* | *= 2500 − 346* | *11.48 mV* | *82× — alias image of h1, not real* |

**Why this is the driver and not the environment:**

- **Nothing else sees it.** At 345.8 kHz the other seven traces read 0.3–1.3× their floor,
  across both scopes and all three other drivers. Not the supply, not mains, not a shared
  clock, not a scope artefact.
- **I MON is 9× larger than SET MON** at this frequency (44.1 vs 4.77 mV). That is the
  *opposite* of the old ground-loop signature, where SET MON led. A disturbance on the
  shared ground raises both monitors together; one living in the current-regulation loop
  shows up on the sense path first.
- **A clean harmonic comb** means a periodic limit cycle, not broadband noise.
- Both LD5CHAs have had their MOSFET replaced. The other one (3D MOT bottom) is quiet, so
  the repair is not automatically fatal — but a swapped pass device is the first thing to
  suspect when one channel alone starts ringing, because it changes the loop gain and phase
  the compensation was designed around.

### It is not real coil current

I MON reports 44.1 mV × 2 A/V = **88 mA peak** at 346 kHz. To push that through an inductor
you need V = I·ωL, and the largest voltage anywhere is the 12 V rail:

| coil inductance | \|Z\| at 346 kHz | max ripple |
|---|---|---|
| 0.38 mH (smallest coil in the lab) | 826 Ω | **14.5 mA** |
| 3.8 mH (rectangular MOT estimate) | 8257 Ω | 1.45 mA |
| 5.8 mH (oval coil estimate) | 12 603 Ω | 0.95 mA |

Even against the **smallest** inductance in the lab the ceiling is 6× below what I MON
reports. For a real bias coil the ceiling is about **1 mA**. So the 346 kHz is a loop
oscillation seen by the sense resistor — current circulating through the winding's parasitic
capacitance and the output network, bypassing the inductance and producing almost no field.

It still needs fixing: a 320× limit cycle is an uncompensated loop, it dissipates real power
in the pass device, and a loop on the edge of instability moves with temperature and
setpoint.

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
| 🔴 | **LD5CHA 2** — 346 kHz limit cycle, 320× floor, 99 % of channel noise power. Hardware fault. ≲1 mA real current: harmless to a clock qubit, 0.02–0.1 rad to a sensitive one |
| ⚠️ | **DC–4 kHz has never been measured on any coil** — and it is the band that sets coherence |

## Next

1. **Fix LD5CHA 2.** It is the only thing in this dataset that is actually broken. Compare
   its compensation and pass device against LD5CHA 1, which had the same repair and is
   quiet. Check loop stability across setpoint and temperature — a 346 kHz limit cycle can
   move.
2. **Measure the low-frequency band.** This is now the highest-value measurement in the
   project and nothing in three sessions has touched it. 1–10 s record, DC-coupled for the
   setpoint plus AC-coupled at high gain for the ripple, or a dedicated current transducer.
   Target resolution ~1 µA to be meaningful for the clock pair.
3. **Measure dB/dI for every coil.** Every qubit number above is parametrised by it. A
   Hall probe and a current sweep is an afternoon.
4. **Re-capture the three quiet coils at a finer V/div.** At 100 mV/div they are
   resolution-limited and we only have upper bounds.
5. Lower priority: the 100/154/167 kHz I MON lines predate every fix and may be aliases of
   something above 2.5 MHz. Deep-memory single-shot before chasing them.

Background: [docs/analysis/monitor-noise.md](../../docs/analysis/monitor-noise.md) ·
[docs/reference/board-layout.md](../../docs/reference/board-layout.md) ·
previous sessions: [2026-12-23](../2026-12-23-driver-noise/) ·
[2026-12-28 grounding fix](../2026-12-28-grounding-fix/)
