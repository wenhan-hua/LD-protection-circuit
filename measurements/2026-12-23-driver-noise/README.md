# 2026-12-23 — LD driver tests continued

Bench session that ran the [bench plan](../../docs/bench-plan.md). Source: Notion page
[*12.23.26 | LD driver tests continued*](https://judicious-cough-721.notion.site/12-23-26-LD-driver-tests-continued-43fe51947328802b8855cea6d14452c9),
transcribed here with its attachments, because Notion attachment URLs are signed and expire.

**Headline:** the 11 Hz distortion fault is **closed** — it was the supply.
Two new findings replaced it: a **58 kHz spike train on every monitor pin**, and a
**coil the driver cannot control at all**.

| | |
|---|---|
| Driver | Wavelength LD10CHA ×2 (top and bottom 3D MOT coils) |
| Supply | **bench supplies throughout**, replacing the 12 V / 3 A wall adapter |
| Command | experiment control, nominally "1 V" into MOD INPUT — **measured 0.62 V** |
| Scope | Rigol DS1104Z Plus (`DS1ZC287M00318`, `…00301`), 250–500 MSa/s |
| Loads tested | glass-cell axis shim · 3D MOT top · 3D MOT bottom · small bias coil |

---

## Transcript

> We now double checked all the connections and are using the bench power supplies to
> power everything instead of the DC adapter. The LD drivers appear to be working well.
> […] Here channel 3 corresponds to set point monitoring and channel 4 is the current
> monitoring.
>
> **DC Noise Test**
>
> *glass cell axis shim* — expt ctrl is off / expt ctrl on (1 V mod input)
> → `glass_axis_shim_CH2.csv`
>
> *3dmot top coil* — expt ctrl is off / expt ctrl on (1 V mod input)
> → `3dmot_top_coil_CH4.csv`
>
> *Small bias coil* — the inductance is probably too high and won't respond.
> The controller is not the problem.
>
> *3d MOT (try again)* — expt-ctrl 1 V. using bench power supply for control power for
> bottom coil (CH4). *(caption: offset = −300 mV for CH2,4 (I_MON). CH1,3 = SET_MON)*
> → `3dmot_bottom_CH2_top_CH4.csv`
>
> Measuring the expt ctrl signal directly (CH3) and we don't see this noise. Somehow the
> LD controller itself pollutes the SET_MON signal inside.

## What is in `data/`

| File | Channels | Load |
|---|---|---|
| `glass_axis_shim_CH2.csv` | CH2 = I MON, CH4 = unused (≈0) | glass-cell axis shim |
| `3dmot_top_coil_CH4.csv` | CH4 = I MON | 3D MOT top |
| `3dmot_bottom_CH2_top_CH4.csv` | CH1/CH3 = SET MON bottom/top, CH2/CH4 = I MON bottom/top | 3D MOT pair |

All three are the **screen record**: 1200 points per channel, dt = 200 ns, 239.8 µs
window, i.e. 5 MS/s decimated down from the 250–500 MS/s acquisition. **Anything above
2.5 MHz is aliased**; the lines at exactly 2.5 MHz in the spectra are that fold-over, not
signal. The 58 kHz result sits far below Nyquist and is unaffected.

`data/screenshots/` holds the eight scope captures from the page, numbered in page order:

| File | Shows |
|---|---|
| `01-drivers-working.png` | 4-channel square-wave modulation, clean flat tops and fast edges — the fault is gone |
| `02-ch3-set-ch4-imon.png` | the same, two channels, SET MON tracking I MON |
| `03-glassshim-exptoff.png` | shim, expt ctrl **off**, 1 µs/div — flat ⚠️ *see caveat below* |
| `04-glassshim-expton.png` | shim, expt ctrl **on**, 20 µs/div — **the spike train** |
| `05-3dmottop-exptoff.png` | MOT top, expt ctrl off, 20 µs/div — flat at 0 V |
| `06-3dmottop-expton.png` | MOT top, expt ctrl on — bursts at the same spacing |
| `07-3dmot-bottom-top.png` | both drivers, SET MON and I MON together |
| `08-exptctrl-direct-ch3.png` | **expt ctrl measured directly (CH3, magenta): dead flat** |

> ⚠️ **Caveat on screenshot 03.** It is at 1 µs/div, so the whole screen spans ~12 µs —
> *shorter than the 17 µs spike period*. A flat screen there is not evidence of absence.
> Screenshot 05, at 20 µs/div, is the real "expt ctrl off" reference and it **is** clean.

---

## Analysis

Three write-ups are formatted for pasting into the Notion page:
[`notion-writeup.md`](notion-writeup.md) (the session analysis — attach the three figures
from `figures/`), [`notion-update-setmon.md`](notion-update-setmon.md) (why SET MON is as
noisy as I MON), and [`notion-update-bias-coil.md`](notion-update-bias-coil.md) (why the
supply drops into CC when the bias coil touches LDA).

Reproduce with:

```sh
cd measurements/2026-12-23-driver-noise
../../.venv/bin/python analyze_noise.py
```

Raw numbers: [outputs/noise-analysis.txt](outputs/noise-analysis.txt).
Full reasoning and the fix list: **[docs/analysis/monitor-noise.md](../../docs/analysis/monitor-noise.md)**.

### 1. The noise is a 58 kHz switching clock

![spike train](figures/spike-train.png)

14 spikes in the 240 µs record, **16.89 ± 0.30 µs apart → 59.2 kHz, 1.8 % jitter**. Each
event is a <0.4 µs edge, +53 mV, followed by a −13 mV undershoot that recovers over
~10 µs — and between events the baseline ramps linearly. Fast edge, slow sawtooth
recovery, fixed kHz-scale rate: that is a switch-mode converter, not a control loop
hunting (which rings symmetrically about the setpoint).

### 2. One source, not one per coil or one per driver

![burst rate](figures/burst-rate.png)

| Trace | Rate | Autocorr | pk-pk | Apparent ΔI at 4 A/V |
|---|---|---|---|---|
| I MON, glass-cell shim | 58.8 kHz | 0.89 | 72 mV | 288 mA |
| I MON, 3D MOT top (solo) | 58.1 kHz | 0.86 | 44 mV | 176 mA |
| SET MON, bottom | 57.5 kHz | 0.86 | 92 mV | 368 mA |
| I MON, bottom | 57.5 kHz | 0.86 | 40 mV | 160 mA |
| SET MON, top | 57.5 kHz | 0.86 | 92 mV | 368 mA |
| I MON, top | 57.5 kHz | 0.85 | 32 mV | 128 mA |

**All six agree to 0.9 %** (57.5–58.8 kHz) across three different loads and two different
drivers. A load resonance would move with the coil. A per-driver loop oscillation would
move with the driver. Neither does, so the clock is upstream of both.

![spectrum](figures/spectrum.png)

The spectra show the matching harmonic comb — 58, 117, 175, 233, 292 kHz. The MOT coils
respond most strongly at the 3rd harmonic (≈165 kHz) rather than the fundamental; same
clock, different ringing response.

### 3. One event on all four pins, not four noise sources

SET MON and I MON have independent signal paths — SET MON follows only the SET trimpot and
MOD INPUT, I MON follows only the sense resistor — and both inputs measured clean. So how
can both be noisy? Cross-correlating the envelopes of the 4-channel capture:

| Pair | r at lag 0 |
|---|---|
| SET MON ↔ I MON, same driver | 0.93 / 0.95 |
| SET MON ↔ SET MON, **different drivers** | 0.97 |
| I MON ↔ I MON, **different drivers** | 0.92 |

**All six pairs r = 0.92–0.97, every one peaking at zero lag** (within one 200 ns sample).
One event, simultaneous on all four pins, across two separate drivers. Two independent
signal paths in two independent boxes cannot do that — so the disturbance enters through
what they share: the ground reference, the supply rails, and the measurement.

The amplitude ratio SET MON / I MON is **2.0× rms on the bottom driver and 2.1× on the
top** — the same fixed ratio reproduced on an independent driver. One disturbance, two
coupling factors; not two noise sources.

The board photos in [`data/photos/`](data/photos/) agree: **no inductor or transformer
anywhere on the LD10CHA**, so the linear driver has no 58 kHz of its own. A third photograph
added 2026-12-27 (`ld10cha-enclosure-wiring.jpg`) shows the driver as actually installed:
inside an aluminium enclosure, monitors on panel BNC bulkheads, and an external GND–GND
jumper between `J5` and `J2` — see [analysis/monitor-noise.md](../../docs/analysis/monitor-noise.md).

### 4. It is not coil current

At 58 kHz a 3.8 mH coil is **1.38 kΩ**. The largest voltage anywhere in the circuit is the
whole 12 V rail, so the coil current cannot ripple by more than

> 12 V / 1.38 kΩ = **8.7 mA peak-to-peak** → **2.2 mV** on I MON

The monitors report up to 368 mA — **42× more than the coil can physically carry.**

And the decisive point, which is the one the page already reached intuitively: **SET MON
carries the same disturbance as I MON, at more than twice the amplitude.** SET MON is a
buffered copy of the internal setpoint. It is not in the output current path at all, so
output-current noise *cannot* appear there. Meanwhile the external command (screenshot 08)
is flat. The disturbance therefore enters between the command input and the monitor
buffers.

**The field is quiet to within ~9 mA. This is a measurement-and-grounding problem on the
monitor pins, not a field-stability problem.** Fix list in
[docs/analysis/monitor-noise.md](../../docs/analysis/monitor-noise.md).

### 5. The coil that cannot be driven

Inductance is the wrong suspect — see
**[docs/analysis/undrivable-coil.md](../../docs/analysis/undrivable-coil.md)**. At DC an
inductor is a short, so L cannot stop the driver holding a steady current; it only sets how
fast the current may change. Even 100 mH reaches 1 A in 10 ms at 10 V. The candidates that
*do* produce "connect it and there is no control" are compliance saturation, the LIM
trimpot, an open winding, and a shared return between the two drivers. All four are
settled by one DMM reading and one LDC reading.

---

## Carried forward

| | |
|---|---|
| ✅ **Closed** | 11 Hz edge distortion, intermittent current jumps — **H2 (supply) confirmed**. Bench supplies fixed it |
| 🔴 **Open** | 58 kHz spike train on all monitor pins — source not yet located |
| 🔴 **Open** | one coil ("small bias coil") cannot be controlled at all |
| ⚠️ **Still unmeasured** | every coil R and L. Step 2 of the bench plan was not completed |
