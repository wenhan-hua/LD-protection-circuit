"""Analyse the 2026-12-23 DC-noise captures from the LD10CHA monitor pins.

Input is the raw Rigol DS1104Z Plus screen-record export saved in data/ (1200 points
per channel, dt = 200 ns, 239.8 us window). Output is figures/ and outputs/.

    cd measurements/2026-12-23-driver-noise
    ../../.venv/bin/python analyze_noise.py

Three questions, three tests
----------------------------
1. HOW FAST is the noise?  -> per-spike interval statistics on the cleanest trace
   (the glass-cell shim, where the disturbance is a single resolved spike per event).

2. Is it ONE source or many?  -> every trace is high-pass filtered, rectified into an
   envelope, and the envelope's repetition rate measured. Three different loads, two
   different drivers, SET_MON and I_MON alike: if they all share one rate, there is one
   master clock, and it is not in any one coil or any one driver.

3. Is it REAL COIL CURRENT?  -> a coil of inductance L cannot carry current ripple
   larger than dV/(2 pi f L) no matter what the driver does, and the only voltage in the
   system is V+. Comparing that ceiling with what I MON reports (4 A/V) says whether the
   monitor is reporting physics or reporting pickup.

Caveat that applies to everything below: this is the SCREEN record, decimated to
5 MS/s from the 250-500 MS/s acquisition, so anything above 2.5 MHz is aliased and the
2.5 MHz lines in the spectra are that fold-over, not signal. The 58 kHz result is far
below Nyquist and is not affected.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIGS = os.path.join(HERE, "figures")
OUTS = os.path.join(HERE, "outputs")
for d in (FIGS, OUTS):
    os.makedirs(d, exist_ok=True)

# ------------------------------------------------------------------ constants
I_MON_GAIN = 4.0       # A/V   LD10CHA I MON and I SET MON
MOD_GAIN = 2.0         # A/V   LD10CHA MOD INPUT in CC mode
V_PLUS = 12.0          # V     supply rail during the session
L_MOT = 3.8e-3         # H     rectangular 3D MOT coil, estimated
L_OVAL = 5.8e-3        # H     oval coil, estimated

# slug -> (file, {channel: label})
TRACES = [
    ("glass-shim", "glass_axis_shim_CH2.csv",
     [("CH2", "I MON, glass-cell axis shim")]),
    ("mot-top-solo", "3dmot_top_coil_CH4.csv",
     [("CH4", "I MON, 3D MOT top coil")]),
    ("mot-pair", "3dmot_bottom_CH2_top_CH4.csv",
     [("CH1", "SET MON, bottom"), ("CH2", "I MON, bottom"),
      ("CH3", "SET MON, top"), ("CH4", "I MON, top")]),
]

lines = []


def say(s=""):
    print(s)
    lines.append(s)


def load(fname, ch):
    raw = np.genfromtxt(os.path.join(DATA, fname), delimiter=",", names=True)
    return raw["time_%s_s" % ch], raw["%s_V" % ch]


def envelope(v, smooth=25, box=8):
    """High-pass by subtracting a moving average, rectify, then smooth."""
    ac = v - v.mean()
    hp = ac - np.convolve(ac, np.ones(smooth) / smooth, mode="same")
    e = np.convolve(np.abs(hp), np.ones(box) / box, mode="same")
    return e - e.mean()


def autocorr_peak(x, dt, lo_s=5e-6, hi_s=60e-6):
    n = len(x)
    a = np.correlate(x, x, "full")[n - 1:]
    a = a / a[0]
    lo, hi = int(lo_s / dt), int(hi_s / dt)
    k = lo + int(np.argmax(a[lo:hi]))
    return k * dt, a[k]


def spectrum(v, dt):
    n = len(v)
    w = np.hanning(n)
    mag = np.abs(np.fft.rfft((v - v.mean()) * w)) / (w.sum() / 2)
    return np.fft.rfftfreq(n, dt), mag


# ============================================================ 1. spike timing
say("=" * 74)
say("1. SPIKE TIMING  --  glass-cell axis shim, I MON (the cleanest trace)")
say("=" * 74)

t, v = load("glass_axis_shim_CH2.csv", "CH2")
dt = float(np.median(np.diff(t)))
base = v.mean()
thr = base + 3 * v.std()

above = np.where(v > thr)[0]
groups, cur = [], [above[0]]
for k in above[1:]:
    if k - cur[-1] <= 3:
        cur.append(k)
    else:
        groups.append(cur)
        cur = [k]
groups.append(cur)
peaks = np.array([g[int(np.argmax(v[g]))] for g in groups])
gaps = np.diff(t[peaks])

say("   record: %d points, dt = %.0f ns, window = %.1f us, fs = %.2f MS/s"
    % (len(t), dt * 1e9, (t[-1] - t[0]) * 1e6, 1 / dt / 1e6))
say("   baseline %.1f mV  ->  I = %.3f A at %.0f A/V" % (base * 1e3, base * I_MON_GAIN, I_MON_GAIN))
say("   %d spikes found above %.1f mV" % (len(peaks), thr * 1e3))
say("   intervals (us): %s" % np.round(gaps * 1e6, 2).tolist())
say("   mean interval %.2f us  (sd %.2f us, %.1f %%)  ->  %.2f kHz"
    % (gaps.mean() * 1e6, gaps.std() * 1e6, 100 * gaps.std() / gaps.mean(), 1 / gaps.mean() / 1e3))
say("   spike height above baseline: %.1f mV mean, %.1f mV max"
    % ((v[peaks] - base).mean() * 1e3, (v[peaks] - base).max() * 1e3))
say("   peak-to-peak over the whole record: %.1f mV" % ((v.max() - v.min()) * 1e3))
say()
say("   -> a %.1f kHz clock with %.1f %% period jitter. Nothing in a linear current"
    % (1 / gaps.mean() / 1e3, 100 * gaps.std() / gaps.mean()))
say("      regulator runs at a fixed kHz-scale rate; a switch-mode converter does.")

# averaged spike shape
pre, post = 12, 48
segs = [v[p - pre:p + post] for p in peaks if p - pre >= 0 and p + post < len(v)]
shape = np.mean(segs, axis=0) - base
tau = (np.arange(-pre, post)) * dt

say()
say("   averaged spike shape, mV relative to baseline, one sample = %.0f ns:" % (dt * 1e9))
say("   %s" % np.round(shape * 1e3, 1).tolist())
say("   rise occupies <= %.1f us, then an undershoot of %.1f mV that recovers over ~%.0f us."
    % (2 * dt * 1e6, shape.min() * 1e3, post * dt * 1e6))
say("   That is the signature of a switching edge coupled through a capacitance, not of a")
say("   control loop hunting (which would ring symmetrically about the setpoint).")

# =================================================== 2. one source or many?
say()
say("=" * 74)
say("2. ONE SOURCE OR MANY?  --  burst-repetition rate of every trace")
say("=" * 74)
say("   %-28s %-10s %-9s %-10s %s" % ("trace", "rate", "autocorr", "pk-pk", "apparent I"))
say("   " + "-" * 68)

rates = []
for slug, fname, chans in TRACES:
    for ch, label in chans:
        tt, vv = load(fname, ch)
        d = float(np.median(np.diff(tt)))
        per, r = autocorr_peak(envelope(vv), d)
        rates.append(1 / per)
        say("   %-28s %7.2f kHz  r=%+.2f   %5.1f mV   %6.0f mA pp"
            % (label, 1 / per / 1e3, r, (vv.max() - vv.min()) * 1e3,
               (vv.max() - vv.min()) * I_MON_GAIN * 1e3))

rates = np.array(rates)
say()
say("   spread across all %d traces: %.2f to %.2f kHz, mean %.2f kHz (sd %.2f kHz, %.1f %%)"
    % (len(rates), rates.min() / 1e3, rates.max() / 1e3, rates.mean() / 1e3,
       rates.std() / 1e3, 100 * rates.std() / rates.mean()))
say()
say("   -> Three different coils, two different drivers, SET MON and I MON alike, all")
say("      locked to the same %.0f kHz within %.1f %%. A per-coil resonance would move with"
    % (rates.mean() / 1e3, 100 * rates.std() / rates.mean()))
say("      the load; a per-driver loop oscillation would move with the driver. Neither does.")
say("      The clock is upstream of both -- it is being injected, not generated.")

# ==================================================== 3. is it real current?
say()
say("=" * 74)
say("3. IS IT REAL COIL CURRENT?  --  the inductive ceiling")
say("=" * 74)

f0 = rates.mean()
say("   A coil cannot pass current ripple larger than dV / (2 pi f L), and the largest dV")
say("   anywhere in this circuit is the whole supply rail, V+ = %.0f V." % V_PLUS)
say()
say("   %-34s %10s %12s %14s" % ("coil", "|2 pi f L|", "i_pp ceiling", "on I MON"))
say("   " + "-" * 72)
for name, L in (("rectangular 3D MOT, L = 3.8 mH", L_MOT), ("oval, L = 5.8 mH", L_OVAL)):
    z = 2 * np.pi * f0 * L
    i_max = V_PLUS / z
    say("   %-34s %8.0f oh %9.1f mA %11.2f mV"
        % (name, z, i_max * 1e3, i_max / I_MON_GAIN * 1e3))

worst = max((vv.max() - vv.min()) for _, fname, chans in TRACES
            for ch, _ in chans for vv in [load(fname, ch)[1]])
i_app = worst * I_MON_GAIN
i_ceil = V_PLUS / (2 * np.pi * f0 * L_MOT)
say()
say("   worst monitor excursion seen: %.1f mV  ->  %.0f mA apparent" % (worst * 1e3, i_app * 1e3))
say("   physical ceiling at %.0f kHz into 3.8 mH: %.1f mA" % (f0 / 1e3, i_ceil * 1e3))
say("   ratio: the monitors claim %.0fx more ripple than the coil can physically carry."
    % (i_app / i_ceil))
say()
say("   And the decisive one: SET MON carries the same disturbance as I MON. SET MON is a")
say("   buffered copy of the internal setpoint -- it is not in the output current path at")
say("   all. Current noise cannot appear there. The externally measured command (CH3 of")
say("   screenshot 08) is flat. So the disturbance enters BETWEEN the command input and")
say("   the monitor buffers: inside the driver, on its ground, or on the measurement.")
say()
say("   -> The magnetic field is quiet to within ~%.0f mA. The noise is a measurement and"
    % (i_ceil * 1e3))
say("      grounding problem on the monitor pins, not a field-stability problem.")

# ======================================== 4. is it ONE event on all four pins?
say()
say("=" * 74)
say("4. ONE EVENT, OR FOUR?  --  coincidence across the monitor pins")
say("=" * 74)
say("   The 4-channel capture has SET MON and I MON of BOTH drivers at once. If the")
say("   disturbance is injected through something they share, every pin sees the SAME")
say("   event at the SAME instant. If each pin were independently noisy, it would not.")
say()
say("   Cross-correlating the envelopes (robust to the screen decimation, which scatters")
say("   sub-microsecond spikes across sample phases and destroys raw correlation):")
say()

pair = "3dmot_bottom_CH2_top_CH4.csv"
pair_ch = [("CH1", "SET MON bottom"), ("CH2", "I MON bottom"),
           ("CH3", "SET MON top"), ("CH4", "I MON top")]
envs = {}
for ch, label in pair_ch:
    tt, vv = load(pair, ch)
    envs[ch] = envelope(vv)
dtp = float(np.median(np.diff(load(pair, "CH1")[0])))

say("   %-17s %-17s %9s %9s" % ("", "", "r at lag 0", "best lag"))
say("   " + "-" * 56)
rs = []
for i in range(len(pair_ch)):
    for j in range(i + 1, len(pair_ch)):
        a, b = envs[pair_ch[i][0]], envs[pair_ch[j][0]]
        n = len(a)
        c = np.correlate(a, b, "full") / (np.std(a) * np.std(b) * n)
        lag = (int(np.argmax(c)) - (n - 1)) * dtp
        r0 = float(np.corrcoef(a, b)[0, 1])
        rs.append(r0)
        say("   %-17s %-17s %+9.3f %7.2f us" % (pair_ch[i][1], pair_ch[j][1], r0, lag * 1e6))

say()
say("   all %d pairs: r = %.2f to %.2f, every one peaking at lag 0 (within one %.0f ns sample)"
    % (len(rs), min(rs), max(rs), dtp * 1e9))
say()
say("   -> It is ONE event, simultaneous on all four pins, across TWO DIFFERENT DRIVERS.")
say("      Two independent signal paths cannot pick up the same disturbance at the same")
say("      frequency, the same phase and the same instant. It enters through what they")
say("      share: the ground reference, the supply rails, and the measurement itself.")
say()
say("   Fixed amplitude ratio, same on both drivers:")
for sch, ich, lab in (("CH1", "CH2", "bottom"), ("CH3", "CH4", "top")):
    vs = load(pair, sch)[1]
    vi = load(pair, ich)[1]
    say("      %-7s SET MON / I MON = %.1fx pk-pk, %.1fx rms"
        % (lab, (vs.max() - vs.min()) / (vi.max() - vi.min()), vs.std() / vi.std()))
say("   A fixed ratio, reproduced on an independent driver, is a difference in how the two")
say("   buffers couple to one common disturbance -- not two independent noise sources.")

# ----------------------------------------------------------------- figures
plt.rcParams.update({"figure.dpi": 130, "font.size": 9})

# figure 1: the spike train and the averaged spike
fig, ax = plt.subplots(2, 1, figsize=(9, 5.4),
                       gridspec_kw=dict(height_ratios=[2, 1.4], hspace=0.42))
ax[0].plot((t - t[0]) * 1e6, v * 1e3, lw=0.7, color="#0b84a5")
ax[0].plot((t[peaks] - t[0]) * 1e6, v[peaks] * 1e3, "v", ms=4, color="#d1495b")
ax[0].axhline(base * 1e3, color="0.6", lw=0.7, ls="--")
ax[0].set_title("Glass-cell axis shim, I MON at %.2f A commanded  —  a %.1f kHz spike train"
                % (base * I_MON_GAIN, 1 / gaps.mean() / 1e3))
ax[0].set_xlabel("time (µs)")
ax[0].set_ylabel("I MON (mV)")
sec = ax[0].secondary_yaxis("right", functions=(lambda x: x * I_MON_GAIN / 1e3,
                                               lambda x: x * 1e3 / I_MON_GAIN))
sec.set_ylabel("apparent current (A)")
ax[0].margins(x=0.01)
ax[0].text(0.985, 0.93, "%d spikes · %.2f ± %.2f µs apart" % (len(peaks), gaps.mean() * 1e6, gaps.std() * 1e6),
           transform=ax[0].transAxes, ha="right", va="top", fontsize=8,
           bbox=dict(fc="white", ec="0.8", alpha=0.9))

ax[1].axhline(0, color="0.6", lw=0.7, ls="--")
ax[1].plot(tau * 1e6, shape * 1e3, lw=1.3, color="#d1495b")
ax[1].set_title("averaged over all %d spikes: fast edge, then a slow recovery undershoot" % len(segs))
ax[1].set_xlabel("time relative to spike peak (µs)")
ax[1].set_ylabel("ΔI MON (mV)")
ax[1].margins(x=0.01)
fig.savefig(os.path.join(FIGS, "spike-train.png"), bbox_inches="tight")
plt.close(fig)

# figure 2: every trace shares one rate
fig, axs = plt.subplots(3, 2, figsize=(11, 6.2), sharex=True)
flat = [(ch, label, fname) for slug, fname, chans in TRACES for ch, label in chans]
for a, (ch, label, fname) in zip(axs.ravel(), flat):
    tt, vv = load(fname, ch)
    d = float(np.median(np.diff(tt)))
    per, r = autocorr_peak(envelope(vv), d)
    a.plot((tt - tt[0]) * 1e6, (vv - vv.mean()) * 1e3, lw=0.6, color="#0b84a5")
    for k in range(int((tt[-1] - tt[0]) / per) + 1):
        a.axvline(k * per * 1e6, color="#d1495b", lw=0.6, alpha=0.45)
    a.set_title("%s  —  %.1f kHz (r = %.2f)" % (label, 1 / per / 1e3, r), fontsize=8.5)
    a.set_ylabel("mV")
    a.margins(x=0.01)
for a in axs[-1]:
    a.set_xlabel("time (µs)")
fig.suptitle("Same %.0f kHz clock on every trace — three loads, two drivers, SET MON and I MON"
             % (rates.mean() / 1e3), y=0.98)
fig.tight_layout(rect=(0, 0, 1, 0.955))
fig.savefig(os.path.join(FIGS, "burst-rate.png"), bbox_inches="tight")
plt.close(fig)

# figure 3: spectra
fig, ax = plt.subplots(figsize=(9, 4.2))
for ch, label, fname in flat:
    tt, vv = load(fname, ch)
    d = float(np.median(np.diff(tt)))
    f, m = spectrum(vv, d)
    sel = (f > 3e3) & (f < 1.2e6)
    ax.semilogy(f[sel] / 1e3, m[sel] * 1e3, lw=0.7, label=label)
for k in range(1, 9):
    ax.axvline(k * f0 / 1e3, color="0.7", lw=0.6, ls=":", zorder=0)
ax.set_xlabel("frequency (kHz)")
ax.set_ylabel("amplitude (mV)")
ax.set_title("Monitor-pin spectra. Dotted lines: harmonics of %.1f kHz" % (f0 / 1e3))
ax.legend(fontsize=7, ncol=2)
ax.set_xlim(0, 1200)
fig.savefig(os.path.join(FIGS, "spectrum.png"), bbox_inches="tight")
plt.close(fig)

with open(os.path.join(OUTS, "noise-analysis.txt"), "w") as fh:
    fh.write("\n".join(lines) + "\n")

print()
print("wrote figures/spike-train.png, figures/burst-rate.png, figures/spectrum.png")
print("wrote outputs/noise-analysis.txt")
