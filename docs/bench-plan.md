> ✅ **RUN 2026-12-23 — partially. Steps 4 and 6 are done: the supply was the fault.**
> Replacing the 12 V / 3 A wall adapter with bench supplies fixed the 11 Hz distortion, so
> **H2 is confirmed**. **Step 2 — measure the coil resistance — was not run**, and two new
> problems appeared. The live plan is now **[bench-plan-2.md](bench-plan-2.md)**; the
> session record is [measurements/2026-12-23-driver-noise/](../measurements/2026-12-23-driver-noise/).
> Steps 3 and 7–9 below are still valid and are picked up as Part D of bench plan 2.

# Bench Plan — LD10CHA / MOT Coil Debug

**Date:** 2026-12-23 · **Est. time:** 2–3 hours · **Status:** partially run — see the banner

---

## Objective

Find out why the LD10CHA cannot hold a stable current into the rectangular MOT coil,
and why an 11 Hz sine modulation comes out distorted on its rising and falling edges.

We have three candidate causes. **Steps 2 and 4 below distinguish them in about 30 minutes.**
Everything after that is applying the fix the measurement points to.

| # | Hypothesis | Confirmed by |
|---|---|---|
| **H1** | Coil resistance too high → driver saturates, loses regulation | Step 2 + Step 3 |
| **H2** | 12 V / 3 A wall adapter sags under dynamic load | Step 4 |
| **H3** | Control-loop instability | Step 5, after H1 and H2 are excluded |

**Do not skip Step 2.** Every number in this plan depends on the coil's actual resistance,
which we have never measured. Our estimate (≈4.0 Ω cold, ≈4.8 Ω hot) is derived from
wire gauge and geometry only.

---

## ⚠️ Read before powering on

- **LDC is a live, floating node.** Never attach a single-ended scope probe to it — the
  ground clip will short the driver output to ground. **Use a differential or isolated probe,
  or a battery-powered handheld scope.**
- The LDxCHA case is isolated from electrical ground.
- **Set LIM before connecting a coil.** The LD10CHA can deliver 10 A. Into a 1 Ω load at
  18 V it would try for far more than you want.
- Observe ESD precautions when handling the driver.

---

## Equipment checklist

- [ ] Oscilloscope, ≥3 channels
- [ ] **Differential or isolated probe** (mandatory — see above)
- [ ] Digital multimeter
- [ ] Function generator (for MOD INPUT)
- [ ] **Bench power supply, 12–20 V, ≥5 A** (ideally linear) — to replace the wall adapter
- [ ] 2200 µF / ≥25 V low-ESR electrolytic + 0.1 µF film capacitor
- [ ] 1.5KE10A and 1.5KE6.8A TVS diodes, MUR460 or 1N5408 diode
- [ ] Clip leads, barrier terminal block, IR thermometer or thermocouple

---

## Transfer functions — LD10CHA

**These differ from the LD5CHA by a factor of 2. Use these, not any older note.**

| Pin | Function | LD10CHA |
|---|---|---|
| J2:1 | MOD INPUT (CC mode) | **2 A / V** |
| J3:2 | I MON (output current monitor) | **4 A / V** |
| — | I SET MON | 4 A / V |
| — | I LIM MON | 4 A / V |

Monitor accuracy is 0.64 % of full scale. MOD INPUT is damaged below −3 V or above +8 V.

Other verified LD10CHA limits: max output **10 A**; V+ range **5–30 V**; compliance
**always V+ − 2 V**; max internal dissipation **50 W no airflow / 70 W with 5.5 CFM**
(both at 25 °C); recommended heatsink **MULTI-HTSK-HI**; bandwidth 660 kHz.
**No maximum LDC voltage is published.**

---

## Step 0 — Record the starting configuration

Fill this in before changing anything.

| Item | Value |
|---|---|
| Driver model / serial | LD10CHA, S/N ____________ |
| Which coil is connected | ☐ rectangular 200×90  ☐ oval 80×40 |
| Coils wired in series or parallel? | ____________ |
| Supply in use | ____________ V / ____________ A |
| LIM trimpot setting (read I LIM MON × 4) | ____________ A |
| Heatsink fitted? | ☐ yes ☐ no — type: ____________ |
| TVS / D1 currently installed? | ☐ yes ☐ no |
| Scope CH1 / CH2 / CH3 connected to | ____________ |

---

## Step 1 — Set a safe current limit

1. With no coil connected, set the LIM trimpot so that **I LIM MON reads 0.75 V** (= 3.0 A).
2. Record the value: I LIM MON = __________ V → __________ A

---

## Step 2 — ⭐ Measure the coil resistance (the critical unknown)

No LCR meter needed. The driver itself is the measuring instrument.

1. Connect the rectangular coil.
2. Command a **low, steady 0.5 A** via MOD INPUT (0.25 V at 2 A/V). At this current the
   driver is certainly inside its regulation range.
3. Measure **LDC to GND** with the DMM (DC volts).
4. Compute:

   > **R_load = (V+ − LDC) / I**

5. Repeat at 1.0 A and 1.5 A. The three results should agree; if R climbs with current,
   that is self-heating and worth noting.

| I commanded | MOD IN (V) | V+ (V) | LDC (V) | **R = (V+−LDC)/I** |
|---|---|---|---|---|
| 0.5 A | 0.25 | | | |
| 1.0 A | 0.50 | | | |
| 1.5 A | 0.75 | | | |

**Repeat the whole step for the oval coil** — we expect ≈1.2 Ω there, and it should work fine.
Confirming that the oval coil behaves while the rectangular one does not is strong evidence.

| Coil | Measured R | Predicted R | Max current at 12 V = (12−2)/R |
|---|---|---|---|
| Rectangular 200×90, 22 AWG | | ≈4.0 Ω cold / 4.8 Ω hot | ≈2.1–2.5 A |
| Oval 80×40, 18 AWG | | ≈1.2 Ω cold / 1.4 Ω hot | ≈7.1 A |

### ✅ Decision point

> **If R_rect > 3.5 Ω → H1 is confirmed.** The driver cannot reach 2.5 A at V+ = 12 V.
> Go to **Step 7** (raise V+). You will still want Steps 3–5 to confirm the modulation
> problem is fixed, but you now know the root cause.

---

## Step 3 — Baseline at DC, no modulation

1. Ground the MOD INPUT (or install JP1) so only the SET trimpot drives the current.
2. Ramp the setpoint up slowly while watching **LDC on the DMM**.
3. Record the current at which LDC falls below 2 V — that is where regulation ends.

| Setpoint | I MON (V) | I actual (= ×4) | LDC (V) | In regulation? |
|---|---|---|---|---|
| 0.5 A | | | | |
| 1.0 A | | | | |
| 1.5 A | | | | |
| 2.0 A | | | | |
| 2.5 A | | | | |

> **LDC < 2 V at your working current = saturation.** The loop is open; the modulation
> input has no authority; I MON will read a flat value regardless of what you command.
> This alone explains "it cannot hold" and "the error is much larger than the input."

4. Leave it at the working current for 5 minutes and watch for drift:

| Time | I MON (V) | LDC (V) | Coil temp | Driver case temp |
|---|---|---|---|---|
| 0 min | | | | |
| 5 min | | | | |

> Copper is +0.39 %/K. If the coil heats, R rises, LDC falls, and the driver is pushed
> toward saturation. **This is a positive feedback loop** and it matches the reported
> "sudden jumps" in steady state.

---

## Step 4 — ⭐ The decisive test: scope V+ and current together

This is the single most informative measurement in the plan.

1. Set up three channels:
   - **CH1** → MOD INPUT (the command)
   - **CH2** → **V+ at the J1 LDA terminal** ← *the new one, this is the point of the test*
   - **CH3** → I MON
2. Use **AC coupling on CH2** at 100–200 mV/div so you can see small rail movement.
3. Apply the 11 Hz sine that produced the original fault. Reproduce the distortion.
4. Trigger on the distortion and capture all three channels.

### ✅ Decision point

| What CH2 (V+) shows | Conclusion | Go to |
|---|---|---|
| **V+ moves > 200 mV**, correlated with the edges | **H2 confirmed — supply** | Step 6 |
| **V+ flat (< 50 mV)** but current still distorted | Supply is innocent | Step 5 |
| V+ collapses periodically | Adapter in current limit / hiccup | Step 6, urgently |

**Why this works:** the adapter's regulation loop has finite bandwidth, and it cannot
sink current. On a falling current edge the rail bumps up; on a rising edge it sags.
Both are largest where di/dt is largest — i.e. **on the edges, not at the peaks** —
which matches the reported symptom exactly.

For contrast, the coil's own inductance can only contribute **L·di/dt ≈ 0.24 V** at 11 Hz
with 0.9 A amplitude and L ≈ 3.8 mH. That is far too small to explain the observed
distortion, so **inductance and bandwidth are already excluded** — do not spend time there.

---

## Step 5 — Zoom in on one edge

Regardless of the Step 4 outcome, capture this; it tells us the mechanism.

1. Set the timebase to **2 ms/div** (currently 100 ms/div — one whole cycle occupies less
   than one division, so the distortion shape is invisible).
2. Trigger on the rising edge, capture. Then the falling edge.
3. Note which of these the distortion looks like:

   - [ ] **Flat-topping / clipping** → hitting compliance or LIM
   - [ ] **Damped ringing** after the edge → loop stability (H3)
   - [ ] **A discrete step or notch** → something switching (adapter protection, clamp)
   - [ ] **Slew-rate limited ramp** → running out of voltage

Save the screenshots. **Also note whether the oval coil shows the same shape** — if it
does not, the problem is load-dependent.

---

## Step 6 — Fix the supply (cheapest first)

### 6a. Add bulk capacitance — 10 minutes, a few dollars

Mount directly across the **J1 LDA terminal and GND**, as close to the driver as possible:

> **2200 µF / ≥25 V low-ESR electrolytic, in parallel with 0.1 µF film**

⚠️ **Observe electrolytic polarity.** Reversed, it will vent.

This holds the rail up on the timescale the adapter's loop is too slow to cover. It is
standard practice and has no downside.

> **Note:** this is a capacitor on the **supply rail**. Do **not** put a capacitor across
> the coil — that forms an LC tank with the coil, presents a high impedance to the current
> source at resonance, and can drive the loop into oscillation.

Re-run Step 4. Record whether V+ movement and the distortion improved.

### 6b. Replace the wall adapter

The datasheet requires a supply rated for **1.1 × maximum drive current**, and recommends
"linear-regulated or low-noise switching" supplies. A 12 V / 3 A wall adapter is neither,
and 3 A only supports about **2.7 A** of output once the 150–250 mA of control electronics
is accounted for.

> **Swap in a bench supply: 12–18 V, ≥5 A, linear preferred.**

Re-run Step 4.

---

## Step 7 — Raise V+ for the rectangular coil

Required if Step 2 confirms R ≳ 3.5 Ω. Based on R_hot ≈ 4.8 Ω at 2.5 A:

| V+ | LDC at 2.5 A | Driver dissipation | % of 50 W | Verdict |
|---|---|---|---|---|
| 12 V | **0.0 V** | — | — | **saturated, cannot regulate** |
| 15 V | 3.0 V | 7.5 W | 15 % | workable |
| **18 V** | **6.0 V** | **15.0 W** | **30 %** | **recommended** |
| 20 V | 8.0 V | 20.0 W | 40 % | fine |

The LD10CHA has a 50 W budget, so there is plenty of thermal room — **the fan I previously
recommended was based on the LD5CHA's 25 W limit and is not needed.**

> ⚠️ **The coil itself is the thermal problem, not the driver.** At 2.5 A through ≈4.8 Ω
> the coil dissipates ≈30 W, and 22 AWG at 2.5 A is **7.7 A/mm²** — roughly twice what an
> uncooled winding should carry. Measure the coil temperature. Longer term, the right fix
> is **more turns at lower current** (same ampere-turns, and P = I²R so halving the current
> quarters the heat) or rewinding in thicker wire.

---

## Step 8 — Reinstall the protection clamp

Only after the supply voltage is final. Clamp threshold = V+ + V_br + V_f, and must stay
below the 28 V compliance figure.

| Final V+ | Use this TVS | Clamp fires at |
|---|---|---|
| 12 V | 1.5KE10A | 22.9 V |
| 15 V | 1.5KE10A | 25.9 V |
| **18 V** | **1.5KE6.8A** | **25.8 V** |
| 20 V | 1.5KE6.8A | 27.8 V (tight) |

⚠️ **At 18 V do not use the 1.5KE10A** — it would clamp at 28.9 V, above the limit.

Wiring: **D1 in series with the TVS, cathode to cathode**, across J1:2 (LDA) and J1:1 (LDC).
D1's anode goes to LDC. Use a **silicon** diode (MUR460 or 1N5408), never a Schottky.

Verify with a slow ramp first that the clamp does **not** conduct in normal operation:
I MON should track the commanded current exactly. If I MON collapses to zero while current
is still flowing, the clamp is firing and must be sized higher.

---

## Step 9 — Final verification

- [ ] Steady 2.5 A held for 10 minutes with no drift or jumps
- [ ] LDC ≥ 2 V with margin at the working current
- [ ] 11 Hz sine reproduces cleanly, I MON tracks MOD INPUT × 2
- [ ] Driver case temperature stable and acceptable
- [ ] Coil temperature stable and acceptable
- [ ] Clamp does not conduct during normal operation
- [ ] Measured values recorded in the tables above

---

## Data to bring back

1. Measured **R** for both coils (Step 2) — the single most valuable number
2. The **three-channel capture including V+** (Step 4)
3. The **zoomed edge** screenshots (Step 5)
4. Whether the oval coil shows the same fault
5. Coil and driver case temperatures at the working current

---

## Open questions we still cannot answer from the datasheet

- **There is no published maximum LDC voltage.** Every clamp level is a judgement call
  below the 28 V compliance figure.
- The datasheet says nothing about inductive loads, minimum load resistance, or loop
  compensation. If H3 (loop instability) survives Steps 2–6, **contact Wavelength support** —
  they will know whether the loop is conditionally stable into an inductive load.
