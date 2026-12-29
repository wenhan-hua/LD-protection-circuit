# 20 µs/div: the 58 kHz is gone

These captures are the same format as 12/23 — 1200 pts, 200 ns, 239.8 µs, 5 MS/s — so
unlike the 6 s slow scans they can **see 58 kHz**, and they are directly comparable to the
earlier session.

| | unit | ground | 5 V | scope |
|---|---|---|---|---|
| reference | 3D MOT bottom | **original** | adapter | — (12/23) |
| adapter | LD10CHA 1 | **revised** | adapter | 10.0.0.21 |
| clean | LD10CHA 2 | **revised** | **clean** | 10.0.0.23 |

## 1. The 58 kHz clock is gone

Amplitude at 57.5 kHz, divided by each trace's own broadband noise floor. A real line
stands above 1.0; at 1.0 there is nothing there.

| trace | A @ 57.5 kHz | ÷ floor | |
|---|---|---|---|
| **12/23 SET MON** | **1.121 mV** | **4.2×** | **line present** |
| 12/23 I MON | 0.164 mV | 1.2× | weak |
| adapter SET MON | 0.099 mV | **1.0×** | **gone** |
| adapter I MON | 0.091 mV | **0.8×** | **gone** |
| clean SET MON | 0.040 mV | **0.7×** | **gone** |
| clean I MON | 0.039 mV | **0.6×** | **gone** |

On 12/23 every trace locked to 57.5 kHz within 0.9 %. Now there is no line there on either
unit, with either supply.

> **It was the grounding, not the supply.** The 58 kHz is already absent on the unit that
> *still has the adapter fitted*. Replacing the 5 V did not remove it — moving PE to J1:4
> did.

## 2. Amplitudes

| | pk-pk | rms |
|---|---|---|
| SET MON | 92 → 26 → **14 mV** | 12.27 → 4.42 → **2.19 mV**  (**5.6×**) |
| I MON | 40 → 24 → **16 mV** | 6.26 → 4.35 → **4.48 mV**  (1.4×) |

## 3. Adapter vs clean 5 V, both with the revised ground

| | pk-pk | rms |
|---|---|---|
| SET MON | 26 → 14 mV (**1.9×**) | 4.42 → 2.19 mV (**2.0×**) |
| I MON | 24 → 16 mV (1.5×) | 4.35 → **4.48 mV** (**no change**) |

**The clean supply halves SET MON and does nothing for I MON's rms.** That is not a
contradiction — see below.

## 4. Why I MON did not improve: a different, faster line

Strongest line in each spectrum:

| trace | peak | amplitude | ÷ floor |
|---|---|---|---|
| adapter **SET MON** | 8.3 kHz | 0.54 mV | 5.3× |
| clean **SET MON** | 4.2 kHz | 0.36 mV | 6.7× |
| adapter **I MON** | **100.0 kHz** | 1.77 mV | 15× |
| clean **I MON** | **~156 kHz** | 3.19 mV | **46×** |
| *(12/23 I MON)* | *166.7 kHz* | *3.50 mV* | *25×* |

I MON on both units is dominated by a narrow line around 100–160 kHz that SET MON does not
carry. **It is at a different frequency on each unit**, so unlike the old 58 kHz it is not a
shared external clock — it tracks the unit or its coil. And 12/23's I MON already had it at
166.7 kHz, so **it predates both fixes**; it was simply buried under the 58 kHz before.

This is why the clean 5 V does not help I MON: I MON's noise is no longer supply noise.

## ⚠️ Two limits on every number above

**Quantisation.** These files have **2.0 mV steps** (12/23 had 4.0 mV). The clean-5V
SET MON is **1.1 LSB rms across only 8 distinct levels** — it is bounded by the
measurement, not measured. Read it as **"≤ 2 mV"**, not as 2.19 mV.
→ *Re-capture SET MON at a smaller V/div to find out what it actually is.*

**Aliasing.** This is the scope's screen record, decimated from 250–500 MS/s to 5 MS/s, so
anything above 2.5 MHz folds down. The "156 kHz" may be a fold-down of something much
faster. → *Confirm with a deep-memory capture before chasing it.*

**Confounds.** Different units, different coils, different scopes. The adapter-vs-clean
comparison is not a controlled A/B on one channel.

## Next

1. **Re-capture the clean-5V SET MON at finer V/div** — currently resolution-limited.
2. **Deep-memory single-shot** on I MON to check whether ~156 kHz is real or an alias, and
   to measure the edge rise time.
3. **Swap the scopes** between units — still the open confound.
4. Keep the clean 5 V. It is a genuine 2× on SET MON, which is the channel that reflects
   the command path.
