# 2026-12-28 — does bonding PE at J1:4 only quieten the monitors?

Source: Notion page
[*12.23 -28.26 | LD driver tests continued*](https://judicious-cough-721.notion.site/12-23-28-26-LD-driver-tests-continued-43fe51947328802b8855cea6d14452c9),
12.28.26 section. CSVs copied here because Notion attachment URLs are signed and expire.

**The change.** LD10CHA 2 was rewired so protective earth touches circuit ground at exactly
one point — **J1:4, the GND next to V+** — the only pin the datasheet designates for high
current return. **LD10CHA 1 was left unchanged as the control.**

**Headline:** LD10CHA 2 is **2.6× quieter overall**, and **5.5× quieter on I MON**. The
common-mode signature is gone from it. But the experiment has a confound that has to be
closed before the result can be trusted — see *Confounds*.

![comparison](figures/grounding-fix-comparison.png)

Source: [compare_drivers.py](compare_drivers.py) · [outputs/comparison.txt](outputs/comparison.txt)

---

## ⚠️ Channel mapping — corrected from the data

The bench note gives scope `10.0.0.23` as CH3 = I MON, CH4 = SET MON. **The data says the
opposite**, and the evidence is unambiguous: on a unipolar current sink, I MON physically
cannot report negative current, so it clamps at 0 V while SET MON follows the command below
zero.

| | low state | high state | therefore |
|---|---|---|---|
| LD10CHA 1 CH1 | **−0.180 V** | +0.297 V | **SET MON** |
| LD10CHA 1 CH2 | **+0.003 V** | +0.308 V | **I MON** (clamped) |
| LD10CHA 2 CH3 | **−0.180 V** | +0.292 V | **SET MON** |
| LD10CHA 2 CH4 | **+0.000 V** | +0.304 V | **I MON** (clamped) |

LD10CHA 1 matches the note. **LD10CHA 2 is reversed in the note.** Everything below uses the
mapping read off the data.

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

**The common-mode term is gone from LD10CHA 2.** A disturbance on the shared ground node
appears on every monitor at once, which drives the SET↔I correlation up. LD10CHA 1 still
carries r = +0.24; LD10CHA 2 is r = +0.02, i.e. the two monitors no longer share a
disturbance. That is the mechanism the fix was aimed at, and it is the result you want.

**What is left on LD10CHA 2 is on the command side, not the ground.** Note the ratio flip:
on the control, I MON is the *worse* channel (0.76); on the fixed unit, SET MON is **2.4×
worse** than I MON. SET MON is a buffered copy of the setpoint and carries no load current,
so a residual that is larger there than on I MON points at the **MOD INPUT path**, not the
return path. It is also self-consistent: the coil is a 1.4 kΩ low-pass at 58 kHz, so HF
pickup on the command genuinely moves the setpoint but is filtered out of the real current —
SET MON sees it, I MON does not. JP1 had to be removed for external modulation, and the
datasheet says that is the noisier configuration.

**It is still broadband and still aliased.** 83–86 % of LD10CHA 2's residual power sits in
50–100 Hz, peaking hard against Nyquist (99.6–100 Hz). That is fold-down from above 100 Hz.
Mains (55–65 Hz) is 6.8–11.9 % — present, not dominant.

## ⚠️ Confounds — do not call this closed yet

1. **Different scopes.** LD10CHA 1 on `10.0.0.21`, LD10CHA 2 on `10.0.0.23`. The scope's
   earth reference is *part of the proposed noise mechanism*, so driver-under-test is
   confounded with instrument. **This is the one that matters.**
2. **Different coils**, as the bench note itself records.
3. **One capture each**, no repeats, no error bars.
4. **This record cannot see 58 kHz.** fs = 200 Hz, Nyquist 100 Hz; the 2026-12-23 spike
   train is 580× over Nyquist. Nothing here confirms or refutes it — only its aliased
   contribution to the scatter.

## Next

1. **Swap the scopes between the two drivers and repeat.** 5 minutes. If LD10CHA 2 is still
   quieter, the fix is real; if the advantage follows the scope, the scope was the
   measurement. Nothing else should be concluded until this is done.
2. **Re-capture both at the 2026-12-23 timebase** (20 µs/div, ≥5 MS/s) to find out whether
   58 kHz survives on the control and whether it is gone on the fixed unit.
3. If 1 and 2 hold up, apply the same PE change to LD10CHA 1 and confirm it reproduces.
4. Then attack the command path: twisted + shielded MOD INPUT, shield grounded at the driver
   end only.

Background: [docs/analysis/monitor-noise.md](../../docs/analysis/monitor-noise.md) ·
[docs/reference/board-layout.md](../../docs/reference/board-layout.md) ·
previous session: [2026-12-23](../2026-12-23-driver-noise/)
