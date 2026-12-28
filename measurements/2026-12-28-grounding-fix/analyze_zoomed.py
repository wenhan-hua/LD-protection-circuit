"""2026-12-28, 20 us/div captures: is the 58 kHz still there, and does the 5 V matter?

Same instrument format as 2026-12-23 -- Rigol screen record, 1200 pts, dt = 200 ns,
239.8 us, 5 MS/s -- so these are DIRECTLY comparable to that session, unlike the 200 Hz
slow scans. Both units now carry the revised ground (PE on J1:4 only). The variable is
the 5 V source.

    LD10CHA 1   revised GND   adapter 5 V    scope 10.0.0.21   CH1 SET MON, CH2 I MON
    LD10CHA 2   revised GND   clean   5 V    scope 10.0.0.23   CH3 SET MON, CH4 I MON

Reference: 2026-12-23, 3D MOT bottom, before any grounding change.

    cd measurements/2026-12-28-grounding-fix
    ../../.venv/bin/python analyze_zoomed.py

Two limits that bound every number here
---------------------------------------
QUANTISATION. The scope exports 2.0 mV steps in these files (4.0 mV on 2026-12-23).
A trace whose rms is ~1 LSB is not really resolved. LD10CHA 2's SET MON is 1.1 LSB over
8 distinct levels, so treat it as "at or below 2 mV", not as "2.19 mV".

ALIASING. This is the screen record decimated from 250-500 MS/s, so anything above
2.5 MHz folds down. A line reported at 156 kHz may be a fold-down of something faster.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "2026-12-23-driver-noise", "data",
                   "3dmot_bottom_CH2_top_CH4.csv")
GAIN = 4.0
F58 = 57.5e3

CASES = [
    dict(key="ref", label="2026-12-23  before any fix",
         short="12-23 before", file=REF, set_ch="CH1", i_ch="CH2", color="#d6336c"),
    dict(key="adapter", label="2026-12-28  revised GND · adapter 5 V",
         short="adapter 5 V", file=os.path.join(HERE, "data", "LD10CHA1_zoomed_in_scan_data_adapter.csv"),
         set_ch="CH1", i_ch="CH2", color="#eb9234"),
    dict(key="clean", label="2026-12-28  revised GND · clean 5 V",
         short="clean 5 V", file=os.path.join(HERE, "data", "LD10CHA2_zoomed_in_scan_data_clean5V.csv"),
         set_ch="CH3", i_ch="CH4", color="#1baf7a"),
]

L = []
def say(s=""):
    print(s); L.append(s)

def spec(v, dt):
    n = len(v); w = np.hanning(n)
    return np.fft.rfftfreq(n, dt), np.abs(np.fft.rfft((v - v.mean()) * w)) / (w.sum() / 2)

for c in CASES:
    d = np.genfromtxt(c["file"], delimiter=",", names=True)
    c["d"] = {}
    for role, ch in (("SET MON", c["set_ch"]), ("I MON", c["i_ch"])):
        t, v = d["time_%s_s" % ch], d["%s_V" % ch]
        dt = np.median(np.diff(t))
        u = np.unique(np.round(v, 9)); lsb = np.min(np.diff(u))
        fr, A = spec(v, dt)
        band = (fr > 2e3) & (fr < 1e6)
        floor = np.median(A[band])
        i57 = int(np.argmin(np.abs(fr - F58)))
        a57 = A[i57 - 1:i57 + 2].max()
        pk = int(np.argmax(A[band]))
        c["d"][role] = dict(t=t, v=v, dt=dt, ch=ch, fr=fr, A=A, band=band,
                            lsb=lsb, nlev=len(u),
                            rms=(v - v.mean()).std(), ptp=np.ptp(v),
                            floor=floor, a57=a57, snr57=a57 / floor,
                            fpk=fr[band][pk], apk=A[band][pk], crest=A[band][pk] / floor)

say("=" * 84)
say("2026-12-28  20 us/div CAPTURES  —  5 MS/s, 239.8 us, same format as 2026-12-23".center(84))
say("=" * 84)
say()

say("-" * 84)
say("1.  IS THE 58 kHz STILL THERE?    spectral amplitude at 57.5 kHz vs the broadband floor")
say("-" * 84)
say(f"  {'trace':38s} {'A@57.5kHz':>11s} {'floor':>10s} {'ratio':>8s}   verdict")
for c in CASES:
    for role in ("SET MON", "I MON"):
        d = c["d"][role]
        v = "LINE PRESENT" if d["snr57"] > 3 else ("marginal" if d["snr57"] > 2 else "at the floor — GONE")
        say(f"  {c['short'] + '  ' + role:38s} {d['a57']*1e3:9.3f} mV {d['floor']*1e3:8.4f} mV "
            f"{d['snr57']:7.1f}x   {v}")
say()
say("  On 2026-12-23 the 57.5 kHz line stood 4.2x above the floor on SET MON and every")
say("  trace locked to the same rate within 0.9 %. In both 12-28 captures the amplitude")
say("  at 57.5 kHz is 0.6-1.0x the floor — i.e. there is no line there any more, on")
say("  either unit, with either supply.  **The 58 kHz clock is gone, and the grounding")
say("  change is what removed it: it is already absent with the adapter still fitted.**")
say()

say("-" * 84)
say("2.  HOW BIG IS THE NOISE NOW?")
say("-" * 84)
say(f"  {'trace':38s} {'pk-pk':>9s} {'rms':>9s} {'LSB':>7s} {'rms/LSB':>8s} {'levels':>7s}")
for c in CASES:
    for role in ("SET MON", "I MON"):
        d = c["d"][role]
        say(f"  {c['short'] + '  ' + role:38s} {d['ptp']*1e3:7.1f} mV {d['rms']*1e3:7.2f} mV "
            f"{d['lsb']*1e3:5.1f} mV {d['rms']/d['lsb']:7.1f} {d['nlev']:7d}")
say()
for role in ("SET MON", "I MON"):
    r, a, cl = (c["d"][role] for c in CASES)
    say(f"  {role}:  pk-pk {r['ptp']*1e3:.0f} -> {a['ptp']*1e3:.0f} -> {cl['ptp']*1e3:.0f} mV"
        f"   |   rms {r['rms']*1e3:.2f} -> {a['rms']*1e3:.2f} -> {cl['rms']*1e3:.2f} mV"
        f"   |   total {r['rms']/cl['rms']:.1f}x")
say()
say("  ⚠ LSB is 2.0 mV in both 12-28 files. LD10CHA 2's SET MON is 1.1 LSB rms over only")
say("    8 distinct levels, so its true noise is bounded by the measurement, not measured.")
say("    Read it as '≤ 2 mV'. To do better, drop the V/div and re-capture.")
say()

say("-" * 84)
say("3.  ADAPTER vs CLEAN 5 V   (both with the revised ground)")
say("-" * 84)
a, cl = CASES[1], CASES[2]
for role in ("SET MON", "I MON"):
    x, y = a["d"][role], cl["d"][role]
    say(f"  {role:9s} pk-pk {x['ptp']*1e3:5.1f} -> {y['ptp']*1e3:5.1f} mV ({x['ptp']/y['ptp']:.2f}x)"
        f"   rms {x['rms']*1e3:5.2f} -> {y['rms']*1e3:5.2f} mV ({x['rms']/y['rms']:.2f}x)")
say()
say("  SET MON improves ~2x. I MON's rms does NOT improve at all (4.35 -> 4.48 mV), even")
say("  though its pk-pk does. The reason is in section 4: I MON's noise is dominated by a")
say("  narrow line that the 5 V supply has nothing to do with.")
say()

say("-" * 84)
say("4.  WHAT DOMINATES NOW:  the strongest line in each spectrum")
say("-" * 84)
say(f"  {'trace':38s} {'peak':>10s} {'amplitude':>11s} {'vs floor':>9s}")
for c in CASES:
    for role in ("SET MON", "I MON"):
        d = c["d"][role]
        say(f"  {c['short'] + '  ' + role:38s} {d['fpk']/1e3:8.1f} kHz {d['apk']*1e3:9.2f} mV "
            f"{d['crest']:8.1f}x")
say()
say("  I MON on both units carries a strong narrow line — 100 kHz on the adapter unit,")
say("  ~156 kHz on the clean-5V unit, 46x above its own floor. SET MON carries nothing")
say("  comparable. Two different frequencies on two units means this is NOT a shared")
say("  clock like the old 58 kHz was; it tracks the unit or its coil. Note 2026-12-23's")
say("  I MON already showed 166.7 kHz at 3.50 mV, so this feature predates both fixes.")
say()
say("  ⚠ Could be an alias. These records are decimated to 5 MS/s from 250-500 MS/s, so")
say("    a line at 156 kHz may be a fold-down of something above 2.5 MHz. Confirm with a")
say("    deep-memory capture before chasing it.")

# ------------------------------------------------------------------- figure
BG, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e1"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
                     "axes.facecolor": BG, "figure.facecolor": BG})
def style(a, t, xl, yl):
    a.set_title(t, loc="left", fontsize=11, color=INK, fontweight="bold")
    a.set_xlabel(xl); a.set_ylabel(yl)
    a.grid(True, color=GRID, lw=0.8); a.set_axisbelow(True)
    for s in ("top", "right"): a.spines[s].set_visible(False)

fig, ax = plt.subplots(2, 2, figsize=(15.5, 9.2))

for k, role in enumerate(("SET MON", "I MON")):
    a = ax[0][k]
    for c in CASES:
        d = c["d"][role]
        t = (d["t"] - d["t"][0]) * 1e6
        a.plot(t, (d["v"] - d["v"].mean()) * 1e3, lw=0.9, color=c["color"],
               label=f"{c['short']}  ({d['ptp']*1e3:.0f} mV pk-pk)")
    a.set_xlim(0, 239.8); a.set_ylim(-62, 78)
    style(a, f"{'①②'[k]} {role} — 240 µs window, mean removed", "time  [µs]", "deviation  [mV]")
    a.legend(frameon=False, fontsize=9, loc="upper right", ncol=3)

a = ax[1][0]
for c in CASES:
    d = c["d"]["SET MON"]
    m = (d["fr"] > 2e3) & (d["fr"] < 400e3)
    a.semilogy(d["fr"][m] / 1e3, d["A"][m] * 1e3, lw=1.1, color=c["color"], label=c["short"])
a.axvspan(54, 61, color="#d6336c", alpha=0.12)
a.text(57.5, 3.4, "57.5 kHz", ha="center", fontsize=9.5, color="#d6336c", fontweight="bold")
a.set_ylim(1e-2, 6)
style(a, "③ SET MON spectrum — the 58 kHz line disappears", "frequency  [kHz]", "amplitude  [mV]")
a.legend(frameon=False, fontsize=9, loc="lower left")

a = ax[1][1]
w, xs = 0.26, np.arange(2)
for k, c in enumerate(CASES):
    vals = [c["d"]["SET MON"]["snr57"], c["d"]["I MON"]["snr57"]]
    a.bar(xs + (k - 1) * w, vals, w, color=c["color"], edgecolor=BG, lw=1.4, label=c["short"])
    for x, v in zip(xs + (k - 1) * w, vals):
        a.text(x, v + 0.08, f"{v:.1f}×", ha="center", fontsize=9.5, color=c["color"],
               fontweight="bold")
a.axhline(1.0, color=INK2, lw=1.4, ls=(0, (5, 3)))
a.text(1.46, 1.08, "= the broadband floor\n(no line present)", ha="right", fontsize=9, color=INK2)
a.set_xticks(xs); a.set_xticklabels(["SET MON", "I MON"])
a.set_ylim(0, 5.2)
style(a, "④ Is there a 57.5 kHz line? amplitude ÷ floor", "", "ratio to broadband floor")
a.legend(frameon=False, fontsize=9, loc="upper right")

fig.suptitle("20 µs/div: the 58 kHz clock is gone — and the remaining I MON noise is a different, faster line",
             x=0.006, ha="left", fontsize=13.5, fontweight="bold", color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.965))
fig.savefig(os.path.join(HERE, "figures", "zoomed-58khz-gone.png"), dpi=140, bbox_inches="tight")
plt.close(fig)

open(os.path.join(HERE, "outputs", "zoomed-analysis.txt"), "w").write("\n".join(L) + "\n")
print("\nwrote figures/zoomed-58khz-gone.png and outputs/zoomed-analysis.txt")
