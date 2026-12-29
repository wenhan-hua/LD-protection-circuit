# 2026-12-28 — grounding fix, then a clean 5 V supply

Source: Notion page
[*12.23 -28.26 | LD driver tests continued*](https://judicious-cough-721.notion.site/12-23-28-26-LD-driver-tests-continued-43fe51947328802b8855cea6d14452c9),
12.28.26 section. CSVs copied here because Notion attachment URLs are signed and expire.

**Two changes, measured one at a time.**

| case | unit | PE (earth) bonded to | 5 V source |
|---|---|---|---|
| **1** | LD10CHA 1 | J5 GND *(original)* | wall adapter |
| **2** | LD10CHA 2 | **J1:4 only** | wall adapter |
| **3** | LD10CHA 2 | **J1:4 only** | **clean supply** |

J1:4 is the only pin the datasheet designates for high current return. LD10CHA 1 was left
untouched as the control.

**Headline:** **7.0× quieter on I MON**, 3.8× overall, and the common-mode signature is gone.
**The grounding change did most of it** (5.5× on I MON); the clean 5 V added a further 1.4×.
Two things stop this being closed: a scope confound, and a swap control that did not run —
both below.

![three-case comparison](figures/three-case-comparison.png)

A paste-ready version for the lab notebook:
[notion-three-case-comparison.md](notion-three-case-comparison.md).

---

## The 20 µs/div captures — the 58 kHz is gone

Everything above is at fs = 200 Hz and cannot see 58 kHz. A second pair of captures was
taken at the **2026-12-23 timebase** (1200 pts, 200 ns, 239.8 µs, 5 MS/s), both units on
the revised ground, one on the adapter and one on the clean 5 V. These *are* comparable to
12/23.

![58 kHz gone](figures/zoomed-58khz-gone.png)

Source: [analyze_zoomed.py](analyze_zoomed.py) ·
[outputs/zoomed-analysis.txt](outputs/zoomed-analysis.txt) ·
paste-ready: [notion-zoomed-58khz.md](notion-zoomed-58khz.md)

**Amplitude at 57.5 kHz ÷ each trace's own broadband floor** (a real line stands above 1.0):

| trace | A @ 57.5 kHz | ÷ floor | |
|---|---|---|---|
| **12/23 SET MON** | **1.121 mV** | **4.2×** | **line present** |
| adapter SET MON | 0.099 mV | 1.0× | **gone** |
| adapter I MON | 0.091 mV | 0.8× | **gone** |
| clean SET MON | 0.040 mV | 0.7× | **gone** |
| clean I MON | 0.039 mV | 0.6× | **gone** |

**It was the grounding, not the supply.** The 58 kHz is already absent on the unit that
still has the adapter fitted.

| | pk-pk | rms |
|---|---|---|
| SET MON | 92 → 26 → **14 mV** | 12.27 → 4.42 → **2.19 mV** (**5.6×**) |
| I MON | 40 → 24 → **16 mV** | 6.26 → 4.35 → **4.48 mV** (1.4×) |

**Adapter vs clean 5 V, ground held fixed:** SET MON improves 2.0× in rms; **I MON's rms
does not improve at all** (4.35 → 4.48 mV). I MON is now dominated by a narrow line —
**100 kHz** on the adapter unit, **~156 kHz** on the clean-5V unit, 46× above its floor —
which SET MON does not carry. Different frequency per unit, so it is not a shared external
clock like the 58 kHz was, and 12/23's I MON already showed it at 166.7 kHz: **it predates
both fixes** and was buried under the 58 kHz. That is why a cleaner supply does nothing
for it.

> ⚠️ **Resolution.** These files quantise at **2.0 mV**. The clean-5V SET MON is **1.1 LSB
> rms over 8 distinct levels** — bounded by the measurement, not measured. Read it as
> **"≤ 2 mV"**. Re-capture at a smaller V/div.
>
> ⚠️ **Aliasing.** Screen record decimated from 250–500 MS/s, so >2.5 MHz folds down. The
> "156 kHz" may be a fold-down of something faster. Confirm with deep memory.

Source: [compare_drivers.py](compare_drivers.py) · [outputs/comparison.txt](outputs/comparison.txt)

---

## ⚠️ Channel mapping — corrected from the data

The bench note gives scope `10.0.0.23` as CH3 = I MON, CH4 = SET MON. **The data says the
opposite**, and the evidence is unambiguous: on a unipolar current sink, I MON physically
cannot report negative current, so it clamps at 0 V while SET MON follows the command below
zero.

| | low state | high state | therefore |
|---|---|---|---|
| case 1 CH1 | **−0.180 V** | +0.297 V | **SET MON** |
| case 1 CH2 | **+0.003 V** | +0.308 V | **I MON** (clamped) |
| case 2 CH3 | **−0.180 V** | +0.292 V | **SET MON** |
| case 2 CH4 | **+0.000 V** | +0.304 V | **I MON** (clamped) |
| case 3 CH3 | **−0.181 V** | +0.290 V | **SET MON** |
| case 3 CH4 | **+0.000 V** | +0.308 V | **I MON** (clamped) |

Two corrections fall out of this:

1. For case 2 the bench note gives CH3 = I MON, CH4 = SET MON. **It is reversed.**
2. The note says SET MON and I MON were **swapped between case 2 and case 3**, and reads
   "CH3 is still noisy" as evidence of a bad BNC cable. **CH3 is SET MON in both runs**, so
   the swap never took effect and the observation reduces to "SET MON is still the noisier
   signal". **Nothing here implicates a cable**, and the swap control still needs running.

## The numbers

Residual after removing the square wave (Savitzky–Golay, 41 pts).

| | LD10CHA 1 (control) | LD10CHA 2 (PE at J1:4) | better by |
|---|---|---|---|
| SET MON rms | 57.99 mV | 34.03 mV | **1.70×** |
| SET MON pk-pk | 218.5 mV | 158.1 mV | 1.38× |
| **I MON rms** | **76.20 mV** | **13.92 mV** | **5.47×** |
| I MON pk-pk | 298.1 mV | 78.7 mV | 3.79× |
| **Combined rms** | **95.75 mV** | **36.76 mV** | **2.60×** |
| I MON as apparent current | 305 mA | 56 mA | |
| **SET MON ↔ I MON zero-lag r** | **+0.24** | **+0.02** | |
| SET/I noise ratio | 0.76 | 2.44 | |

## Reading

**The grounding change did most of the work, and the clean 5 V is a real but secondary
gain.** 5.47× against 1.28× on I MON.

**The common-mode term is gone and stays gone.** A disturbance on the shared ground node
appears on every monitor at once, which drives the SET↔I correlation up. Case 1 carries
r = +0.24; cases 2 and 3 are +0.02 and +0.09. That is the mechanism the fix was aimed at.

**What is left is on the command side, not the ground.** Note the ratio flip: on the
control, I MON is the *worse* channel (0.76); after the fix, SET MON is **2.4× then 2.1×
worse** than I MON. SET MON is a buffered copy of the setpoint and carries no load current,
so a residual that is larger there than on I MON points at the **MOD INPUT path**, not the
return path. It is also self-consistent: the coil is a 1.4 kΩ low-pass at 58 kHz, so HF
pickup on the command genuinely moves the setpoint but is filtered out of the real current —
SET MON sees it, I MON does not. JP1 had to be removed for external modulation, and the
datasheet says that is the noisier configuration.

**It is still broadband and still aliased.** ~83 % of the residual power sits in 50–100 Hz
in every case, peaking hard against Nyquist (99–100 Hz). That is fold-down from above
100 Hz. Mains (55–65 Hz) falls 15.0 % → 6.8 % → 5.7 % on I MON across the three cases.

## ⚠️ Confounds — do not call this closed yet

1. **Different scopes.** Case 1 on `10.0.0.21`, cases 2 and 3 on `10.0.0.23`. The scope's
   earth reference is *part of the proposed noise mechanism*, so unit-under-test is
   confounded with instrument. **This is the one that matters** — but note it does *not*
   touch the 2 → 3 step, which is same unit, same scope, same cabling.
2. **Different coils**, as the bench note itself records.
3. **One capture each**, no repeats, no error bars.
4. **The SET/I swap control did not run** (see above), so the question it was meant to
   answer — does the noise follow the signal or the channel? — is still open.
4. **This record cannot see 58 kHz.** fs = 200 Hz, Nyquist 100 Hz; the 2026-12-23 spike
   train is 580× over Nyquist. Nothing here confirms or refutes it — only its aliased
   contribution to the scatter.

## Next

1. **Swap the scopes between the two units and repeat.** 5 minutes. If LD10CHA 2 is still
   quieter, the fix is real; if the advantage follows the scope, the scope was the
   measurement.
1b. **Actually run the SET/I MON swap** — move the two BNCs at the *driver* end and confirm
   from the clamp signature that they really changed places before reading anything into it.
2. **Re-capture both at the 2026-12-23 timebase** (20 µs/div, ≥5 MS/s) to find out whether
   58 kHz survives on the control and whether it is gone on the fixed unit.
3. If 1 and 2 hold up, apply the same PE change to LD10CHA 1 and confirm it reproduces.
4. Then attack the command path: twisted + shielded MOD INPUT, shield grounded at the driver
   end only.

Background: [docs/analysis/monitor-noise.md](../../docs/analysis/monitor-noise.md) ·
[docs/reference/board-layout.md](../../docs/reference/board-layout.md) ·
previous session: [2026-12-23](../2026-12-23-driver-noise/)
