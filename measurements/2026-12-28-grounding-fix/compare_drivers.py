"""2026-12-28: three configurations, two changes, measured one at a time.

  case 1  LD10CHA 1   PE on J5 GND (original)      5 V from wall adapter   <- control
  case 2  LD10CHA 2   PE on J1:4 only              5 V from wall adapter
  case 3  LD10CHA 2   PE on J1:4 only              5 V from a clean supply

Channel mapping is taken FROM THE DATA, never from the bench note. On a unipolar current
sink I MON cannot report negative current, so it clamps at 0 V while SET MON follows the
command below zero. That signature identifies the channels unambiguously, and it shows
that CH3 carried SET MON in BOTH LD10CHA 2 runs -- the intended SET/I swap between them
did not take effect.

    cd measurements/2026-12-28-grounding-fix
    ../../.venv/bin/python compare_drivers.py
"""
import numpy as np
from scipy import signal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

GAIN = 4.0      # A/V, LD10CHA monitor gain
SG = 41         # Savitzky-Golay window separating the square wave from the noise

CASES = [
    dict(key=1, unit="LD10CHA 1", short="1  control",
         cfg="PE on J5 GND · adapter 5 V", fn="data/LD10CHA1_scan_data.csv",
         scope="10.0.0.21", color="#d6336c"),
    dict(key=2, unit="LD10CHA 2", short="2  PE→J1:4",
         cfg="PE on J1:4 only · adapter 5 V", fn="data/LD10CHA2_scan_data.csv",
         scope="10.0.0.23", color="#eb9234"),
    dict(key=3, unit="LD10CHA 2", short="3  + clean 5 V",
         cfg="PE on J1:4 only · clean 5 V", fn="data/LD10CHA2_scan_data_clean5V.csv",
         scope="10.0.0.23", color="#1baf7a"),
]

L = []
def say(s=""):
    print(s); L.append(s)

for c in CASES:
    d = np.genfromtxt(c["fn"], delimiter=",", names=True)
    chans = sorted({n[:3] for n in d.dtype.names if n.startswith("CH")})
    c["d"] = {}
    for ch in chans:
        t, v = d["time_%s_s" % ch], d["%s_V" % ch]
        sm = signal.savgol_filter(v, SG, 2)
        res = v - sm
        lo = np.median(sm[sm < sm.mean()])
        role = "SET MON" if lo < -0.1 else "I MON"
        c["d"][role] = dict(t=t, v=v, sm=sm, res=res, ch=ch, lo=lo,
                            hi=np.median(sm[sm > sm.mean()]),
                            fs=1.0 / np.median(np.diff(t)),
                            std=res[SG:-SG].std(), ptp=np.ptp(res[SG:-SG]))

say("=" * 80)
say("2026-12-28   THREE CONFIGURATIONS".center(80))
say("=" * 80)
say()
for c in CASES:
    say(f"  case {c['key']}  {c['unit']:10s} {c['cfg']:34s} scope {c['scope']}")
say()
say(f"  Record: 1200 pts, fs = {CASES[0]['d']['SET MON']['fs']:.0f} Hz, "
    f"Nyquist = {CASES[0]['d']['SET MON']['fs']/2:.0f} Hz, span 6.0 s. "
    f"Square-wave toggle on MOD INPUT.")
say()

say("-" * 80)
say("CHANNEL IDENTIFICATION  (zero-clamp signature, not the bench note)")
say(f"  {'':34s} {'low':>9s} {'high':>9s}   role")
for c in CASES:
    for role in ("SET MON", "I MON"):
        d = c["d"][role]
        why = "follows command < 0" if d["lo"] < -0.1 else "clamps at 0: cannot sink"
        say(f"  case {c['key']}  {d['ch']:4s}{'':24s} {d['lo']:+8.3f} V {d['hi']:+8.3f} V   "
            f"{role:8s} ({why})")
say()
say("  !! The note says SET MON and I MON were SWAPPED between case 2 and case 3.")
say("     The data says they were not: CH3 is SET MON in BOTH runs. So 'CH3 is still")
say("     noisy' is simply 'SET MON is still the noisier signal' -- the swap control")
say("     never actually ran, and nothing here implicates a bad BNC cable.")
say()

say("=" * 80)
say("NOISE  (rms of the residual after removing the square wave)")
say("=" * 80)
say(f"  {'configuration':36s} {'SET MON':>11s} {'I MON':>11s} {'combined':>11s}")
say("  " + "-" * 72)
for c in CASES:
    s_, i_ = c["d"]["SET MON"]["std"] * 1e3, c["d"]["I MON"]["std"] * 1e3
    c["comb"] = np.hypot(s_, i_)
    say(f"  case {c['key']}  {c['cfg']:29s} {s_:8.2f} mV {i_:8.2f} mV {c['comb']:8.2f} mV")
say()
b = CASES[0]
say(f"  {'improvement vs case 1':36s} {'SET MON':>11s} {'I MON':>11s} {'combined':>11s}")
say("  " + "-" * 72)
for c in CASES[1:]:
    say(f"  case {c['key']}{'':31s} "
        f"{b['d']['SET MON']['std']/c['d']['SET MON']['std']:9.2f}x "
        f"{b['d']['I MON']['std']/c['d']['I MON']['std']:9.2f}x "
        f"{b['comb']/c['comb']:9.2f}x")
say()
say("  step-by-step, what each change bought on its own:")
say(f"    grounding  (1 -> 2): SET MON {CASES[0]['d']['SET MON']['std']/CASES[1]['d']['SET MON']['std']:.2f}x   "
    f"I MON {CASES[0]['d']['I MON']['std']/CASES[1]['d']['I MON']['std']:.2f}x   "
    f"combined {CASES[0]['comb']/CASES[1]['comb']:.2f}x")
say(f"    clean 5 V  (2 -> 3): SET MON {CASES[1]['d']['SET MON']['std']/CASES[2]['d']['SET MON']['std']:.2f}x   "
    f"I MON {CASES[1]['d']['I MON']['std']/CASES[2]['d']['I MON']['std']:.2f}x   "
    f"combined {CASES[1]['comb']/CASES[2]['comb']:.2f}x")
say()
say("  as apparent current on I MON (x 4 A/V):")
for c in CASES:
    say(f"    case {c['key']}: {c['d']['I MON']['std']*GAIN*1e3:6.0f} mA rms"
        f"   ({c['d']['I MON']['ptp']*GAIN*1e3:5.0f} mA pk-pk)")
say()

say("=" * 80)
say("IS IT STILL COMMON MODE?   SET MON vs I MON, same scope, simultaneous")
say("=" * 80)
for c in CASES:
    a_ = c["d"]["SET MON"]["res"][SG:-SG]; b_ = c["d"]["I MON"]["res"][SG:-SG]
    c["r"] = np.corrcoef(a_, b_)[0, 1]
    say(f"  case {c['key']}  r = {c['r']:+.3f}    SET/I noise ratio = {a_.std()/b_.std():.2f}")
say()
say("  A shared-ground disturbance lands on both pins at once and drives r up.")
say("  It is gone after the grounding change and stays gone.")
say()

say("=" * 80)
say("WHERE THE REMAINING NOISE SITS")
say("=" * 80)
for c in CASES:
    say(f"  case {c['key']}  {c['cfg']}")
    for role in ("SET MON", "I MON"):
        d = c["d"][role]
        f_, P = signal.welch(d["res"][SG:-SG], fs=d["fs"], nperseg=512)
        hi = P[f_ > 50].sum() / P[f_ > 0].sum()
        mains = P[(f_ > 55) & (f_ < 65)].sum() / P[f_ > 0].sum()
        say(f"    {role:8s} 50-100 Hz holds {hi*100:4.1f}% of noise power | "
            f"mains 55-65 Hz {mains*100:4.1f}% | peak line {f_[np.argmax(P[1:])+1]:5.1f} Hz")
say()
say("  Power piled against Nyquist = content above 100 Hz folding down. At fs = 200 Hz")
say("  the 58 kHz train is 580x over Nyquist: invisible here, neither confirmed nor ruled out.")

# ----------------------------------------------------------------------- figure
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

# (1) and (2): residual overlays
zlo, zhi = -2.85, -2.25
for k, role in enumerate(("I MON", "SET MON")):
    a = ax[0][k]
    for c in CASES:
        d = c["d"][role]
        m = (d["t"] >= zlo) & (d["t"] <= zhi)
        a.plot(d["t"][m], d["res"][m] * 1e3, lw=1.1, color=c["color"],
               label=f"case {c['key']}  {c['cfg']}   ({d['std']*1e3:.1f} mV)")
    a.set_ylim(-175, 255)          # headroom so the legend clears the traces
    style(a, f"{'①②'[k]} {role} — noise only, same 0.6 s window", "time  [s]", "residual  [mV]")
    a.legend(frameon=False, fontsize=8.5, loc="upper right")

# (3) bars
a = ax[1][0]
w, xs = 0.26, np.arange(2)
for k, c in enumerate(CASES):
    vals = [c["d"]["SET MON"]["std"] * 1e3, c["d"]["I MON"]["std"] * 1e3]
    a.bar(xs + (k - 1) * w, vals, w, color=c["color"], edgecolor=BG, lw=1.4,
          label=f"case {c['key']} — {c['cfg']}")
    for x, v in zip(xs + (k - 1) * w, vals):
        a.text(x, v + 1.6, f"{v:.1f}", ha="center", fontsize=9, color=c["color"],
               fontweight="bold")
for i, role in enumerate(("SET MON", "I MON")):
    f_ = CASES[0]["d"][role]["std"] / CASES[2]["d"][role]["std"]
    top = max(c["d"][role]["std"] for c in CASES) * 1e3
    a.text(i, top + 12, f"{f_:.1f}× total", ha="center", fontsize=11,
           color="#1baf7a", fontweight="bold")
a.set_xticks(xs); a.set_xticklabels(["SET MON", "I MON"])
a.set_ylim(0, 112)
style(a, "③ Noise rms — both changes, measured separately", "", "noise std  [mV]")
a.legend(frameon=False, fontsize=8.5, loc="upper center")

# (4) correlation + cumulative
a = ax[1][1]
xs3 = np.arange(3)
a.bar(xs3 - 0.19, [c["comb"] for c in CASES], 0.38,
      color=[c["color"] for c in CASES], edgecolor=BG, lw=1.4, label="combined noise rms")
for x, c in zip(xs3 - 0.19, CASES):
    a.text(x, c["comb"] + 2.0, f"{c['comb']:.1f} mV", ha="center", fontsize=9.5,
           color=c["color"], fontweight="bold")
a.set_ylabel("combined noise rms  [mV]"); a.set_ylim(0, 118)
a2 = a.twinx()
a2.plot(xs3 + 0.19, [c["r"] for c in CASES], "o-", color=INK2, lw=1.8, ms=9,
        label="SET↔I MON correlation")
for x, c in zip(xs3 + 0.19, CASES):
    a2.text(x, c["r"] + 0.035, f"{c['r']:+.2f}", ha="center", fontsize=9.5, color=INK2,
            fontweight="bold")
a2.set_ylabel("zero-lag correlation", color=INK2); a2.set_ylim(-0.08, 0.46)
a2.spines["top"].set_visible(False)
a.set_xticks(xs3); a.set_xticklabels([c["short"] for c in CASES])
style(a, "④ Total noise, and the common-mode signature", "", "combined noise rms  [mV]")
h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
a.legend(h1 + h2, l1 + l2, frameon=False, fontsize=9, loc="upper right")

fig.suptitle("LD10CHA monitor noise — grounding fix, then a clean 5 V supply",
             x=0.006, ha="left", fontsize=14, fontweight="bold", color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.965))
fig.savefig("figures/three-case-comparison.png", dpi=140, bbox_inches="tight")
plt.close(fig)

open("outputs/comparison.txt", "w").write("\n".join(L) + "\n")
print("\nwrote figures/three-case-comparison.png and outputs/comparison.txt")
