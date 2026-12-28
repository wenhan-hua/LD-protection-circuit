"""2026-12-28: did bonding PE to J1:4 only actually quieten the monitors?

LD10CHA 2 was rewired so that protective earth touches circuit ground at exactly one
point -- J1:4, the GND next to V+, the only pin the datasheet designates for high
current return. LD10CHA 1 was left exactly as it was, as the control.

Channel mapping is taken FROM THE DATA, not from the bench note. On a unipolar current
sink I MON physically cannot report negative current, so it clamps at 0 V while SET MON
follows the command below zero. In both files one channel sits at 0.000 V in the low
state and the other at -0.18 V, which identifies them unambiguously:

    LD10CHA 1 (scope 10.0.0.21)   CH1 = SET MON   CH2 = I MON   <- matches the bench note
    LD10CHA 2 (scope 10.0.0.23)   CH3 = SET MON   CH4 = I MON   <- REVERSED vs the note

    cd measurements/2026-12-28-grounding-fix
    ../../.venv/bin/python compare_drivers.py
"""
import numpy as np
from scipy import signal, stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

GAIN = 4.0          # A/V, LD10CHA monitor gain
SG = 41             # Savitzky-Golay window for separating sweep from noise

CASES = [
    dict(key="d1", title="LD10CHA 1", sub="unchanged (control)",
         fn="data/LD10CHA1_scan_data.csv", set_ch="CH1", i_ch="CH2",
         scope="10.0.0.21", color="#d6336c"),
    dict(key="d2", title="LD10CHA 2", sub="PE bonded only at J1:4",
         fn="data/LD10CHA2_scan_data.csv", set_ch="CH3", i_ch="CH4",
         scope="10.0.0.23", color="#1baf7a"),
]

L = []
def say(s=""):
    print(s); L.append(s)

def load(fn, ch):
    d = np.genfromtxt(fn, delimiter=",", names=True)
    return d["time_%s_s" % ch], d["%s_V" % ch]

for c in CASES:
    c["d"] = {}
    for role, ch in (("SET MON", c["set_ch"]), ("I MON", c["i_ch"])):
        t, v = load(c["fn"], ch)
        sm = signal.savgol_filter(v, SG, 2)
        res = v - sm
        fs = 1.0 / np.median(np.diff(t))
        # trim the Savitzky-Golay edge transient
        m = slice(SG, -SG)
        c["d"][role] = dict(t=t, v=v, sm=sm, res=res, fs=fs, ch=ch,
                            std=res[m].std(), ptp=np.ptp(res[m]),
                            lo=np.median(sm[sm < sm.mean()]),
                            hi=np.median(sm[sm > sm.mean()]))
    c["fs"] = c["d"]["SET MON"]["fs"]

say("=" * 78)
say("2026-12-28  GROUNDING FIX: LD10CHA 2 (PE at J1:4 only) vs LD10CHA 1 (unchanged)".center(78))
say("=" * 78)
say()
say(f"Record: {len(CASES[0]['d']['SET MON']['t'])} pts, "
    f"fs = {CASES[0]['fs']:.0f} Hz, Nyquist = {CASES[0]['fs']/2:.0f} Hz, "
    f"span = {np.ptp(CASES[0]['d']['SET MON']['t']):.2f} s")
say("Stimulus: square-wave toggle on MOD INPUT, not a ramp.")
say()
say("CHANNEL IDENTIFICATION (from the zero-clamp signature, not from the bench note)")
say(f"  {'':26s} {'low state':>11s} {'high state':>11s}   identification")
for c in CASES:
    for role in ("SET MON", "I MON"):
        d = c["d"][role]
        note = "follows command < 0" if d["lo"] < -0.1 else "clamps at 0 -- cannot sink negative"
        say(f"  {c['title']+'  '+d['ch']:26s} {d['lo']:+10.3f} V {d['hi']:+10.3f} V   {role:8s} ({note})")
say()
say("  !! The bench note gives scope 10.0.0.23 as CH3 = I MON, CH4 = SET MON.")
say("     The data says the opposite. Analysis below uses the data.")
say()

say("=" * 78)
say("NOISE (residual after removing the square wave)")
say("=" * 78)
say(f"  {'':34s} {'LD10CHA 1':>12s} {'LD10CHA 2':>12s} {'better by':>12s}")
say("  " + "-" * 74)
for role in ("SET MON", "I MON"):
    for stat, unit, scale in (("std", "mV", 1e3), ("ptp", "mV", 1e3)):
        a = CASES[0]["d"][role][stat] * scale
        b = CASES[1]["d"][role][stat] * scale
        say(f"  {role + ' ' + stat:34s} {a:9.2f} {unit} {b:9.2f} {unit} {a/b:11.2f}x")
    a = CASES[0]["d"][role]["std"] * GAIN * 1e3
    b = CASES[1]["d"][role]["std"] * GAIN * 1e3
    say(f"  {'   apparent current (std x 4 A/V)':34s} {a:9.0f} mA {b:9.0f} mA")
    say("")

tot = []
for c in CASES:
    t = np.hypot(c["d"]["SET MON"]["std"], c["d"]["I MON"]["std"]) * 1e3
    tot.append(t)
say(f"  {'COMBINED rms over both monitors':34s} {tot[0]:9.2f} mV {tot[1]:9.2f} mV {tot[0]/tot[1]:11.2f}x")
say()

say("=" * 78)
say("IS IT STILL COMMON MODE?  (SET MON vs I MON, same scope, simultaneous sampling)")
say("=" * 78)
for c in CASES:
    a = c["d"]["SET MON"]["res"][SG:-SG]
    b = c["d"]["I MON"]["res"][SG:-SG]
    r = np.corrcoef(a, b)[0, 1]
    say(f"  {c['title']:12s} zero-lag r = {r:+.3f}   SET/I noise ratio = {a.std()/b.std():.2f}")
    c["r"] = r
say()
say("  A shared ground disturbance appears on both pins at once, so it drives r up.")
say("  2026-12-23 reported r = 0.92-0.97 on envelopes at 5 MS/s -- a different statistic")
say("  on a different bandwidth, so these numbers are NOT directly comparable to it.")
say()

say("=" * 78)
say("WHERE THE REMAINING NOISE SITS  (Welch PSD of the residual)")
say("=" * 78)
for c in CASES:
    say(f"  {c['title']}")
    for role in ("SET MON", "I MON"):
        d = c["d"][role]
        f, P = signal.welch(d["res"][SG:-SG], fs=d["fs"], nperseg=512)
        lo = P[(f > 0) & (f <= 50)].sum()
        hi = P[f > 50].sum()
        mains = P[(f > 55) & (f < 65)].sum()
        top = f[np.argmax(P[1:]) + 1]
        say(f"    {role:8s} power 0-50 Hz {lo/(lo+hi)*100:4.1f}%  |  50-100 Hz "
            f"{hi/(lo+hi)*100:4.1f}%  |  55-65 Hz (mains) {mains/(lo+hi)*100:4.1f}%"
            f"  |  peak line {top:5.1f} Hz")
say()
say("  Energy piled up against Nyquist means broadband content ABOVE 100 Hz folding")
say("  down. At fs = 200 Hz the 58 kHz spike train from 2026-12-23 is 580x over")
say("  Nyquist: it cannot be seen here, only its aliased contribution to the scatter.")
say()

# ------------------------------------------------------------------ figure
BG, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e1"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
                     "axes.facecolor": BG, "figure.facecolor": BG})

def style(a, t, xl, yl):
    a.set_title(t, loc="left", fontsize=11, color=INK, fontweight="bold")
    a.set_xlabel(xl); a.set_ylabel(yl)
    a.grid(True, color=GRID, lw=0.8); a.set_axisbelow(True)
    for s in ("top", "right"): a.spines[s].set_visible(False)

fig = plt.figure(figsize=(16.5, 9.0))
gs = fig.add_gridspec(2, 3, height_ratios=[1, 1], hspace=0.38, wspace=0.26)

# row 1: full traces
for k, c in enumerate(CASES):
    a = fig.add_subplot(gs[0, k])
    a.plot(c["d"]["SET MON"]["t"], c["d"]["SET MON"]["v"], lw=0.7, color="#2a78d6",
           label=f"SET MON ({c['d']['SET MON']['ch']})")
    a.plot(c["d"]["I MON"]["t"], c["d"]["I MON"]["v"], lw=0.7, color="#eb6834",
           label=f"I MON ({c['d']['I MON']['ch']})")
    a.set_ylim(-0.32, 0.46)
    style(a, f"{'①②'[k]} {c['title']} — {c['sub']}", "time  [s]", "monitor  [V]")
    a.legend(frameon=False, fontsize=9, loc="upper right", ncol=2)
    a.text(0.02, 0.04, f"scope {c['scope']}", transform=a.transAxes,
           fontsize=8.5, color=INK2)

# row 1 col 3: bar chart
a = fig.add_subplot(gs[0, 2])
w, xs = 0.34, np.arange(2)
for k, c in enumerate(CASES):
    vals = [c["d"]["SET MON"]["std"] * 1e3, c["d"]["I MON"]["std"] * 1e3]
    a.bar(xs + (k - 0.5) * w, vals, w, color=c["color"], edgecolor=BG, lw=1.5,
          label=f"{c['title']} — {c['sub']}")
    for x, v in zip(xs + (k - 0.5) * w, vals):
        a.text(x, v + 1.4, f"{v:.1f}", ha="center", fontsize=9.5,
               color=c["color"], fontweight="bold")
for i, role in enumerate(("SET MON", "I MON")):
    f_ = CASES[0]["d"][role]["std"] / CASES[1]["d"][role]["std"]
    top = max(c["d"][role]["std"] for c in CASES) * 1e3
    a.text(i, top + 11, f"{f_:.1f}× quieter", ha="center", fontsize=10.5,
           color="#1baf7a", fontweight="bold")
a.set_xticks(xs); a.set_xticklabels(["SET MON", "I MON"])
a.set_ylim(0, 138)
style(a, "③ Noise, rms of the residual", "", "noise std  [mV]")
a.legend(frameon=False, fontsize=9, loc="upper right")

# row 2: zoom on a common high state, and histograms
zlo, zhi = -2.85, -2.15
for k, role in enumerate(("SET MON", "I MON")):
    a = fig.add_subplot(gs[1, k])
    for c in CASES:
        d = c["d"][role]
        m = (d["t"] >= zlo) & (d["t"] <= zhi)
        a.plot(d["t"][m], d["res"][m] * 1e3, lw=1.0, color=c["color"],
               label=f"{c['title']}  (std {d['std']*1e3:.1f} mV)")
    a.set_ylim(-170, 170)
    style(a, f"{'④⑤'[k]} {role} — noise only, zoomed on one flat top",
          "time  [s]", "residual  [mV]")
    a.legend(frameon=False, fontsize=9, loc="upper right")

a = fig.add_subplot(gs[1, 2])
for c in CASES:
    for role, ls in (("SET MON", "-"), ("I MON", "--")):
        d = c["d"][role]
        f_, P = signal.welch(d["res"][SG:-SG], fs=d["fs"], nperseg=512)
        a.semilogy(f_, P, ls, lw=1.5, color=c["color"], alpha=0.95 if role == "I MON" else 0.5,
                   label=f"{c['title']} {role}")
a.axvspan(55, 65, color="#eb6834", alpha=0.10)
a.text(60, a.get_ylim()[1] * 0.4, "mains", ha="center", fontsize=8.5, color="#eb6834")
style(a, "⑥ Noise spectrum (Nyquist = 100 Hz)", "frequency  [Hz]", "PSD  [V²/Hz]")
a.legend(frameon=False, fontsize=8, loc="lower right")

fig.suptitle("2026-12-28  —  bonding PE at J1:4 only (LD10CHA 2) against the unchanged control (LD10CHA 1)",
             x=0.005, ha="left", fontsize=13.5, fontweight="bold", color=INK)
fig.subplots_adjust(top=0.90, bottom=0.07, left=0.05, right=0.985)
fig.savefig("figures/grounding-fix-comparison.png", dpi=140, bbox_inches="tight")
plt.close(fig)

with open("outputs/comparison.txt", "w") as fh:
    fh.write("\n".join(L) + "\n")
print("wrote figures/grounding-fix-comparison.png and outputs/comparison.txt")
