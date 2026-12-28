# Final characterisation — all four coils

**Three results.** The 58 kHz is gone everywhere. One driver is oscillating. And the
measurement that actually matters for the qubit has not been made yet.

---

## 1. The 58 kHz ground loop is gone — all four coils, all four drivers

Amplitude at 57.5 kHz ÷ each trace's own broadband noise floor. A real line stands above 1.0.

| | SET MON | I MON |
|---|---|---|
| 3D MOT bottom | 0.7× | 0.6× |
| 3D MOT top | 0.3× | 0.5× |
| Along cell shim | 0.2× | 0.5× |
| Small bias coil | 0.5× | 1.1× |
| **12/23, before the ground fix** | **4.2×** | — |

On 12/23 all six traces locked to 57.5 kHz within 0.9 %. Nothing is left anywhere. **Closed.**

Also closed: the bias shim coil. Scratched enamel on the magnet wire — a winding fault, not
inductance and not the driver.

---

## 2. Error amplitude

⚠️ **Both scopes ran 100 mV/div, so the step size is 4.0 mV = 16 mA per code at 4 A/V.**
Six of the eight traces are only 1.0–1.5 steps of noise over 5–9 distinct levels. **Those
are upper bounds, not measurements.**

| Coil | Driver | I MON pk-pk | I MON rms | → current | |
|---|---|---|---|---|---|
| 3D MOT bottom | LD5CHA 1 | 20 mV | 4.58 mV | 9.2 mA | at the floor |
| 3D MOT top | LD10CHA 2 | 20 mV | 4.46 mV | 17.9 mA | at the floor |
| Along cell shim | LD10CHA 1 | 24 mV | 5.21 mV | 20.9 mA | at the floor |
| **Small bias coil** | **LD5CHA 2** | **104 mV** | **33.80 mV** | **67.6 mA** | **10× worse** |

*(LD5CHA monitors are 2 A/V, LD10CHA monitors are 4 A/V — don't mix them up.)*

**DC setpoint:** all four within the datasheet's ±0.64 % of full-scale monitor tolerance
(±32 mA on an LD5CHA, ±64 mA on an LD10CHA). Nothing is demonstrably mis-regulating — but
note that tolerance is on *full scale*, so I MON cannot do better than ~5 % at a 1.2 A
setpoint. For better you need an external calibrated sense.

---

## 3. 🔴 LD5CHA 2 is oscillating at 346 kHz

**99.3 % of that channel's entire noise power is one line and its harmonics.**

| | 345.8 kHz | ÷ floor |
|---|---|---|
| **Small bias coil I MON** | **44.10 mV** | **322×** |
| Small bias coil SET MON | 4.77 mV | 9.5× |
| every other trace, both scopes | ≤ 0.34 mV | 0.3–1.3× |

Clean harmonic comb at 346 / 692 / 1037 / 1383 / 1729 kHz → a periodic limit cycle, not
broadband noise.

**It is the driver, not the environment:**

- Nothing else on either scope sees it — not the supply, not mains, not a shared clock.
- I MON is **9× bigger than SET MON** here. That is the *opposite* of the old ground-loop
  signature, where SET MON led. Ground disturbances lift both monitors together; a problem
  inside the current-regulation loop shows on the sense path first.
- Both LD5CHAs had their MOSFET replaced. LD5CHA 1 is quiet, so the repair isn't
  automatically fatal — but a swapped pass device changes the loop gain and phase the
  compensation was designed around, and that is the first thing to suspect.

### But it is not real current in the coil

I MON says 88 mA peak at 346 kHz. To push that through an inductor you need V = I·ωL, and
the biggest voltage in the circuit is the 12 V rail:

| coil inductance | impedance at 346 kHz | max possible ripple |
|---|---|---|
| 0.38 mH (smallest coil we have) | 826 Ω | 14.5 mA |
| 3.8 mH | 8.3 kΩ | 1.4 mA |
| 5.8 mH | 12.6 kΩ | 0.95 mA |

Even against the *smallest* inductance in the lab the ceiling is 6× below what I MON
reports. **The real number is about 1 mA.** The oscillation circulates through the
winding's parasitic capacitance, bypassing the inductance, so it makes almost no field.

Still fix it — an uncompensated loop dissipates real power and drifts with temperature.

---

## 4. What this means for a Cs qubit

For a **coherent tone** at frequency *f*, the phase a qubit picks up over a free evolution
of **any** length is bounded by

> **φ = 2 δν / f**

The bound doesn't grow with evolution time. That is why fast noise is harmless and slow
noise is not.

⚠️ **dB/dI has never been measured for any of these coils** — scale the numbers below
linearly once it is.

Taking δI = 1 mA at 346 kHz (the inductive ceiling) and 50 G/A:

| transition | sensitivity | δν | **φ** | |
|---|---|---|---|---|
| **clock \|3,0⟩→\|4,0⟩** @ 1 G | 855 Hz/G | 43 Hz | **2.5e−4 rad** | ✅ safe by orders of magnitude |
| **magnetically sensitive** (g_F=¼) | 350 kHz/G | 17.5 kHz | **1.0e−1 rad** | ⚠️ ~0.5 % contrast loss |

The clock pair is untouchable here — second-order Zeeman is ~400× weaker, and 346 kHz costs
another 1e−5 in the phase integral. A first-order-sensitive transition is a different story:
0.02–0.1 rad realistically, up to ~1.5 rad on pessimistic assumptions. **That is the one
place this oscillation can reach the physics.** Argument for running on the clock pair — or
fixing LD5CHA 2.

---

## 5. ⚠️ The band that matters is the one we have never measured

**The record is 240 µs long. Its lowest resolvable frequency is 4.2 kHz.** Mains, thermal
drift, 1/f, shot-to-shot setpoint wander — all invisible. And φ = 2δν/f means **that is
exactly where a given current error hurts most.**

What δI would actually be allowed, for φ < 0.01 rad at 50 G/A:

| frequency | clock @ 1 G | magnetically sensitive |
|---|---|---|
| **60 Hz** | **7.0 µA** | **17 nA** |
| 1 kHz | 117 µA | 0.29 µA |
| 346 kHz | 40 mA | 99 µA |

**This capture has a step size of 8–16 mA.** It is three to six orders of magnitude away
from answering the question. That is not a flaw in the capture — it was taken to hunt a
58 kHz line and it settled that. But the qubit-relevant measurement is still outstanding.

---

## Next

1. **Fix LD5CHA 2** — the only genuinely broken thing here. Compare against LD5CHA 1, which
   had the same repair and is quiet.
2. **Measure DC–1 kHz.** Highest-value measurement left in the project; nothing in three
   sessions has touched it. Want ~1 µA resolution over a 1–10 s record.
3. **Measure dB/dI for every coil.** Every qubit number above is parametrised by it. One
   afternoon with a Hall probe.
4. **Re-capture the three quiet coils at a finer V/div** — right now we only have upper
   bounds on them.
