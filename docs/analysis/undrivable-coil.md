# The coil the driver cannot control

> ## ✅ RESOLVED 2026-12-28 — it was the winding, not the inductance
>
> The cause was **scratched enamel on the magnet wire**, shorting turns. Re-wrapping the
> wire with 3M tape restored control. On 2026-12-28 the coil ran normally at 598 mA
> alongside the other three — see
> [measurements/2026-12-28-final-characterization/](../../measurements/2026-12-28-final-characterization/).
>
> **The analysis below was right about where to look.** It argued that inductance cannot
> stop a current source holding a steady current, that swapping drivers ruling the driver
> out put the cause in the load or the wiring, and that the fix was a continuity check
> rather than a rewind. That is what it turned out to be. The specific mechanism — damaged
> insulation between turns — is a case the candidate list below did not name explicitly;
> it sits between "open winding" and "a shared return", and a turn-to-turn short is worth
> adding to that list for next time.
>
> ⚠️ Note the driver now on this coil, **LD5CHA 2**, has a separate and still-open fault:
> a 346 kHz loop oscillation at 320× its noise floor. That is a driver problem, not a coil
> problem, and it appeared only after the winding was repaired and the coil could be driven
> at all.


Observed 2026-12-23 on the **small bias coil** (identified on the bench as the
rectangular-geometry winding). Connect it and the LD10CHA has no authority over the
current — the output does not follow the command. **Swapping to a different LD10CHA does
not help**, which is the most informative single fact in the report: it rules out a faulty
driver and puts the cause in the load or the wiring.

Bench note on the page: *"the inductance is probably too high and won't respond. The
controller is not the problem."* The second half is right. The first half is almost
certainly wrong, and it matters, because chasing inductance means rewinding a coil that is
probably fine.

---

## Inductance cannot do this

**At DC an inductor is a short.** It has no say in what steady current a current source can
establish — only in how fast that current may change:

> t = L·ΔI / ΔV

| L | Time to reach 1 A with 10 V of headroom |
|---|---|
| 3.8 mH | 0.38 ms |
| 10 mH | 1.0 ms |
| 100 mH | 10 ms |
| 1 H | 100 ms |

Even a 1 H coil — two orders of magnitude beyond anything on this bench — settles in a
tenth of a second. You would see it as a slow, sluggish, but perfectly *controllable*
current. Nobody would describe it as "cannot be driven".

So the distinction to draw at the bench is:

- **Can it hold a steady DC current, just slowly?** → that is a bandwidth limit, and
  inductance is the right suspect. Expected, benign, quantified by t = L·ΔI/ΔV.
- **Can it not hold a steady DC current at all?** → inductance is *not* the cause. Look
  below.

Inductance has exactly one way to break DC control, and it is not the amount of
inductance — it is **loop stability** (candidate 4).

---

## What does cause "connect it and there is no control"

### 1. Compliance saturation — the leading suspect

The LD10CHA's compliance is **always V+ − 2 V**. Above the current where the load needs
more than that, the pass element is fully on, the loop is open, and MOD INPUT has no
authority. The symptom is exactly the reported one: **the output pegs, I MON sits flat at
some value below the setpoint, and modulating the command does nothing.**

> I_max = (V+ − 2) / R_total

At the V+ = 12 V used in the session:

| R_total | I_max at 12 V | V+ needed for 1.2 A | V+ needed for 2.5 A |
|---|---|---|---|
| 2 Ω | 5.0 A | 4.4 V | 7.0 V |
| 4 Ω | 2.5 A | 6.8 V | 12.0 V |
| 8 Ω | 1.25 A | 11.6 V | 22.0 V |
| **12 Ω** | **0.83 A** | 16.4 V | **32 V — impossible** |
| **20 Ω** | **0.50 A** | **26 V** | 52 V — impossible |
| **40 Ω** | **0.25 A** | 50 V — impossible | impossible |

A *bias* or *shim* coil is usually many turns of thin wire for a small field — which is
precisely the recipe for tens of ohms. At 20 Ω the driver runs out of voltage at 0.5 A and
there is nothing a different LD10CHA can do about it. **This single-handedly explains
"swapping drivers does not help."**

Remember the project already has this failure mode once: the rectangular MOT coil at
≈4.8 Ω hot needs V+ ≥ 14 V for 2.5 A and only had 12 V. Same mechanism, worse coil.

### 2. The LIM trimpot set below the setpoint

The LD10CHA clamps its output at the LIM setting. If LIM sits below what you are
commanding, the driver holds the limit and **ignores MOD INPUT entirely** — a literal
override. The bench plan sets LIM to 3.0 A in Step 1; if that was done with a different
coil in mind, or the pot was moved, this is a 10-second explanation.

**Check:** read **I LIM MON × 4 A/V**. Compare with the setpoint.

### 3. Open or high-resistance connection

A broken winding, a cold crimp or an oxidised banana jack. The driver goes to full
compliance trying to push current into an open and the output pegs. Distinguishing
signature: **SET MON reads the setpoint while I MON reads ≈0.**

**Check:** DMM across the coil at the J1 terminal, with the driver off.

### 4. Loop instability into this particular load

The LDxCHA datasheet says nothing about inductive loads, minimum load resistance, or loop
compensation. A high-L, high-Q winding can push a current loop past its phase margin, and
an oscillating loop looks exactly like no control. This is the one route by which
inductance *can* be the culprit — but it is the Q and the resonance, not the number of
millihenries.

**Check:** scope LDC (differentially!) at 1–10 µs/div. A large oscillation is unmistakable.
**Cure:** damping, not rewinding — a series resistor, or an RC snubber *across the coil*
(a resistor in series with the capacitor; a bare capacitor across the coil is forbidden,
see [monitor-noise.md](monitor-noise.md)).

### 5. A shared return between the two drivers

The LDxCHA output is **not isolated**. If the bias coil's return shares a conductor with
another driver's coil, the two current loops fight through the common impedance and one
driver really does override the other. The reported word — *"connect it and it overrides"* —
fits this well.

**Check:** continuity between the two drivers' LDC/LDA terminals with everything
disconnected. Every driver must have its **own pair of wires to its own coil**, with no
shared return anywhere.

### 6. A short to the chamber

If the winding has shorted to the vacuum chamber or a mount, and the chamber is tied to the
same ground as the supply, part of the current bypasses the coil.

**Check:** DMM from each coil terminal to chamber ground. Expect open.

---

## Triage — 15 minutes, in this order

1. **DMM the coil** (driver off): R and continuity, terminal to terminal. → settles
   candidates 1 and 3.
2. **DMM coil to chamber ground.** Expect open. → candidate 6.
3. **Compute** I_max = (V+ − 2)/R and compare with what you are commanding. → candidate 1.
4. **Read I LIM MON** × 4. → candidate 2.
5. **Continuity between the two drivers' output terminals**, everything unplugged.
   → candidate 5.
6. **Command 0.1 A and measure LDC to GND** with the DMM. LDC ≈ V+ − I·R means the loop is
   regulating and candidates 1–3 and 5 are clear; LDC ≈ 0 means saturated.
7. Only if 1–6 are all clean: **scope LDC differentially** for oscillation. → candidate 4.

Step 1 alone will probably end this. The whole question is one DMM reading away, and the
project has now gone two bench sessions without it.

---

## If it is compliance saturation

Options, in order of how much they cost:

| Fix | Cost | Note |
|---|---|---|
| **Raise V+** | a knob | The LD10CHA takes 5–30 V. At 0.5 A even 30 V dissipates only 15 W in the driver, well inside 50 W. This is nearly free for a *small* coil current |
| **Accept less current** | free | If the bias field needed is small, the coil may simply not need the setpoint it is being given |
| **Rewind with fewer turns of thicker wire** | a rewind | Fewer turns at the same ampere-turns means more current at lower R. Shifts the burden from voltage to copper |
| **Split the winding** | a rewind | Two halves in parallel: ¼ the resistance for the same field at twice the current |

Note that rewinding here goes **opposite** to the advice for the rectangular MOT coil,
where the problem is *heat* and the cure is more turns at lower current. Low R and low
dissipation pull against each other at fixed ampere-turns; which one binds depends on
whether you run out of volts or out of cooling. For a small bias coil at sub-amp currents,
volts bind and heat does not.

---

## Open question for Wavelength support

The datasheet specifies no minimum load resistance, no maximum load inductance and no loop
compensation details. If candidate 4 survives the triage, this becomes the question to ask
— together with the maximum LDC voltage, which is still the single most valuable missing
number in this project.
