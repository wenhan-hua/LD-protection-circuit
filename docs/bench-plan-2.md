# Bench Plan 2 — the 58 kHz noise and the undrivable coil

> **Status 2026-12-28.** Parts A and B are done and both faults are closed — the undrivable
> coil was scratched enamel shorting turns, and the 58 kHz was a ground loop, cured by bonding
> earth to J1:4 only. **Part C is superseded by [C7](#c7--the-i-mon-line-is-it-current-at-all-the-2026-12-28-follow-up)**,
> which is the live question: every I MON carries its own line (100 / 154 / 167 / 346 kHz),
> none of them is coil current, and none of them moved when the grounding or the supply was
> fixed.

**Date written:** 2026-12-26 · **Est. time:** 2 hours · **Status:** ready to run
**Supersedes:** [bench-plan.md](bench-plan.md), whose Steps 4 and 6 are done — the supply
was the fault. Its **Step 2 (measure the coil resistance) was never run and is repeated
here as Part A.**

---

## Objective

Three things, in this order:

| Part | Question | Time |
|---|---|---|
| **A** | What is each coil's resistance? *(still unmeasured after two sessions)* | 20 min |
| **B** | Why can the small bias coil not be controlled at all? | 20 min |
| **C** | Where does the 58 kHz on the monitor pins come from, and is it even in the circuit? | 60 min |

Parts A and B are mostly a multimeter. Do them first — B probably ends at the second
reading, and everything in C is easier once the coils are characterised.

Background: [analysis/undrivable-coil.md](analysis/undrivable-coil.md) ·
[analysis/monitor-noise.md](analysis/monitor-noise.md) ·
[2026-12-23 session](../measurements/2026-12-23-driver-noise/)

---

## ⚠️ Read before powering on

- **LDC is a live, floating node.** Never attach a single-ended scope probe to it — the
  ground clip shorts the driver output to ground. **Differential or isolated probe, or a
  battery-powered handheld scope.**
- **Set LIM before connecting any coil.** The LD10CHA can deliver 10 A.
- The LDxCHA case is isolated from electrical ground. Observe ESD precautions.
- **The 12 V / 3 A wall adapter does not come back.** Bench supplies only.

## Equipment

- [ ] DMM (the main instrument for Parts A and B)
- [ ] Oscilloscope ≥ 2 channels + **differential or isolated probe** (mandatory)
- [ ] Bench supplies, 12–30 V, ≥ 5 A
- [ ] A battery + potentiometer, or a clean DC source, for MOD INPUT (Part C2)
- [ ] Short length of wire for a sniffer loop (Part C4)
- [ ] LCR meter if one can be borrowed — would settle L directly

## LD10CHA transfer functions

| Pin | Function | Gain |
|---|---|---|
| J2:1 | MOD INPUT (CC mode) | **2 A / V** |
| J3:2 | I MON | **4 A / V** |
| — | I SET MON · I LIM MON | **4 A / V** |

Compliance **always V+ − 2 V** · V+ range 5–30 V · max 10 A · 50 W no airflow / 70 W with
12 CFM · **no published maximum LDC voltage**.

---

# Part A — Measure every coil

Driver **off and disconnected** for A1. No LCR meter needed for R.

## A1 — DMM, cold, at the J1 terminal

Measure terminal to terminal, then each terminal to chamber ground.

| Coil | R cold (Ω) | → chamber ground | Continuity OK? |
|---|---|---|---|
| Rectangular 200×90, 22 AWG | ______ | ☐ open ☐ **shorted** | ☐ |
| Oval 80×40, 18 AWG | ______ | ☐ open ☐ **shorted** | ☐ |
| **Small bias coil** | ______ | ☐ open ☐ **shorted** | ☐ |
| Glass-cell axis shim | ______ | ☐ open ☐ **shorted** | ☐ |

> Subtract the lead resistance: short the probes together first and note the reading.
> On a 1 Ω coil this is not a refinement, it is most of the measurement.

## A2 — R under load, using the driver as the instrument

For each coil, command a low steady current and measure **LDC to GND** (differential
probe or DMM):

> **R_total = (V+ − LDC) / I**

| Coil | I cmd | MOD IN (V) | V+ (V) | LDC (V) | **R_total** | Agrees with A1? |
|---|---|---|---|---|---|---|
| Rectangular | 0.5 A | 0.25 | | | | |
| Rectangular | 1.0 A | 0.50 | | | | |
| Oval | 0.5 A | 0.25 | | | | |
| Bias coil | 0.1 A | 0.05 | | | | |
| Shim | 0.5 A | 0.25 | | | | |

The difference between A2 and A1 is the **cable + connector resistance**. The project has
been assuming 0.8 Ω for it; this is the chance to check that.

## A3 — Compliance headroom, per coil

| Coil | R_total | I_max at 12 V = (12−2)/R | Working I | V+ needed = 2 + I·R | ☐ |
|---|---|---|---|---|---|
| Rectangular | | | 2.5 A | | |
| Oval | | | | | |
| Bias coil | | | | | |
| Shim | | | | | |

> **Any row where "V+ needed" exceeds the rail in use is a saturated driver.** That row has
> no control authority and no amount of swapping drivers will change it.

---

# Part B — The undrivable coil

Do A1 and A3 for the bias coil first. They may already finish this.

## B1 — The four cheap checks

| # | Check | Reading | Verdict |
|---|---|---|---|
| 1 | **R_bias from A1** | ______ Ω | > (V+−2)/I_cmd → **compliance saturation, candidate 1** |
| 2 | **I LIM MON × 4** | ______ A | below the setpoint → **LIM override, candidate 2** |
| 3 | **Continuity, driver A output ↔ driver B output**, all coils unplugged | ☐ open ☐ **connected** | connected → **shared return, candidate 5** |
| 4 | **Bias coil ↔ chamber ground** (from A1) | ☐ open ☐ **shorted** | shorted → **candidate 6** |

### ✅ Decision point

> **If R_bias > (V+ − 2) / I_commanded → stop. It is compliance saturation.**
> Go to B3. Do not scope anything, do not rewind anything.

## B2 — Only if B1 is clean: is it oscillating?

1. Connect the bias coil. Command a low current, e.g. 0.1 A.
2. **Differential probe on LDC.** 10 µs/div, then 1 µs/div.
3. Record:

   - [ ] **Clean DC** → the loop is fine; re-examine B1, something was missed
   - [ ] **Large oscillation** → candidate 4, loop instability. Note its frequency: ______
   - [ ] **LDC pinned near 0 V** → saturated after all; recheck R
   - [ ] **LDC pinned near V+** → open circuit; recheck continuity

4. If it oscillates, try damping and re-check: series 2–10 Ω, or an RC snubber across the
   coil (**resistor in series with the capacitor** — a bare capacitor across the coil is
   forbidden).

| Damping tried | LDC behaviour | Controllable? |
|---|---|---|
| none | | |
| series ___ Ω | | |
| RC ___ Ω + ___ nF | | |

## B3 — Fix and verify

| Fix | Applied? | Result |
|---|---|---|
| Raise V+ to ______ V | ☐ | |
| Reduce the commanded current to ______ A | ☐ | |
| Give the coil its own dedicated return pair | ☐ | |
| Other | ☐ | |

- [ ] Bias coil holds a steady commanded current
- [ ] MOD INPUT has authority — changing the command changes I MON × 4 proportionally
- [ ] Driver dissipation = LDC × I = ______ W, under 50 W ☐

---

# Part C — The 58 kHz

**Do C1 and C2 before touching anything else.** Half of the possible cures are pointless if
the noise turns out to be in the measurement, and the on/off evidence so far is confounded.

## C1 — ⭐ Is it even in the circuit? *(2 minutes, costs nothing)*

1. Leave everything powered and running exactly as it was.
2. At the monitor connector, **short the probe tip to its own ground clip.**
3. Look at the screen.

| What you see | Conclusion | Then |
|---|---|---|
| **58 kHz still there** | **Ground loop — you were measuring the measurement** | Fix grounding (C6 fix 1) before anything else |
| Flat | The noise is genuinely on the pin | Continue to C2 |

Record: probe-shorted amplitude ______ mV pk-pk, vs ______ mV on the live pin.

## C2 — ⭐ Break the "expt ctrl on/off" confound

The 2026-12-23 comparison turned the expt-ctrl box off, **which also set the current to
zero**. Two variables, one test. Separate them:

1. Ground MOD INPUT (or fit JP1) and use the driver's own **SET trimpot**, or drive MOD
   INPUT from a **battery + potentiometer**.
2. Command the **same current as before, ≈1.2 A** — match it on I MON.
3. Look for 58 kHz.

| Result | Conclusion |
|---|---|
| **58 kHz persists** | Source is the driver, its supply, or the measurement — go to C3 |
| **58 kHz vanishes** | **The expt-ctrl box is the source, confirmed** — go to C5 |

| Configuration | I MON (V) | 58 kHz amplitude | Present? |
|---|---|---|---|
| expt ctrl, 1.2 A *(reference: 72 mV)* | | | ☐ |
| SET trimpot / battery, 1.2 A | | | ☐ |
| SET trimpot / battery, 0 A | | | ☐ |

## C3 — Find the clock

Scope on any monitor pin. Switch off **one box at a time** and watch for 58 kHz.

| Equipment switched off | 58 kHz gone? | Amplitude |
|---|---|---|
| Experiment control box | ☐ | |
| Bench supply — driver 1 | ☐ | |
| Bench supply — driver 2 | ☐ | |
| +5 V control supply | ☐ | |
| TEC controller(s) | ☐ | |
| Laser current controller(s) | ☐ | |
| Nearby wall-wart SMPS | ☐ | |
| Oscilloscope on battery / different outlet | ☐ | |

Also: **scope V+ AC-coupled at the J1 terminal, 20 mV/div.**

| V+ ripple at 58 kHz | Conclusion |
|---|---|
| Present | **Conducted** — the supply rail is carrying it. The culprit is a supply |
| Absent | Not conducted on V+ — look at ground and radiated coupling |

Record: V+ ripple ______ mV pk-pk, phase relative to the monitor spike ______.

## C4 — Conducted or radiated?

Make a 2–3 turn loop of wire, a few cm across, in series with the scope probe. Hold it
**near but not touching** the driver, the coil cable, and each supply in turn.

| Position | 58 kHz picked up? | Amplitude |
|---|---|---|
| Near driver J1 | ☐ | |
| Along the coil cable | ☐ | |
| Near supply 1 | ☐ | |
| Near the expt-ctrl box | ☐ | |

> Strong pickup through the air means the cure is **layout and shielding**, not filtering.

## C5 — ⭐ One spike, properly

This is the capture we do not have. Everything so far is the scope's screen export,
decimated to 5 MS/s, so 58 kHz could in principle be an alias of something much faster.

1. **Single shot, full memory**, maximum sample rate.
2. Trigger on the spike. Timebase **200–500 ns/div**.
3. Record:

| Quantity | Value |
|---|---|
| Spike rise time | ______ ns |
| Ring frequency within the spike | ______ MHz |
| Spike amplitude | ______ mV |
| Burst repetition rate, from the scope's hardware frequency counter | ______ kHz |

- [ ] The counter reads ≈58 kHz → the rate is real, not an alias
- [ ] Save the full-memory waveform to `measurements/` as CSV

> The ring frequency names *which* loop is resonating. The rise time says how much
> bandwidth any cure has to cover.

## C7 — ⭐ The I MON line: is it current at all? *(the 2026-12-28 follow-up)*

**This supersedes C5 as the highest-value capture in this plan.** The 58 kHz is closed, but
every I MON turned out to carry its own line — 100 / 154 / 167 kHz, and **346 kHz on
LD5CHA 2 at 335× its floor** — and none of them moved when the grounding was fixed or when a
clean linear 5 V went in. On LD5CHA 2 the line claims 88 mA, which is **61× more than 3.8 mH
can pass at 346 kHz from a 12 V rail**, so it is not coil current.

**The frequency tracks the coil**, so the leading explanation is the loop going unstable at
the **load's own parallel resonance** — the winding against its self-capacitance plus the
clamp's 50–150 pF. At parallel resonance the load impedance is high, so almost no current
flows but **LDC swings hard**, and that swing couples into the monitor nodes. The steps below
test that, cheapest first.

> ⚠️ **LDC must be probed differentially.** Single-ended probing of LDC is forbidden
> elsewhere in this plan and that still holds. Differential probe, or CH1 − CH2 with two
> matched probes, or a battery-powered scope.

### C7-0 — Two things to read off the terminal block first *(5 minutes, no power)*

Power down. These decide which version of the problem you have, and both were being
*assumed* rather than measured.

**1. Is `D1` in series with the TVS, or is the TVS bare?** DMM on diode test, across
J1:1 (LDC) – J1:2 (LDA), both polarities.

| reading | meaning |
|---|---|
| **open both ways** | `D1` + TVS in series, as designed. Clamp contributes **50–150 pF** |
| ~0.7 V one way, open the other | a **bare TVS**. Clamp contributes **2.5–6.5 nF** |

- [ ] Result: ______________

> This is the whole ballgame for the 88 mA. A bare 2.5–6.5 nF TVS carries **78 mA at 12 V**
> at 346 kHz and would account for the line almost exactly; the series pair carries 1–3 mA
> and cannot. Repeat this test after **any** work on the terminal block — a shorted `D1`
> looks the same as a bare TVS.

**2. Measure L on every coil with an LCR meter** (1 kHz and 10 kHz if it offers both).
**No coil inductance has ever been measured in this project**, and the resonance model
predicts specific values:

| coil | f₀ observed | predicted L at C = 50 / 100 / 150 pF | measured L |
|---|---|---|---|
| along-cell shim | 100.0 kHz | 50.7 / 25.3 / 16.9 mH | ______ |
| 3D MOT top | 154.2 kHz | 21.3 / 10.7 / 7.1 mH | ______ |
| 3D MOT bottom | 166.7 kHz | 18.2 / 9.1 / 6.1 mH | ______ |
| **small bias coil** | **345.8 kHz** | **4.2 / 2.1 / 1.4 mH** | ______ |

- [ ] The four land near one common C → **the LC tank is confirmed**, and C7a–C7c follow
- [ ] They do not → the resonance model is dead; go straight to C7a

> Also record **R** for each coil while the meter is on it. R has never been measured either,
> and it is the input to compliance headroom (A3) and to the TVS standoff choice.

### C7a — LDC and I MON at the same time *(the decider, 10 minutes)*

1. LD5CHA 2 at its 598 mA setpoint, bias coil connected.
2. CH1/CH2 differential across **LDC**, CH3 on **I MON**, CH4 on **SET MON**.
3. Same timebase as the 12-28 records so the numbers compare, then repeat at 200 ns/div.

| Quantity | Value |
|---|---|
| I MON amplitude at the line | ______ mV |
| **LDC amplitude at the same frequency** | ______ mV |
| Phase between them | ______ ° |

- [ ] **LDC swings too** → the regulation loop really is oscillating. Go to C7c.
- [ ] **LDC quiet, I MON swings** → the oscillation is **downstream of the sense element**,
      i.e. in the monitor buffer. The control loop and the field are both fine. Go to C7b.

### C7a-2 — Lift one leg of the clamp *(decisive for the tank, protection comes off)*

Only at **low current with no fast ramp** — this is the flyback protection temporarily
removed, and the LDC pin has no published maximum rating.

- [ ] f₀ moves when the clamp is lifted → the clamp capacitance is part of the tank
- [ ] f₀ unchanged → the tank is the winding's own self-capacitance, and the clamp is
      innocent

### C7b — Is the monitor buffer driving its cable into oscillation? *(cheap, safe)*

> Demoted 2026-12-29. The frequency tracks the **coil** — two nominally identical MOT coils
> land 8 % apart on two different driver models, while one driver model on different coils
> lands 1.5–2.1× apart — and a monitor buffer cannot know the coil's inductance. Keep this
> step only if C7a shows **LDC quiet**.

An op-amp buffer with no series isolation resistor, driving a BNC bulkhead, several metres of
coax and a probe (200–500 pF), can limit-cycle; the frequency follows that amplifier's
gain-bandwidth against its load, which is why it differs per unit and ignores the supply.

1. **100 Ω – 1 kΩ in series with the I MON pin at the driver**, then re-measure.
2. Or read the pin **directly with a 10× probe, no coax at all**.

- [ ] The line collapses → confirmed. Fit the series resistor permanently.

> This is safe in a way filtering is not: it is entirely **outside the control loop**. The
> standing warning about capacitors across the coil does not apply here.

### C7c — Only if LDC really swings: it is compensation

1. Compare the **replaced MOSFET's part number** against the original — different C_iss or
   g_fs moves the loop crossover the compensation was designed around.
2. Check the **gate-drive lead length and layout**.
3. Sweep **setpoint and temperature** — a marginal loop moves.

> Control case: **LD5CHA 1 had the same MOSFET repair and sits at 0.3× floor** at 345.8 kHz,
> so the repair is not automatically fatal.

### C7d — Settle the frequency, once, for every line in the project

Every trace in both 12-28 records carries a sampling image at exactly **fs/2 − f**, at
26–47 % of the line — which a correctly sampled real tone cannot produce. **So no frequency
in any record so far is trustworthy**, including the 58 kHz.

1. **Single shot, full memory, maximum sample rate, no screen decimation** (≥ 20 MS/s).
2. Read the scope's **hardware frequency counter**, which does not go through the decimation.

| Quantity | Value |
|---|---|
| Line frequency, undecimated FFT | ______ kHz |
| Hardware counter | ______ kHz |
| Image at fs/2 − f still present? | ______ |

- [ ] Same frequency as before → real. Different → it was an alias all along.

### C7e — Swap test, the method that already worked once

Move the bias coil to LD5CHA 1 and a quiet coil onto LD5CHA 2.

- [ ] The line follows the **driver** → the load and the wiring are both out. (The winding
      already passes continuity with no short, and the loop holds 597.5 mA against a 598 mA
      setpoint, so this is a confirmation rather than a discovery.)
- [ ] The line follows the **coil** → unexpected; stop and re-think.

### C7f — Before the clamp goes in

A `1.5KE`-series TVS carries roughly **1–5 nF** of junction capacitance — **90–460 Ω across
the coil at 346 kHz**. That is precisely the nanofarad bypass that does **not** exist today,
and the only path by which any of these lines could become real current.

- [ ] Record the I MON spectrum **immediately before and immediately after** fitting the clamp
      on the first channel, at the same setpoint and timebase.

---

## C6 — Cures, cheapest first

Apply in order, re-measuring the monitor pk-pk after each.

| # | Fix | Applied | Monitor pk-pk after |
|---|---|---|---|
| 1 | **Single-point star ground** for driver, supplies, expt ctrl and scope; lift redundant returns | ☐ | |
| 2 | **Differential measurement** of the monitors | ☐ | |
| 3 | **Twisted pair + shield** on MOD INPUT and the monitor leads, shield grounded at the driver end only | ☐ | |
| 4 | **RC on the monitor outputs, for logging only** — 1 kΩ + 100 nF, f₋₃dB ≈ 1.6 kHz, 30 dB down at 58 kHz. Does not touch the control loop | ☐ | |
| 5 | **Replace the converter C3 named** with a linear supply | ☐ | |
| 6 | **Common-mode choke** on the supply leads into the driver | ☐ | |
| 7 | Ferrite + 100 nF at MOD INPUT — only if C2 showed the command path carries it | ☐ | |

> ⚠️ **Never put a capacitor across the coil.** It forms an LC tank with the winding,
> presents a high impedance to the current source at resonance, and can drive the loop into
> oscillation. Filter the supply, the command, and the monitor *readout* — never the load.

### Success criterion

Not "zero noise". **The monitors become readable enough to finish the bench plan** — a
steady current visibly steady, a slow ramp visibly a ramp. Target: monitor pk-pk below
**10 mV** (= 40 mA), at which point the reading is within sight of the coil's own physical
ceiling of ≈9 mA.

---

# Part D — Finish the original plan

Once A–C are done, the remaining steps of [bench-plan.md](bench-plan.md) still apply and
are now measurable:

- [ ] **Step 3** — DC baseline and the 5-minute thermal drift check, per coil
- [ ] **Step 7** — set the final V+ from the measured resistances (A3)
- [ ] **Step 8** — reinstall D1 + TVS, sized to the final V+
- [ ] **Step 9** — final verification

---

## Data to bring back

1. **Measured R for all four coils** (A1, A2) — the single most valuable number, twice deferred
2. Whether the bias coil's R explains its loss of control (B1)
3. The **probe-shorted** reading (C1) — this one line reinterprets everything else
4. Whether 58 kHz survives without the expt-ctrl box (C2)
5. Which box, if any, switching off kills it (C3)
6. **One full-memory single-shot spike capture** (C5), saved as CSV

Drop new captures in `measurements/<date>-<topic>/data/` and point
`measurements/README.md` at them.

## Still unanswerable from the datasheet

- **Maximum LDC voltage** — unpublished. Every clamp level remains a judgement call below
  the 28 V compliance figure. Still the single most valuable missing number.
- **Minimum load resistance, maximum load inductance, loop compensation** — the datasheet is
  silent. If B2 shows oscillation, this becomes a support question for Wavelength.
