# The 58 kHz noise on SET MON and I MON

Measured 2026-12-23. Data, script and figures:
[measurements/2026-12-23-driver-noise/](../../measurements/2026-12-23-driver-noise/).

> ## ✅ RESOLVED 2026-12-28 — it was a ground loop
>
> Bonding protective earth to **J1:4 only** (the GND next to V+, the sole pin the datasheet
> allows to carry current) **removes the 58 kHz entirely**. At the same 20 µs/div timebase
> that found it, the amplitude at 57.5 kHz drops from **4.2× the broadband floor to
> 0.6–1.0×** — no line left — and SET MON falls from **92 mV to 14 mV pk-pk**.
>
> **It was the grounding, not the supply.** The 58 kHz is already gone on the unit that
> still has the switching wall adapter fitted, which rules out the converter-hunt that
> section 5 below sets up.
>
> What is left is a **different, faster line on I MON only** (~100 kHz on one unit, ~156 kHz
> on the other, 46× above its floor) that **predates both fixes** — 2026-12-23's I MON
> already showed it at 166.7 kHz, buried under the 58 kHz. It is at a different frequency on
> each unit, so it is not a shared external clock, and a clean 5 V supply does not touch it.
>
> ### 🔴 That line is a family, not one fault — and it is not current
>
> **Every I MON on every driver carries its own line, at its own frequency.** This is the
> finding that reframes the 346 kHz on LD5CHA 2 — it is not a unique hardware fault, it is
> the same phenomenon 12–15× larger:
>
> | coil | driver | I MON line | ÷ floor | SET MON | I / SET |
> |---|---|---|---|---|---|
> | along-cell shim | LD10CHA 1 | 100.0 kHz | 7.1× | 0.016 mV | 111× |
> | **small bias coil** | **LD5CHA 2** | **345.8 kHz** | **335×** | 4.771 mV | 9.2× |
> | 3D MOT bottom | LD5CHA 1 | 166.7 kHz | 20.6× | 0.256 mV | 14.1× |
> | 3D MOT top | LD10CHA 2 | 154.2 kHz | 19.1× | 0.038 mV | 79.0× |
>
> **Nothing moves any of them.** The grounding fix that removed the 58 kHz entirely did not
> touch these. LD10CHA 2 reads 154.2 kHz **with a clean linear 5 V** (28.9× floor) and
> 154.2 kHz without it (19.1×). LD10CHA 1 reads 100.0 kHz in both sessions. Per-unit
> frequency, repeatable across sessions and scopes, **immune to both the grounding fix and
> a clean supply** — so neither the supply nor the ground is the source.
>
> **It is not current — but the reason is the series diode, not a missing clamp.**
> LD5CHA 2's line claims 88 mA at 2 A/V; pushing that through 3.8 mH at 346 kHz needs
> **728 V** across the winding against a 12 V rail. The capacitive bypass needs **3.4 nF**,
> and here the detail matters: **the clamp is fitted on every channel** (bench, 2026-12-29 —
> two earlier notes in this repo said it was not, and they were wrong), but it is `D1` in
> series with the TVS, cathode to cathode. **Series capacitance is dominated by the smaller
> part, which is the diode: 50–150 pF, not the TVS's 2.5–6.5 nF.**
>
> | across J1:1–J1:2 | C | \|Z\| at 346 kHz | carries at 12 V |
> |---|---|---|---|
> | **`D1` + TVS in series — as designed** | **50–150 pF** | 3.1–9.4 kΩ | **1.3–3.8 mA** |
> | a *bare* TVS — **not** what is fitted | 2.5–6.5 nF | 153 Ω | **78 mA** |
>
> A bare TVS would account for the 88 mA almost exactly, so **which of the two is on the
> terminal block decides this** — and a **DMM diode test across J1:1–J1:2 settles it in
> 30 seconds**: open both ways is the series pair; ~0.7 V one way and open the other is a bare
> TVS. The series diode was chosen to stop Schottky leakage stealing coil current, and it
> happens to keep nanofarads off the load as well.
>
> **The frequency tracks the coil, not the driver.** This names the mechanism, and it needs no
> assumption about any capacitance: the **two nominally identical MOT coils land 8 % apart**
> (166.7 and 154.2 kHz) across *two different driver models*, two different monitor gains and
> 2× different setpoints — while the *same* driver model on *different* coils lands
> **1.5–2.1× apart**. An oscillating monitor buffer has no way to know the coil's inductance,
> so that hypothesis, which was the leading one here yesterday, is out.
>
> **Leading cause: the loop going unstable at the load's own parallel resonance** — the
> winding against its self-capacitance plus the clamp's 50–150 pF. At parallel resonance the
> load impedance is *high*, so the pass element can push almost no current there (the 1–3 mA
> ceilings stand) **but the voltage at LDC swings hard**, and that swing couples into the
> monitor nodes — I MON worst, because it sits across the sense element at the bottom of the
> swing. Note the I MON ≫ SET MON asymmetry is the *opposite* of the 58 kHz signature, where
> SET MON led: a shared-ground disturbance raises both monitors together, something in the
> sense path does not. So **the oscillation is real, its frequency is real and set by the
> coil, the LDC swing is real — and the 88 mA is pickup from a voltage, scaled by a constant
> that only applies to current through the sense element.** The same error as the 368 mA, one
> layer further in.
>
> ⚠️ `final-design.md` calls the reverse-biased clamp "invisible to the circuit". **At DC,
> yes. At the loop crossover it is 50–150 pF across the coil** — comparable to the winding's
> own self-capacitance, and enough to set this resonance with it. That sentence needs a
> frequency qualifier.
>
> ⭐ **The model makes three predictions, cheapest first.**
> 1. **Measure L with an LCR meter.** f₀ = 1/(2π√(LC)) implies 2–5 mH for the bias coil,
>    9–27 mH for each MOT coil and 25–63 mH for the shim (at C = 40–100 pF). If the measured
>    values land near those for one common C, the tank is confirmed — **and this project
>    finally has coil inductances, which nothing in three bench sessions has produced.**
> 2. **Probe LDC differentially**, alongside I MON. It should be swinging *volts* at
>    345.8 kHz while I MON claims 88 mA. **If LDC is quiet, this model is wrong** and the
>    monitor-buffer hypothesis comes back.
> 3. **Lift one leg of the clamp on one channel** and re-measure. If f₀ moves, the clamp
>    capacitance is part of the tank. Low current, no fast ramp — that is the protection
>    coming off.
>
> ⚠️ **And no frequency in any of these records can be trusted.** Every trace on both scopes
> carries a sampling image at exactly **fs/2 − f**, at 26–47 % of the line — which a
> correctly sampled real tone cannot produce, and which harmonics do not explain
> (2154.2 / 345.8 = 6.23). The true lines could be at 2.154 MHz or above. This applies
> retroactively to the 58 kHz too, whose true frequency is now permanently unrecoverable
> from the 2026-12-23 records. **One single-shot capture at full sample rate settles it.**
>
> Worked through in
> [measurements/2026-12-28-final-characterization/analyze_imon_lines.py](../../measurements/2026-12-28-final-characterization/analyze_imon_lines.py)
> → [outputs/imon-lines.txt](../../measurements/2026-12-28-final-characterization/outputs/imon-lines.txt).
>
> Full write-up and caveats (4.0 mV quantisation, confirmed aliasing, scope confound):
> **[measurements/2026-12-28-grounding-fix/](../../measurements/2026-12-28-grounding-fix/)**.
>
> **Confirmed on all four coils, 2026-12-28.** The final characterisation drove 3D MOT top,
> 3D MOT bottom, the along-cell shim and the small bias coil simultaneously on four drivers
> and two scopes. Every one of the eight traces reads **0.3–1.1× the floor at 57.5 kHz**.
> The line is gone across the whole system, not just on the one unit that was fixed first.
> See **[measurements/2026-12-28-final-characterization/](../../measurements/2026-12-28-final-characterization/)**,
> which also finds the one thing that *is* still wrong: a **346 kHz limit cycle on
> LD5CHA 2**, confined to that single driver, with the opposite SET/I signature to the
> ground loop described here (I MON 9× larger than SET MON, not the reverse).
>
> *The analysis below is kept as written on 2026-12-23. Its reasoning about where the loop
> was turned out to be right; its ranking of candidate sources did not.*

---

## The finding in one paragraph

Every monitor pin on both LD10CHAs carries a spike train at **57.5–58.8 kHz**, phase-stable
to 0.9 % across three different coils and two different drivers, with harmonics out past
300 kHz. It reads as up to **368 mA peak-to-peak** of apparent current. It is **not coil
current**: at 58 kHz the coil is a 1.4 kΩ inductive impedance, so the physical ceiling on
current ripple from a 12 V rail is **8.7 mA**. The disturbance is being injected onto the
driver's internal reference, its ground, or the measurement itself — most likely from a
switch-mode converter that everything on the bench shares.

---

## Why it cannot be real current — three independent arguments

### (a) The coil is a 1.4 kΩ low-pass at 58 kHz

A current source cannot push ripple through an inductor faster than the available voltage
allows. The bound is hard, because the largest voltage *anywhere* in the circuit is the
supply rail:

> i_pp ≤ ΔV / (2π f L) = 12 V / (2π × 58 kHz × 3.8 mH) = **8.7 mA** → **2.2 mV** on I MON

| Coil | L | \|2πfL\| at 58 kHz | i_pp ceiling | On I MON |
|---|---|---|---|---|
| Rectangular 3D MOT | 3.8 mH | 1.38 kΩ | 8.7 mA | 2.2 mV |
| Oval | 5.8 mH | 2.11 kΩ | 5.7 mA | 1.4 mV |

Observed: 32–92 mV, i.e. 128–368 mA. **Up to 42× the physical ceiling.** And that ceiling
is generous — it assumes the driver's linear pass element could slam the full rail across
the coil at 58 kHz, which it cannot.

### (b) SET MON carries it too, and harder — the same event, at the same instant

This is the one that settles it, and the bench note had already spotted it.

**I SET MON is a buffered copy of the internal setpoint.** It is not in the output current
path. Nothing the load does can appear on it. Yet SET MON shows **92 mV pk-pk** against
I MON's 32–40 mV on the same capture — the disturbance is *larger* on the channel that
cannot carry current noise at all.

And it is demonstrably **the same event**. Cross-correlating the envelopes of the 4-channel
capture gives **r = 0.92–0.97 for all six channel pairs, every one peaking at zero lag**
(within one 200 ns sample) — including SET MON against SET MON on *two different drivers*
(r = 0.97). Two independent signal paths in two independent boxes cannot pick up the same
disturbance at the same frequency, the same phase and the same instant. The noise is not in
either signal path; it enters through the three things the paths share: the **ground
reference** the monitor buffers sit on, the **supply rails**, and the **measurement**.

The amplitude ratio SET MON / I MON is **2.0× rms on the bottom driver and 2.1× on the
top** — the same fixed ratio on an independent driver. That is one disturbance seen through
two coupling factors, not two noise sources.

What "noisy SET MON" therefore means: the monitor outputs are referenced to the driver's
**signal ground**, the scope references them to **earth**, and we are plotting the difference
between the two. Which is also why probing expt ctrl directly looked clean — a different
node with a different ground path, where probe ground and source ground sit together.

**The board confirms the mechanism.** The LDxCHA has **one ground node brought out on five
pins**, and the datasheet says so twice: J1:4 is "used for high current return. *This pin is
internally connected to pin J5:2*", while J2:2, J2:6, J3:4 and J5:2 each carry the warning
"*not to be used for high current return*". The split is a Kelvin partition that only works
while the user keeps load current out of the four quiet pins. Full reconstruction, and the
continuity check that confirms it: **[reference/board-layout.md](../reference/board-layout.md)**.

**And the as-built wiring breaks it in one specific place.** Checked 2026-12-27 against the
enclosure photo and the as-built description:

- Both monitor BNC returns land on **J3:4** — "the ground reference for the monitors on
  connector J3". **This is correct**; the monitor readout reference is not the fault.
- An external **GND–GND jumper links J5 to J2**. Those pins are already one node inside the
  module, so the wire closes a loop around the internal copper and splits return current
  between the two paths — at 58 kHz by inductance, not resistance.
- The pair is the worst on the board: **J5:2 is internally connected to J1:4**, the
  high-current return, while **J2:2 is the modulation reference** — and MOD INPUT is a live
  command input that sums with the trimpot at **2 A/V**. So
  `SET = trimpot + 2 A/V × [V(J2:1) − V(J2:2)]`: 50 mV on J2:2 is a **100 mA command**. The
  setpoint genuinely moves; this is not only a readout artefact.
- The datasheet concedes the mechanism: **JP1** shorts MOD INPUT to GND and is specified to
  "minimize output current noise" — which requires that path to carry gain. External
  modulation needs JP1 removed, i.e. the exposed configuration.
- **Second loop:** three BNC bulkheads (MOD INPUT, SET MON, I MON) on the aluminium case. If
  the shells are bonded to the panel, circuit ground touches the chassis at three points on
  three *different* board GND pins and the case bridges them in parallel. Isolated bulkheads
  leave one path.

![ground topology](../../figures/ground-topology.png)

### (c) It is 17 000× the driver's own rated noise

The datasheet's spec for the LD10CHA (p. 6) is **22 µA RMS noise current at 100 kHz**, at
500 mA output. At the 4 A/V monitor gain that is **5.5 µV** on I MON. We are looking at
**92 mV**. Whatever is on those pins, the driver's output stage did not make it — not even
if it were performing 10 000 times worse than specified.

### (d) The command itself is clean

Screenshot `08-exptctrl-direct-ch3.png` probes the experiment-control output directly:
dead flat at 620 mV, 200 mV/div. If the setpoint really were moving by 368 mA (= 184 mV on
MOD INPUT at 2 A/V), that would be most of a division. It isn't there.

So the injection point is **between the MOD INPUT connector and the monitor output
buffers** — inside the driver, on its ground reference, or in the scope measurement.

---

## Why a switch-mode converter, and not a loop oscillation

| Evidence | Switching converter | LD10CHA loop oscillation |
|---|---|---|
| Rate identical across 3 loads and 2 drivers (0.9 %) | ✅ one external clock | ❌ would track L and the driver |
| Fixed 58 kHz with 1.8 % jitter | ✅ typical free-running converter | ❌ loop frequency is set by L and the compensation |
| <0.4 µs edge then a linear sawtooth recovery | ✅ switch transition + ramp | ❌ would ring ~symmetrically about the setpoint |
| Appears on SET MON | ✅ common reference / ground | ❌ loop noise is in the current path only |
| Harmonic comb to >300 kHz | ✅ a rectangular switching waveform | ❌ oscillation gives one line and low-order harmonics |

The LDxCHA output stage is **linear** — there is no 58 kHz anything inside it by design, and
the board photos in
[measurements/…/data/photos/](../../measurements/2026-12-23-driver-noise/data/photos/)
confirm it: **no inductor or transformer anywhere on the board.** Whatever runs at 58 kHz
was made somewhere else and conducted in. (The 2026-12-27 photograph shows the driver
installed in an aluminium enclosure with panel BNC bulkheads — the earlier note here, that it
ran bare on standoffs with unshielded flying leads, described the board photographs alone and
is superseded.)
58 kHz is squarely in the range of small flyback and buck converters.

**Candidate sources, in rough order of likelihood:**

1. The **experiment-control box's own supply** (its DAC rails) — the noise appears when
   expt ctrl is turned on. Note the confound in the next section before trusting this.
2. The **bench supply's own switching pre-regulator**. "Bench supply" is not the same as
   "linear". Check the model.
3. The **+5 V control supply** feeding the LD10CHAs.
4. A **laser or TEC controller** sharing the rack and the ground.
5. The **scope's own supply**, coupling through probe ground.

---

## ⚠️ The confound in the on/off comparison

"Expt ctrl off" also means **zero current**. So the comparison that produced the result
changes two things at once: whether the expt-ctrl box is active *and* whether the driver is
conducting. It cannot distinguish "the box is the source" from "the noise only shows up
when current flows".

**Break the confound first.** Command the *same* 1.2 A without the expt-ctrl box — ground
MOD INPUT (or fit JP1) and use the driver's own SET trimpot, or feed MOD INPUT from a
battery and a potentiometer.

- Noise **persists** → the source is the driver, its supply, or the measurement.
- Noise **vanishes** → the expt-ctrl box is the source, confirmed.

This is a 5-minute test and everything below depends on which way it goes.

---

## Diagnostic sequence

**D1 — Is it even in the circuit?** Short the probe tip to its own ground clip at the
monitor connector, leaving everything powered. If 58 kHz is still on the screen, you are
measuring a **ground loop**, and part of what you have been calling driver noise is the
measurement. Do this before anything else; it costs nothing.

**D2 — Break the confound.** As above: same current, no expt-ctrl box.

**D3 — Find the clock.** With a scope on any monitor pin, switch off one piece of
equipment at a time (expt ctrl, each bench supply, TEC/laser controllers, nearby SMPS wall
warts) and watch for 58 kHz to disappear. Also scope V+ AC-coupled at the J1 terminal at
20 mV/div — if the 58 kHz is on the rail, it is conducted and the culprit is the supply.

**D4 — Separate conducted from radiated.** Loop the probe lead into a small coil near,
but not touching, the driver and the cabling. If you pick up 58 kHz through the air, the
cure is layout and shielding, not filtering.

**D5 — Measure one spike properly.** 200–500 ns/div, single shot, full memory. Record the
edge rise time and the ring frequency. The ring frequency identifies *which* loop is
resonating; the rise time tells you how much bandwidth the cure needs. This capture is
also the only way to check that 58 kHz is not an alias of something much faster — the
existing records are screen-decimated to 5 MS/s.

---

## Fixes, cheapest first

Do not start here. **D1 and D2 come first** — half of these are pointless if the 58 kHz is
a ground loop in the probe.

| | Fix | Addresses |
|---|---|---|
| 0 | **Remove the J5–J2 GND jumper** (power down first — opening a return with coil current flowing kicks; the clamp is fitted, but do not lean on it for this). The pins are internally connected, so nothing is disconnected | the confirmed loop |
| 0b | **Isolate the BNC bulkhead shells from the case**, or if that is impossible, remove every *other* circuit-ground-to-case wire | multi-point chassis ground |
| 1 | **Single-point ground.** One star ground for driver, supply, expt ctrl and scope. Lift every redundant return. **Never wire two board GND pins to each other externally** | ground loops (D1) |
| 2 | **Measure the monitors differentially** — differential probe, or CH1 − CH2 with two matched probes, or a battery-powered scope | common-mode; also safer, since the bench plan already forbids single-ended probing of LDC |
| 3 | **Twisted pair + shield** for MOD INPUT and the monitor leads, shield grounded at the driver end only | radiated and common-mode pickup |
| 4 | **RC on the monitor outputs for logging only** — 1 kΩ + 100 nF gives f₋₃dB ≈ 1.6 kHz, 30 dB down at 58 kHz. Harmless if you only ever read these DC, and it does **not** touch the control loop | monitor readability |
| 5 | **Replace the offending converter** with a linear supply once D3 names it | the source itself |
| 6 | **Common-mode choke** on the supply leads into the driver | conducted noise |
| 7 | **Ferrite + 100 nF at MOD INPUT** — only if D2 shows the command path is carrying it | conducted noise on the command |

> **Tried on 2026-12-28, and it is the single biggest win so far.** Earth bonded to
> **J1:4 only**, with an unchanged unit as the control: **I MON 5.5× quieter**
> (76.2 → 13.9 mV rms), 2.6× overall, and the SET MON ↔ I MON zero-lag correlation falls
> from +0.24 to +0.02 — the shared-ground term is gone. Adding a **clean 5 V supply** on top
> (fix 5 above) bought a further **1.44×**, reaching **7.0× on I MON** and 3.8× overall
> against the control. What remains is **larger on SET MON than on I MON** (2.1×), which
> points at the command path rather than the return path — i.e. fix 3 is the next one to
> try. Caveat: the control sat on a different scope, so the 1 → 2 step is confounded until
> the scopes are swapped. Full write-up:
> [measurements/2026-12-28-grounding-fix/](../../measurements/2026-12-28-grounding-fix/).

**Never put a capacitor across the coil.** It forms an LC tank with the winding, presents a
high impedance to the current source at resonance, and can push the loop into oscillation.
Filter the supply, the command and the monitor *readout* — never the load.

---

## How much does this actually matter?

Possibly not at all, and that is worth settling before spending a week on it.

The field cannot be rippling by more than ~9 mA out of 1.2 A, i.e. **< 0.8 %**, and in a
metal vacuum chamber eddy currents attenuate 58 kHz by orders of magnitude on top of that.
The real cost of the noise is that it **makes the monitors unreadable** — you cannot
measure drift, overshoot or a slow ramp through 368 mA of apparent hash, and the bench plan
needs exactly those measurements.

So the priority is: **make the monitors trustworthy enough to finish the bench plan.** That
is fixes 1–4. Hunting the converter (fix 5) only matters if the atoms care, which they
probably do not.

> If field stability at the 10⁻³ level does matter, measure the **field**, with a pickup
> coil or a magnetometer at the cell. Never infer it from I MON — as this page shows,
> I MON is reporting something that is not current.
