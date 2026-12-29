# Monitor noise: two fixes, measured one at a time

Three configurations, same square-wave command on MOD INPUT, same 6 s / 200 Hz capture.

| case | unit | PE (earth) bonded to | 5 V source |
|---|---|---|---|
| **1** | LD10CHA 1 | J5 GND *(original)* | wall adapter |
| **2** | LD10CHA 2 | **J1:4 only** | wall adapter |
| **3** | LD10CHA 2 | **J1:4 only** | **clean supply** |

## Result

Noise = rms of what is left after removing the square wave.

| | SET MON | I MON | combined |
|---|---|---|---|
| case 1 | 58.0 mV | 76.2 mV | 95.8 mV |
| case 2 | 34.0 mV | 13.9 mV | 36.8 mV |
| **case 3** | **23.1 mV** | **10.9 mV** | **25.6 mV** |
| **total improvement** | **2.5×** | **7.0×** | **3.8×** |

On I MON that is **305 mA → 56 mA → 44 mA** of apparent current noise (×4 A/V).

## What each change bought on its own

| change | SET MON | I MON | combined |
|---|---|---|---|
| **grounding** (case 1 → 2) | 1.70× | **5.47×** | **2.60×** |
| **clean 5 V** (case 2 → 3) | 1.47× | 1.28× | 1.44× |

**The grounding change did most of the work.** Moving PE off J5 GND and onto J1:4 took
I MON from 76 mV to 14 mV. The clean 5 V supply then added a further ~1.4× on top — real,
worth keeping, but a second-order effect next to the grounding.

## The common-mode signature is gone, and stayed gone

SET MON ↔ I MON zero-lag correlation: **+0.24 → +0.02 → +0.09**

A disturbance on the shared ground node lands on *every* monitor pin at the same instant,
which is exactly what drives this number up. It collapsed when the grounding was fixed.
That is the mechanism we were targeting, and it is the strongest evidence the fix is real
rather than coincidental.

## ⚠️ The SET MON / I MON swap did not actually take effect

The note records that SET MON and I MON were swapped between case 2 and case 3, and that
CH3 being still noisy might mean a bad BNC cable.

The data disagrees. On a current sink, **I MON physically cannot report negative current** —
it clamps at 0 V, while SET MON follows the command below zero. That identifies the channels
with no ambiguity:

| | CH3 low state | CH4 low state |
|---|---|---|
| case 2 | **−0.180 V** → SET MON | +0.000 V → I MON |
| case 3 | **−0.181 V** → SET MON | +0.000 V → I MON |

**CH3 carried SET MON in both runs.** So "CH3 is still noisy" simply means "SET MON is still
the noisier signal" — which we already knew. **Nothing here implicates a bad BNC cable**, and
the swap control still needs to be run properly.

## What is left, and where it points

- **SET MON is still 2.1× noisier than I MON.** SET MON is a buffered copy of the setpoint
  and carries no load current, so a residual that is *larger* there cannot be coming from the
  return path. It points at the **command path — MOD INPUT**. Consistent with the coil being
  a 1.4 kΩ low-pass at 58 kHz: HF pickup on the command really does move the setpoint, but
  gets filtered out of the actual current, so SET MON sees it and I MON does not.
  → **Next fix: twisted + shielded MOD INPUT cable, shield grounded at the driver end only.**
- **Still broadband.** ~83 % of the remaining noise power sits in 50–100 Hz and peaks right
  at Nyquist, meaning content above 100 Hz is folding down.
- **Mains (55–65 Hz) is 5.7–11 %** — present, not dominant.

## Caveats

- **Case 1 used a different scope and a different coil** from cases 2 and 3. The scope's
  earth reference is part of the proposed mechanism, so **swap the scopes and repeat** before
  treating the 1 → 2 step as closed.
- One capture per configuration, no repeats.
- **These scans cannot see 58 kHz.** fs = 200 Hz, Nyquist = 100 Hz; the spike train is 580×
  above that. It is neither confirmed nor ruled out here — that needs a 20 µs/div capture.
