# Analysis

*Added 2026-12-26. Data, script and figures:
`measurements/2026-12-23-driver-noise/` in the LD-protection-circuit repo.*

## Summary

The 11 Hz distortion fault is **closed** — it was the 12 V / 3 A wall adapter, and the bench
supplies fixed it. Two findings replaced it.

The DC noise is a **58 kHz clock shared by the whole bench**, and it is **not coil current** —
it is injected onto the monitor pins. The field is quiet to better than 0.8 %. What the noise
actually costs us is that the monitors are unreadable.

The small bias coil's loss of control is **not inductance**. At DC an inductor is a short.
The leading suspect is compliance saturation, and one multimeter reading settles it.

---

## 1. The noise is a 58 kHz switching clock

Numbers from `glass_axis_shim_CH2.csv`, the cleanest trace:

| | |
|---|---|
| Spikes in the 240 µs record | 14 |
| Spacing | **16.89 ± 0.30 µs → 59.2 kHz**, 1.8 % jitter |
| Shape of one event | < 0.4 µs edge, **+53 mV**, then a −13 mV undershoot recovering over ~10 µs |
| Baseline between events | ramps **linearly** — a sawtooth |
| Harmonics | 58 / 117 / 175 / 233 / 292 kHz |

A fixed kHz-scale rate, a fast edge and a sawtooth recovery is a switch-mode converter. A
control loop hunting would ring roughly symmetrically about the setpoint, and its frequency
would be set by L and the compensation. The LDxCHA output stage is **linear** — it has no
58 kHz of its own by design.

## 2. One source, not one per coil or one per driver

Burst-repetition rate, measured on the envelope of every trace we captured:

| Trace | Rate | Autocorr | pk-pk | Apparent ΔI at 4 A/V |
|---|---|---|---|---|
| I MON, glass-cell shim | 58.8 kHz | 0.89 | 72 mV | 288 mA |
| I MON, 3D MOT top (solo) | 58.1 kHz | 0.86 | 44 mV | 176 mA |
| SET MON, bottom | 57.5 kHz | 0.86 | 92 mV | 368 mA |
| I MON, bottom | 57.5 kHz | 0.86 | 40 mV | 160 mA |
| SET MON, top | 57.5 kHz | 0.86 | 92 mV | 368 mA |
| I MON, top | 57.5 kHz | 0.85 | 32 mV | 128 mA |

**All six agree to 0.9 %** across three different loads and two different drivers. A load
resonance would move with the coil; a per-driver loop oscillation would move with the driver.
Neither does, so the clock is upstream of both — it is being **injected**, not generated.

The MOT coils respond hardest at the 3rd harmonic (≈165 kHz) rather than the fundamental.
Same clock, different ringing response.

## 3. It is not coil current

Three independent arguments.

**(a) The coil is a 1.4 kΩ low-pass at 58 kHz.** A current source cannot push ripple through
an inductor faster than the available voltage allows, and the largest voltage anywhere in the
circuit is the whole supply rail:

> i_pp ≤ ΔV / (2π f L) = 12 V / (2π × 58 kHz × 3.8 mH) = **8.7 mA**  → **2.2 mV** on I MON

The monitors report up to 368 mA. That is **42× the physical ceiling** — and the ceiling is
already generous, since it assumes the linear pass element could slam the full rail across the
coil at 58 kHz, which it cannot.

**(b) SET MON carries it too, and harder.** 92 mV pk-pk against I MON's 32–40 mV on the same
capture. I SET MON is a buffered copy of the internal setpoint — it is **not in the output
current path**, so output-current noise cannot appear there at all. The disturbance is larger
on the channel that physically cannot carry current noise.

**(c) The command is clean.** Probed directly, expt ctrl is flat at 620 mV. A real 368 mA of
setpoint movement would be 184 mV on MOD INPUT at 2 A/V — most of a division. It isn't there.

So the injection point is **between the MOD INPUT connector and the monitor output buffers**:
the driver's internal reference, its ground, or the measurement itself. The note on this page —
*"somehow the LD controller itself pollutes the SET_MON signal inside"* — is the right reading.

### What this means

The field cannot be rippling by more than ~9 mA out of 1.2 A, i.e. **< 0.8 %**, and the metal
chamber's eddy currents attenuate 58 kHz by orders of magnitude on top of that. **The real cost
is that the monitors are unreadable** — drift, overshoot and slow ramps cannot be measured
through 368 mA of apparent hash, and that is exactly what the bench plan needs.

So the goal is not zero noise. It is **monitors trustworthy enough to finish the bench plan**:
under ~10 mV pk-pk, at which point the reading is within sight of the coil's own 9 mA ceiling.

> ⚠️ **Never put a capacitor across the coil.** It forms an LC tank with the winding, presents
> a high impedance to the current source at resonance, and can drive the loop into oscillation.
> Filter the supply, the command, and the monitor *readout* — never the load.

## 4. Two caveats on the captures

**The "expt ctrl off" comparison is confounded.** Turning expt ctrl off also sets the current to
zero, so the test changes two things at once. It cannot distinguish "the box is the source" from
"the noise only appears when current flows".

**Screenshot 03 is at 1 µs/div**, so the whole screen spans ~12 µs — *shorter than the 17 µs
spike period*. A flat screen there is not evidence of absence. Screenshot 05, at 20 µs/div, is
the real "off" reference and it is genuinely clean.

**All three CSVs are the scope's screen export**, decimated to 5 MS/s from the 250–500 MS/s
acquisition. Anything above 2.5 MHz is aliased — the 2.5 MHz lines in the spectra are that
fold-over, not signal. 58 kHz is far below Nyquist and is unaffected, but in principle it could
itself be an alias of something much faster. One full-memory single-shot capture would settle it.

---

## 5. The small bias coil: inductance is the wrong suspect

> *"the inductance is probably too high and won't respond. The controller is not the problem."*

The second sentence is right — **a different LD10CHA behaves identically**, which rules out a
faulty driver and puts the cause in the load or the wiring. The first sentence is almost
certainly wrong, and it matters, because chasing inductance means rewinding a coil that is
probably fine.

**At DC an inductor is a short.** It has no say in what steady current a current source can
establish — only in how fast that current may change, t = L·ΔI/ΔV:

| L | Time to reach 1 A with 10 V of headroom |
|---|---|
| 3.8 mH | 0.38 ms |
| 100 mH | 10 ms |
| 1 H | 100 ms |

Even 1 H — two orders of magnitude beyond anything on this bench — settles in a tenth of a
second. You would see slow and sluggish, but perfectly **controllable**. Nobody would call it
"cannot be driven". So the distinction to draw at the bench is:

- **Holds a steady DC current, just slowly?** → bandwidth limit, inductance is the right
  suspect, benign and quantified by t = L·ΔI/ΔV.
- **Cannot hold a steady DC current at all?** → inductance is not the cause.

### What does cause "connect it and there is no control"

| # | Candidate | Settled by |
|---|---|---|
| **1** | **Compliance saturation.** Compliance is always V+ − 2 V. A many-turn thin-wire bias coil easily reaches tens of Ω; at 20 Ω the driver runs out of voltage at **0.5 A**, the loop opens, the output pegs and MOD INPUT has no authority | **DMM the coil** |
| 2 | **LIM trimpot below the setpoint** — the driver holds the limit and ignores MOD INPUT. A literal override | read I LIM MON × 4 A/V |
| 3 | **Open / high-resistance connection** — signature is SET MON at setpoint, I MON ≈ 0 | DMM continuity |
| 4 | **Loop instability** into a high-Q winding — the only route by which inductance matters, and the cure is damping, not rewinding | scope LDC *differentially* |
| 5 | **Shared return between the two drivers** — the LDxCHA output is not isolated, so two loops fight through a common conductor. This fits the word "override" | continuity between the drivers' output terminals |
| 6 | Short to the chamber | DMM coil to chamber ground |

Compliance headroom, at the V+ = 12 V used in this session:

| R_total | I_max = (12−2)/R | V+ needed for 1.2 A |
|---|---|---|
| 4 Ω | 2.5 A | 6.8 V |
| 8 Ω | 1.25 A | 11.6 V |
| 12 Ω | 0.83 A | 16.4 V |
| 20 Ω | 0.50 A | 26 V |
| 40 Ω | 0.25 A | 50 V — impossible |

**Candidate 1 is the leading suspect, and it explains why swapping drivers does not help.**
No LD10CHA can make voltage it does not have.

---

## 6. Next bench session

Full procedure with blank data tables: `docs/bench-plan-2.md` in the repo.

### Part A — measure the coils *(still never done)*

- [ ] DMM every coil cold at the J1 terminal: R, continuity, and each terminal to chamber ground — subtract the lead resistance
- [ ] R under load: command a low current, measure LDC to GND, R_total = (V+ − LDC) / I
- [ ] Compute I_max = (V+ − 2)/R per coil and compare with the working current

> Every open question on this project — both faults, the choice of V+, the TVS selection — is
> waiting on these numbers, and two bench sessions have now deferred them.

### Part B — the bias coil

- [ ] R_bias from Part A → is it > (V+ − 2) / I_commanded?
- [ ] Read I LIM MON × 4 and compare with the setpoint
- [ ] Continuity between the two drivers' output terminals, all coils unplugged
- [ ] Only if those are clean: scope LDC differentially at 1–10 µs/div for oscillation

### Part C — the 58 kHz

Do the first two before anything else. Together they take ten minutes and they decide which
direction all the rest of the work goes.

- [ ] **Short the probe tip to its own ground clip** at the monitor connector, everything still powered. If 58 kHz survives, it is a **ground loop** and we have been measuring the measurement
- [ ] **Break the confound:** command the same ≈1.2 A from the SET trimpot or a battery + pot, with the expt-ctrl box out of the loop. Persists → driver, supply or measurement. Vanishes → the box is the source
- [ ] Switch off one box at a time (expt ctrl, each bench supply, +5 V control supply, TEC, laser controllers, scope on a different outlet) and watch for 58 kHz to go
- [ ] Scope V+ AC-coupled at J1, 20 mV/div — 58 kHz on the rail means it is conducted and the culprit is a supply
- [ ] Sniffer loop near the driver, the coil cable and each supply — strong pickup through the air means layout and shielding, not filtering
- [ ] **One full-memory single-shot capture at 200–500 ns/div.** Record the spike rise time, the ring frequency inside it, and the burst rate from the hardware frequency counter

Then, cheapest first, re-measuring the monitor pk-pk after each: single-point star ground →
differential measurement of the monitors → twisted pair + shield on MOD INPUT and the monitor
leads → 1 kΩ + 100 nF RC on the monitor outputs *for logging only* → replace whichever converter
the switch-off test named.

---

*Figures to attach: `spike-train.png`, `burst-rate.png`, `spectrum.png` from
`measurements/2026-12-23-driver-noise/figures/`.*
