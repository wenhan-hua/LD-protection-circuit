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
> rather than a rewind. That is what it turned out to be. **Where it was wrong was the
> ranking.** "Shorted turns in the winding" is on the candidate list below, marked only
> 🟡 *possible*, while a path from the far end of the winding to ground — a short to earthed
> metal or a shared return bus — was promoted to leading on the strength of the supply
> dropping into CC. A turn-to-turn short puts the supply into CC just as well, and it is
> internal to the load, which is why swapping drivers changed nothing. **CC mode said
> "low-resistance path", and the list read that as "to ground" when it only meant "across
> part of the winding".** Next time, check continuity turn-to-turn before reasoning about
> the return path at all — it is the cheaper measurement and it discriminates.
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

> **Revised 2026-12-27** after reconstructing the board and the as-built enclosure wiring.
> Two candidates were added (a clamp conducting in normal operation; the output not actually
> being enabled), one was promoted from "partial bypass" to "total loss of control" (a short
> from the LDC side to earthed metal), and the topology section at the top is new and is what
> makes that promotion necessary.

Bench note on the page: *"the inductance is probably too high and won't respond. The
controller is not the problem."* The second half is right. The first half is almost
certainly wrong, and it matters, because chasing inductance means rewinding a coil that is
probably fine.

---

## First, the topology — because it changes what a "short" means

Two separate pin descriptions on datasheet p. 4 say the same thing:

> **J1:2 LDA** — "Connect this pin to the Laser Diode Anode. *This pin is internally
> connected to V+.*"
> **J1:3 V+** — "*It is internally connected to the laser diode anode (LDA).*"

So **LDA is not an output. It is V+.** The load hangs between the rail and `LDC`, and `LDC`
is the node the driver actually controls:

```
V+ ──┬── J1:3
     └── J1:2 LDA ──[ coil ]── J1:1 LDC ──▶ pass element + current sense ──▶ J1:4 GND
                                            └── this is the only thing being regulated
```

Everything the loop knows about the current, it knows from the sense element **between LDC
and GND**. That has one brutal consequence:

> **Any contact between the LDC-side of the load and ground destroys control completely.**

Current then runs `V+ → coil → (earth) → GND`, **bypassing the sense element entirely**. The
loop measures too little current, commands harder, and still cannot move the real coil
current. The phrase from the bench — *"connect it and it overrides the driver"* — describes
this exactly. A short on the **LDA** side looks completely different: V+ straight to ground,
and the bench supply current-limits.

This matters now because the 2026-12-27 enclosure photograph shows the driver **in an
aluminium case with circuit ground bonded to it**. Earth is no longer somewhere out in the
lab; it is 2 cm from the output terminals, and it is on the chamber too.

**None of this is the J5–J2 ground fault.** That one explains the 58 kHz on the monitors and
nothing else. These are two independent problems, and fixing the jumper will not make this
coil drivable. See [monitor-noise.md](monitor-noise.md).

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

## Why *this* coil and not the others — the discriminator is R

Three other coils on the same bench, through the same drivers, with the same grounds, work.
So the explanation has to be something that **differs between coils**. That alone eliminates
most of the candidate list:

| Candidate | Differs between coils? | After the CC-mode evidence below |
|---|---|---|
| **Short to earthed metal** | ✅ depends where the winding physically sits | 🟢 **leading** |
| **Shared return bus to another coil** | ✅ depends on the harness | 🟢 **leading** |
| Shorted turns in the winding | ✅ per-coil by definition | 🟡 possible |
| Compliance saturation | ✅ a direct function of R_coil | 🔴 **demoted — see below** |
| Clamp conducting (if one is fitted) | ✅ threshold is I·R_coil, highest R first | 🔴 demoted with it |
| Open / high-resistance connection | ✅ per-coil by definition | 🔴 contradicted by CC |
| Modulation bandwidth | ✅ a function of L_coil | 🔴 cannot put a supply into CC |
| Loop instability | ✅ a function of this winding's L and Q | 🔴 unlikely |
| LIM trimpot below setpoint | ❌ per-driver, not per-coil | 🔴 out |
| ENABLE / LD STATUS / CDRH delay | ❌ | 🔴 out |
| The J5–J2 ground fault | ❌ | 🔴 out — a separate problem entirely |

The whole-list reasoning above was written before the decisive observation arrived. It is
kept because the *elimination* half of it still holds: anything that does not differ between
coils cannot be the answer. But the ranking in the right-hand column comes from the next
section, and it inverts the original order.

### What actually happens, and it settles it — 2026-12-27

Two facts from the bench, and the second one ends the investigation:

1. **Every coil got the same command**: a −1 V → +1 V sweep on MOD INPUT. The bias coil was
   not tested differently. *(An earlier revision of this document claimed the comparison was
   uncontrolled. That was wrong and is withdrawn.)*
2. **Connecting the coil to `LDA` alone is enough.** The instant it lands, the driver loses
   authority and **the bench supply drops out of constant-voltage into constant-current
   mode.**

> A supply in CC mode is not a subtle symptom. It means the load is demanding more current
> than the limit allows. In normal operation the LDxCHA is the only thing metering current,
> so the supply should sit comfortably in CV. CC means something is drawing current that the
> driver is not metering.

**And `LDA` *is* `V+`.** Connecting the coil to `LDA` connects one end of the winding straight
to the rail. For current to flow at all, the *other* end must have a path back to `GND` — and
`LDC` is not providing it, because the driver has lost authority and, if `LDC` was not even
connected yet, is not in the circuit at all. So:

```
V+ ──┬── J1:3 ────────────────────────────── bench supply (+)
     └── J1:2 LDA ──[ coil ]──▶ ??? ──▶ GND ── bench supply (−)
                                 │
                                 └── the pass element and the current sense
                                     are nowhere in this loop
```

**There is an unintended conductive path from the far end of this winding to ground.** That
single fact explains every reported detail at once: it appears the instant the coil is
connected, it is immune to swapping drivers, it affects only this coil, and it puts the supply
into CC.

Two candidates for what that path is, both external to the driver:

- **A short to earthed metal** — the winding, or its lead, touching the vacuum chamber, a
  mount, a shield or the enclosure. Circuit ground is bonded to the aluminium case, so ground
  is physically right there. This is candidate 6 below.
- **A shared return bus** — the far end tied to a common return that other coils or drivers
  also use, which reaches ground through them. This is candidate 5 below.

**This also contradicts the compliance-saturation story and demotes it.** That hypothesis
required a *high* resistance, which would draw a *small* current; the supply going into CC
requires a *low*-resistance path. The two cannot both be true, and CC mode is the harder
evidence. Compliance saturation remains worth checking once R is known, but it is no longer
the leading suspect.

### Two numbers that are already on the bench

**Read the supply's own display while it is in CC.** In current limit the supply holds I at
the limit and drops V to whatever the load demands, so:

> R_path = V_displayed / I_limit

That is a direct measurement of the fault path, available right now, with no extra
instrument. A few ohms means a hard short; tens of ohms means a leakage path.

**Then, unpowered, with the coil disconnected from the driver entirely:**

| Measure | Expect | If not |
|---|---|---|
| each coil lead → chamber / mount / enclosure | **open, >10 MΩ** | candidate 6, found |
| lead → lead | the winding's R, tens of Ω for a bias coil | near 0 Ω = shorted turns |
| each coil lead → the other coils' leads | **open** | candidate 5, found |

⚠️ **Do not leave the supply sitting in CC while you investigate.** If the return path runs
through the vacuum chamber or a mount, that is unmetered current flowing through the
apparatus, bypassing every protection in this project.


### The one thing that decides between a dead coil and a bandwidth limit

The bench note reads *"the inductance is probably too high and won't respond."* Whether that
is right depends entirely on **what was commanded**:

- **A DC setpoint that cannot be reached** → inductance is irrelevant (at DC an inductor is a
  short). Look at R.
- **A modulated command the current cannot follow** → inductance is the right answer, this is
  an ordinary bandwidth limit, and the coil is fine. With ΔV = 10 V of headroom a 50 mH
  winding slews at 200 A/s, so 0.2 A takes 1 ms — invisible against a kHz-rate modulation
  while DC still works perfectly.

These two produce the same complaint and need opposite responses, so **record which test was
actually run.** The 2026-12-23 session used "expt ctrl on (1 V mod input)" for the coils that
worked; what the bias coil was given is not recorded.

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

**The datasheet describes this in the bench's own words** (p. 11):

> "As the current increases, the voltage drop may increase to the point that it reaches the
> Compliance Voltage limit of the current source. Once that occurs, **the current source is
> no longer able to increase the current driven to the load even if you increase the
> setpoint.**"

### 2. The LIM trimpot set below the setpoint

The LD10CHA clamps its output at the LIM setting. If LIM sits below what you are
commanding, the driver holds the limit and **ignores MOD INPUT entirely** — a literal
override. The bench plan sets LIM to 3.0 A in Step 1; if that was done with a different
coil in mind, or the pot was moved, this is a 10-second explanation.

Datasheet, same page: "If the setpoint is greater than the limit, the LDxCHA will **hold the
output current at or slightly below the limit**."

**Check:** read **I LIM MON × 4 A/V** (`J2:4`, referenced to `J2:6`). Compare with the
setpoint.

### 2b. The output is not actually enabled, or you are not waiting for it

Three things from the datasheet that look like "no response" and are not:

- **`LD STATUS` (J2:5) is a direct readout:** +5 V when output current is enabled, 0 V when
  disabled. Measure it against `J2:6`. There is also an **on-board ENABLE LED** — just look
  at it. This is the cheapest check in the whole document.
- **`ENABLE` (J2:3) must be held below 0.3 V**, and an internal 10 kΩ pull-up holds it high
  if it floats. A marginal connection or a shifted ground reference disables the output.
- **Output switches on only after a 2-second CDRH delay** from the enable signal, then
  **slow-starts to setpoint over 20 ms**.

These apply to every coil equally, so they do not explain why *this* coil is singled out —
but they are 30 seconds of ruling-out before anything harder.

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

### 6. A short from the LDC side to earthed metal — promoted 2026-12-27

Previously filed as "part of the current bypasses the coil". Given the topology above, that
was far too mild: a short from the **LDC side** to the chamber, a mount, a shield or the
enclosure itself takes the regulated node to ground and the driver loses authority
**completely**, not partially. It is also the candidate that best fits every reported
detail — it appears the instant the coil is connected, it is immune to swapping drivers, and
it would single out whichever coil is physically closest to earthed metal.

**Check (1 minute, unpowered, coil disconnected from the driver):** DMM from **each** coil
lead to the chamber, to the coil former's mount, and to the driver enclosure. **Expect open,
>10 MΩ.** Anything finite is the answer.

### 7. The output clamp conducting in normal operation — new 2026-12-27, clamp confirmed fitted 2026-12-29

The enclosure photograph shows **two axial devices with heavy tinned leads soldered in free
air between the `J1` output screws and the panel feedthroughs** — consistent with a series
diode + TVS pair already fitted.

> ✅ **Confirmed on the bench 2026-12-29: the clamp is fitted, on every channel.** Two other
> notes in this repo asserted the opposite and have been corrected. What is still worth
> reading off the terminal block is **whether `D1` is in series with the TVS or whether the
> TVS is bare** — a DMM diode test across J1:1–J1:2 answers it in 30 seconds (open both ways
> = the series pair). That distinction decides a separate question about the 346 kHz line;
> see [monitor-noise.md](monitor-noise.md).

With a clamp across `LDA`–`LDC` there is a failure mode nobody had considered.

In normal operation the voltage the clamp sees is just the coil's own drop:

> V(LDA) − V(LDC) = I · R_coil

The design in this repo sizes the TVS at a **1.5KE10A, 8.55 V standoff**, chosen for the MOT
coils. For a high-resistance bias coil that threshold arrives at a very low current:

| R_coil | Current at which I·R reaches 8.55 V |
|---|---|
| 4.8 Ω (rectangular MOT coil, hot) | 1.8 A |
| 12 Ω | 0.71 A |
| **20 Ω** | **0.43 A** |
| **40 Ω** | **0.21 A** |

Past that point the clamp conducts in steady state and shunts current around the winding.
The loop still regulates the *total* through the sense element, so I MON looks plausible
while the field does not grow — and because a TVS is a steep nonlinearity, almost all of any
further command goes into the clamp. **The command stops doing anything**, which is the
reported symptom, and it would hit the highest-resistance coil first, which is why only this
one looks broken.

It also survives "swapping drivers does not help", *provided the clamp lives in the box
harness rather than on the driver module* — both boxes were presumably built the same way.

**Check:** command a current and put a DMM **across the coil**. If the voltage pins at
roughly 8.5–10 V no matter what you command, the clamp is conducting. Decisive version: lift
one clamp lead and retry.

> If this turns out to be it, the fix is **not** to remove protection. It is to size the
> standoff above the coil's worst-case normal drop, which for a 20 Ω coil at 0.5 A means a
> part rated well above 10 V. See
> [reference/clamp-sizing-and-imon.md](../reference/clamp-sizing-and-imon.md) — the sizing
> there assumes a low-resistance MOT coil and does **not** transfer to a bias coil.

---

## Triage — 15 minutes, in this order

Unpowered first, then powered. Nothing here needs a scope.

| # | Do | Settles |
|---|---|---|
| 0 | **While the supply is in CC, read its voltage display.** R_path = V / I_limit — a direct measurement of the fault path, no extra instrument needed. Then switch off | sizes the short |
| 1 | **DMM each coil lead → chamber / mount / enclosure.** Expect **open, >10 MΩ** | **6 — do this first** |
| 1b | **DMM each coil lead → every other coil's leads.** Expect **open** | **5** |
| 2 | **DMM the coil**, lead to lead: R and continuity. Near 0 Ω = shorted turns | 3, shorted turns |
| 3 | **Look at the ENABLE LED**, or read `LD STATUS` (J2:5 vs J2:6): +5 V = enabled | 2b |
| 4 | **Compute I_max = (V+ − 2)/R** and compare with what you are commanding | **1** |
| 5 | **Read I LIM MON × 4 A/V** and compare with the setpoint | 2 |
| 6 | **Continuity between the two drivers' output terminals**, everything unplugged | 5 |
| 7 | **Command a current, DMM across the coil.** Pinned at ~8.5–10 V regardless of command = clamp conducting | **7** |
| 8 | **Command 0.1 A, DMM LDC to GND.** ≈ V+ − I·R = the loop is regulating; ≈ 0 = saturated | 1, 3, 5 |
| 9 | Only if all of the above are clean: **scope LDC differentially** for oscillation | 4 |

**Steps 1 and 1b alone will probably end this** — one resistance and one insulation reading.
The project has now gone two bench sessions without either, and no coil resistance or
inductance has ever been measured. That, not the inductance theory, is what is blocking the
diagnosis.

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
