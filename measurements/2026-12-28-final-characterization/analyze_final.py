"""2026-12-28 final characterisation: all four coils, all four drivers, one timebase.

Four coils are driven simultaneously and captured on two Rigol DS1104Z Plus scopes at the
2026-12-23 timebase (1200 pts, dt = 200 ns, 239.8 us, 5 MS/s decimated from 250 MS/s), so
every number here is directly comparable to 2026-12-23 and to the 12-28 zoomed pair.

Mapping is from the Notion table, NOT inferred. Note the two gains: the LD5CHA monitors
are 2 A/V, the LD10CHA monitors are 4 A/V. Mixing them up halves or doubles every current.

    coil               driver                       scope       ch        gain
    3D MOT bottom      LD5CHA  1  (MOSFET replaced) 10.0.0.23   CH1/CH2   2 A/V
    3D MOT top         LD10CHA 2  (unmodified)      10.0.0.23   CH3/CH4   4 A/V
    Along cell shim    LD10CHA 1  (unmodified)      10.0.0.21   CH1/CH2   4 A/V
    Small bias coil    LD5CHA  2  (MOSFET replaced) 10.0.0.21   CH3/CH4   2 A/V

Odd channel = SET MON, even = I MON, per the page's own convention. The clamp signature
cannot be used to verify it here: this is a steady DC hold at ~+0.30 V, not a bipolar
sweep, so neither monitor is driven negative and neither clamps.

    cd measurements/2026-12-28-final-characterization
    ../../.venv/bin/python analyze_final.py

Two limits bound everything below
---------------------------------
QUANTISATION. Both scopes ran 100 mV/div, giving LSB = 4.0 mV -- twice as coarse as the
earlier 12-28 zoomed pair and the same as 12-23. At 4 A/V that is 16 mA per code, at
2 A/V it is 8 mA. Pure quantisation noise alone is LSB/sqrt(12) = 1.15 mV rms. Six of the
eight traces sit at 3.6-5.2x that, over 5-9 distinct levels, so their rms is bounded by the
measurement as much as by the signal.

ALIASING. Screen record decimated from 250 MS/s, so anything above 2.5 MHz folds down.
The line reported near 2154 kHz is 2500 - 346 and is the mirror image of the 346 kHz
fundamental, not an independent feature.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
F23 = os.path.join(HERE, "data", "10.0.0.23_osc_final_mon_zoomed_in.csv")
F21 = os.path.join(HERE, "data", "10.0.0.21_osc_final_mon_zoomed_in.csv")

# ----------------------------------------------------------------- physics constants
MU_B_H = 1.3996245e6        # Hz/G, Bohr magneton over h
K_CS2 = 427.45              # Hz/G^2, Cs clock |3,0>-|4,0> second-order Zeeman
DNU_DB_SENS = 0.25 * MU_B_H  # Hz/G, g_F = 1/4 magnetically sensitive transition
V_COMPLIANCE = 12.0         # V, the whole rail -- a deliberately generous ceiling

COILS = [
    dict(coil="3D MOT bottom", drv="LD5CHA 1",  mod="MOSFET replaced",
         file=F23, scope="10.0.0.23", set_ch="CH1", i_ch="CH2", gain=2.0, color="#1baf7a"),
    dict(coil="3D MOT top", drv="LD10CHA 2", mod="unmodified",
         file=F23, scope="10.0.0.23", set_ch="CH3", i_ch="CH4", gain=4.0, color="#2f7fd1"),
    dict(coil="Along cell shim", drv="LD10CHA 1", mod="unmodified",
         file=F21, scope="10.0.0.21", set_ch="CH1", i_ch="CH2", gain=4.0, color="#eb9234"),
    dict(coil="Small bias coil", drv="LD5CHA 2",  mod="MOSFET replaced",
         file=F21, scope="10.0.0.21", set_ch="CH3", i_ch="CH4", gain=2.0, color="#d6336c"),
]

F58 = 57.5e3
L = []
def say(s=""):
    print(s); L.append(s)

def spec(v, dt):
    n = len(v); w = np.hanning(n)
    return np.fft.rfftfreq(n, dt), np.abs(np.fft.rfft((v - v.mean()) * w)) / (w.sum() / 2)

# ----------------------------------------------------------------- load and measure
cache = {}
for c in COILS:
    if c["file"] not in cache:
        cache[c["file"]] = np.genfromtxt(c["file"], delimiter=",", names=True)
    d = cache[c["file"]]
    c["d"] = {}
    for role, ch in (("SET MON", c["set_ch"]), ("I MON", c["i_ch"])):
        t, v = d["time_%s_s" % ch], d["%s_V" % ch]
        dt = np.median(np.diff(t))
        u = np.unique(np.round(v, 9)); lsb = float(np.min(np.diff(u)))
        fr, A = spec(v, dt)
        band = (fr > 2e3) & (fr < 2.4e6)
        floor = float(np.median(A[band]))
        i57 = int(np.argmin(np.abs(fr - F58)))
        a57 = float(A[i57 - 1:i57 + 2].max())
        fb, Ab = fr[band], A[band]
        order = np.argsort(Ab)[::-1]
        peaks = []
        for i in order:
            if all(abs(fb[i] - fb[j]) > 4e3 for j in peaks):
                peaks.append(int(i))
            if len(peaks) == 3:
                break
        tot = float(np.sum(Ab ** 2))
        linepow = float(np.sum(Ab[Ab > 6 * floor] ** 2))
        rms = float((v - v.mean()).std())
        c["d"][role] = dict(
            t=t, v=v, dt=dt, ch=ch, fr=fr, A=A,
            mean=float(v.mean()), rms=rms, ptp=float(np.ptp(v)),
            lsb=lsb, nlev=len(u), qn=lsb / np.sqrt(12),
            floor=floor, a57=a57, snr57=a57 / floor,
            fpk=float(fb[peaks[0]]), apk=float(Ab[peaks[0]]), crest=float(Ab[peaks[0]] / floor),
            peaks=[(float(fb[i]), float(Ab[i]), float(Ab[i] / floor)) for i in peaks],
            linefrac=linepow / tot,
            i_rms=rms * c["gain"], i_set=float(v.mean()) * c["gain"],
        )

say("=" * 92)
say("2026-12-28  FINAL CHARACTERISATION  —  four coils, four drivers, 5 MS/s, 239.8 µs".center(92))
say("=" * 92)
say()
say("  coil               driver      state             scope       SET/I     gain    setpoint")
for c in COILS:
    say(f"  {c['coil']:18s} {c['drv']:11s} {c['mod']:17s} {c['scope']:11s} "
        f"{c['set_ch']}/{c['i_ch']:4s} {c['gain']:.0f} A/V   {c['d']['I MON']['i_set']*1e3:6.0f} mA")
say()

# ----------------------------------------------------------------- 1. amplitude
say("-" * 92)
say("1.  ERROR AMPLITUDE   —   residual about the DC hold, and what it is in current")
say("-" * 92)
say(f"  {'coil / monitor':28s} {'pk-pk':>8s} {'rms':>8s} {'→ current':>11s} {'of set':>8s} "
    f"{'rms/LSB':>8s} {'levels':>7s}")
for c in COILS:
    for role in ("SET MON", "I MON"):
        d = c["d"][role]
        frac = d["i_rms"] / abs(c["d"]["I MON"]["i_set"]) * 100
        flag = "  ← resolution-limited" if d["rms"] / d["lsb"] < 2 else ""
        say(f"  {c['coil'] + '  ' + role:28s} {d['ptp']*1e3:6.1f} mV {d['rms']*1e3:6.2f} mV "
            f"{d['i_rms']*1e3:8.2f} mA {frac:7.2f}% {d['rms']/d['lsb']:8.2f} {d['nlev']:7d}{flag}")
say()
say("  LSB = 4.0 mV on both scopes (100 mV/div). Quantisation noise alone is 1.15 mV rms.")
say("  Every trace except the small bias coil's is within a factor 1.0-1.5 of one LSB, i.e.")
say("  its true residual is AT OR BELOW what the scope can express. Those rows are upper")
say("  bounds, not measurements. One coil is different by an order of magnitude.")
say()

# ----------------------------------------------------------------- 2. DC regulation
say("-" * 92)
say("2.  DC SETPOINT ERROR   —   does I MON agree with SET MON?")
say("-" * 92)
say(f"  {'coil':18s} {'SET MON':>10s} {'I MON':>10s} {'error':>10s} {'rel':>8s} "
    f"{'monitor spec ±0.64 % FS':>24s}")
for c in COILS:
    s, i = c["d"]["SET MON"], c["d"]["I MON"]
    err = i["i_set"] - s["i_set"]
    fs = 5.0 if c["gain"] == 2.0 else 10.0
    tol = 0.0064 * fs
    verdict = "within" if abs(err) < tol else "OUT OF SPEC"
    say(f"  {c['coil']:18s} {s['i_set']*1e3:8.0f} mA {i['i_set']*1e3:8.0f} mA "
        f"{err*1e3:+8.1f} mA {err/s['i_set']*100:+7.2f}% {'±%.0f mA — %s' % (tol*1e3, verdict):>24s}")
say()
say("  All four are inside the datasheet's ±0.64 % of full scale monitor tolerance, so none")
say("  of this is demonstrably a regulation error — it is indistinguishable from monitor")
say("  offset. Note the tolerance is on FULL SCALE, so it is ±64 mA on an LD10CHA even when")
say("  you are only running 1.2 A. To do better than ~5 % at this setpoint you need a")
say("  calibrated external sense, not I MON.")
say()

# ----------------------------------------------------------------- 3. the 58 kHz
say("-" * 92)
say("3.  IS THE 58 kHz BACK?   amplitude at 57.5 kHz ÷ each trace's own broadband floor")
say("-" * 92)
say(f"  {'coil / monitor':28s} {'A@57.5kHz':>11s} {'floor':>10s} {'ratio':>8s}   verdict")
for c in COILS:
    for role in ("SET MON", "I MON"):
        d = c["d"][role]
        v = "LINE PRESENT" if d["snr57"] > 3 else ("marginal" if d["snr57"] > 2 else "at the floor — gone")
        say(f"  {c['coil'] + '  ' + role:28s} {d['a57']*1e3:9.3f} mV {d['floor']*1e3:8.4f} mV "
            f"{d['snr57']:7.1f}x   {v}")
say()
say("  On 2026-12-23 this line stood 4.2x above the floor and every trace locked to it")
say("  within 0.9 %. All eight traces here are 0.3-1.1x. **The 58 kHz ground loop is gone")
say("  on all four coils and all four drivers, and it has stayed gone.**")
say()

# ----------------------------------------------------------------- 4. frequency
say("-" * 92)
say("4.  ERROR FREQUENCY   —   the strongest lines in each spectrum")
say("-" * 92)
say(f"  {'coil / monitor':28s} {'power in lines':>14s}   three strongest")
for c in COILS:
    for role in ("SET MON", "I MON"):
        d = c["d"][role]
        pk = ", ".join(f"{f/1e3:.1f} kHz {a*1e3:.2f} mV ({r:.0f}x)" for f, a, r in d["peaks"])
        say(f"  {c['coil'] + '  ' + role:28s} {d['linefrac']*100:12.1f} %   {pk}")
say()
say("  Three of the four coils are broadband-dominated: no line clears ~20x the floor and")
say("  60-100 % of the power is spread, consistent with quantisation plus front-end noise.")
say("  Their I MON lines (100.0, 154.2, 166.7 kHz) differ per unit, carry no SET MON twin,")
say("  and 2026-12-23 already showed 166.7 kHz — they predate every fix made this week.")
say()
say("  The small bias coil is a different animal entirely. See section 5.")
say()

# ----------------------------------------------------------------- 5. the bias coil
say("-" * 92)
say("5.  THE ONE REAL FAULT   —   LD5CHA 2 is oscillating at 346 kHz")
say("-" * 92)
bias = COILS[3]
bi, bs = bias["d"]["I MON"], bias["d"]["SET MON"]
f0 = bi["fpk"]
say(f"  I MON carries a {f0/1e3:.1f} kHz line at {bi['apk']*1e3:.1f} mV = "
    f"{bi['crest']:.0f}x its own broadband floor,")
say(f"  and {bi['linefrac']*100:.1f} % of ALL the noise power on that channel is in that one line"
    f" and its harmonics.")
say()
say("  Harmonic comb on I MON (a pure sinusoid would show only h1):")
fr, A = bi["fr"], bi["A"]
floor = bi["floor"]
for k in range(1, 7):
    i = int(np.argmin(np.abs(fr - k * f0)))
    a = float(A[i - 1:i + 2].max())
    say(f"      h{k}  {k*f0/1e3:7.1f} kHz   {a*1e3:7.3f} mV   {a/floor:6.1f}x")
i = int(np.argmin(np.abs(fr - (2.5e6 - f0))))
say(f"      mirror 2500 − {f0/1e3:.0f} = {(2.5e6-f0)/1e3:.0f} kHz  {A[i]*1e3:.3f} mV  "
    f"{A[i]/floor:.0f}x   ← alias image of h1, not a real line")
say()
say("  Why this is the driver and not the environment:")
say(f"    · amplitude at {f0/1e3:.1f} kHz on the other seven traces:")
for c in COILS:
    for role in ("SET MON", "I MON"):
        if c is bias and role == "I MON":
            continue
        d = c["d"][role]
        i = int(np.argmin(np.abs(d["fr"] - f0)))
        a = float(d["A"][i - 1:i + 2].max())
        say(f"        {c['coil'] + '  ' + role:28s} {a*1e3:7.3f} mV = {a/d['floor']:5.1f}x floor")
say("      Nothing else on either scope sees it. It is not the supply, not the mains, not")
say("      a shared clock, and not a scope artefact — it lives in one driver.")
say(f"    · I MON is {bi['apk']/bs['apk']:.0f}x larger than SET MON at this frequency"
    f" ({bi['apk']*1e3:.1f} vs {bs['apk']*1e3:.2f} mV).")
say("      That is the opposite of the old ground-loop signature, where SET MON led. A")
say("      disturbance entering through the shared ground raises both monitors together;")
say("      one that lives in the current-regulation loop shows up on the sense path first.")
say("    · a clean harmonic comb means a periodic limit cycle, not broadband noise.")
say("    · both LD5CHAs have had their MOSFET replaced. The other one (3D MOT bottom) is")
say("      quiet, so the repair is not automatically fatal — but a swapped pass device is")
say("      the first thing to suspect when one channel alone starts ringing, because it")
say("      changes the loop gain and phase the compensation was designed around.")
say()

# ----------------------------------------------------------------- 6. is it real current?
say("-" * 92)
say("6.  IS THE 346 kHz REAL COIL CURRENT?   the inductive ceiling says no")
say("-" * 92)
w0 = 2 * np.pi * f0
i_amp = bi["apk"] * bias["gain"]
say(f"  I MON reports an amplitude of {bi['apk']*1e3:.1f} mV x {bias['gain']:.0f} A/V = "
    f"{i_amp*1e3:.0f} mA peak at {f0/1e3:.0f} kHz.")
say()
say(f"  To push that much current at {f0/1e3:.0f} kHz through an inductor you need V = I·ωL.")
say(f"  The largest voltage anywhere in the circuit is the {V_COMPLIANCE:.0f} V rail, so the")
say("  ceiling on real winding-current ripple is V/(ωL):")
say()
say(f"  {'coil inductance':34s} {'|Z| at %.0f kHz' % (f0/1e3):>16s} {'max ripple':>12s}")
for name, Lh in (("0.38 mH  (smallest coil in the lab)", 0.38e-3),
                 ("3.8 mH   (rectangular MOT estimate)", 3.8e-3),
                 ("5.8 mH   (oval coil estimate)", 5.8e-3)):
    Z = w0 * Lh
    say(f"  {name:34s} {Z:13.0f} Ω {V_COMPLIANCE/Z*1e3:10.2f} mA")
say()
say(f"  Even against the SMALLEST inductance in the lab the ceiling is "
    f"{V_COMPLIANCE/(w0*0.38e-3)*1e3:.1f} mA — still")
say(f"  {i_amp/(V_COMPLIANCE/(w0*0.38e-3)):.0f}x below what I MON reports. For a real bias coil"
    f" (mH-scale, and the page itself")
say("  notes this winding's inductance is high) the ceiling is about 1 mA.")
say()
say("  So the 346 kHz is NOT ripple in the magnetic field. It is a loop oscillation seen by")
say("  the sense resistor — current circulating through the winding's own parasitic")
say("  capacitance and the driver's output network, which bypasses the inductance and")
say("  therefore produces almost no field. **Take ~1 mA, not 88 mA, into the physics below.**")
say()
say("  It still matters: a 320x limit cycle is a driver that is not correctly compensated,")
say("  it dissipates real power in the pass device, and a loop sitting on the edge of")
say("  instability can move with temperature and setpoint. Fix it as a hardware fault.")
say()

# ----------------------------------------------------------------- 7. the qubit
say("-" * 92)
say("7.  IMPACT ON A CAESIUM QUBIT")
say("-" * 92)
say("  Chain: δI → δB = (dB/dI)·δI → δν → accumulated phase.")
say()
say("  For a COHERENT tone at frequency f with frequency-amplitude δν, the phase a qubit")
say("  accumulates over a free evolution of ANY duration T is bounded by")
say()
say("        φ_max = 2·δν / f        radians")
say()
say("  because the oscillation integrates to at most one half-period's worth of phase. The")
say("  bound does not grow with T — it is why fast noise is benign and slow noise is not.")
say()
say("  Two transitions, two sensitivities:")
say(f"      clock  |3,0⟩→|4,0⟩   second-order Zeeman, {K_CS2:.2f} Hz/G²")
say(f"                           → dν/dB = 2·{K_CS2:.2f}·B = {2*K_CS2:.1f}·B  Hz/G")
say(f"      sensitive (g_F=1/4)  first-order Zeeman, {DNU_DB_SENS/1e3:.1f} kHz/G")
say()
say("  ⚠ dB/dI has never been measured for ANY of these coils. The table below is")
say("    parametrised by it; scale linearly once you have the number.")
say()
say(f"  Worst case in the data, after the inductive ceiling: δI ≈ 1 mA at {f0/1e3:.0f} kHz")
say("  (and ≤ 14.5 mA even on the most pessimistic inductance assumption).")
say()
for di_ma, ditag in ((1.0, "1 mA   (realistic ceiling)"), (14.5, "14.5 mA (absolute worst case)")):
    say(f"  δI = {ditag}")
    say(f"    {'dB/dI':>10s} {'δB':>11s} {'clock @1 G':>22s} {'sensitive g_F=1/4':>26s}")
    for gpa in (10.0, 50.0):
        dB = di_ma * 1e-3 * gpa
        dnu_c = 2 * K_CS2 * 1.0 * dB
        dnu_s = DNU_DB_SENS * dB
        say(f"    {gpa:7.0f} G/A {dB*1e3:8.2f} mG "
            f"{dnu_c:9.2f} Hz → φ={2*dnu_c/f0:.2e} rad "
            f"{dnu_s:10.1f} Hz → φ={2*dnu_s/f0:.2e} rad")
    say()
say("  Read it transition by transition — the two answers are different:")
say()
say("    CLOCK |3,0⟩→|4,0⟩ — safe with room to spare. φ ≤ 3.6e-3 rad even in the absolute")
say("      worst row, and 2.5e-4 rad at the realistic ceiling. The second-order Zeeman")
say("      coefficient is ~400x weaker than the first-order one, and at 346 kHz the phase")
say("      integral costs another 1e-5. Nothing here touches a clock qubit.")
say()
say("    MAGNETICALLY SENSITIVE (g_F=1/4) — NOT negligible. φ = 0.02 rad at 10 G/A and")
say("      0.10 rad at 50 G/A on the realistic 1 mA ceiling, reaching ~1.5 rad if the")
say("      inductance is as low as 0.38 mH and the coil as stiff as 50 G/A. 0.1 rad is a")
say("      ~0.5 % contrast loss per free-evolution period; 1.5 rad would be fatal. This is")
say("      the one place the 346 kHz could actually reach the physics, and it is a direct")
say("      argument for running qubits on the clock pair — or fixing the oscillation.")
say()
say("  The general shape still holds: the coil is a low-pass and the qubit phase integral")
say("  is a second one, so hundreds of kHz is a relatively safe place for noise to sit.")
say("  'Relatively' is doing real work in that sentence for first-order-sensitive states.")
say()

# ----------------------------------------------------------------- 8. what we cannot see
say("-" * 92)
say("8.  ⚠ THE BAND THAT ACTUALLY MATTERS IS THE ONE THIS RECORD CANNOT SEE")
say("-" * 92)
rec = COILS[0]["d"]["I MON"]
Tlen = rec["t"][-1] - rec["t"][0]
say(f"  The record is {Tlen*1e6:.1f} µs long. Its lowest resolvable frequency is 1/T = "
    f"{1/Tlen/1e3:.2f} kHz.")
say("  Everything below that — mains and its harmonics, thermal drift, 1/f, the setpoint")
say("  wandering between shots — is invisible here. And φ_max = 2δν/f means that is")
say("  precisely where a given δI does the most damage.")
say()
say("  Turn the bound around: what δI is allowed for φ < 0.01 rad, at 50 G/A?")
say(f"    {'frequency':>12s} {'allowed δν':>13s} {'allowed δB':>13s} {'allowed δI':>14s}  transition")
for f_hz, tag in ((60.0, "mains"), (1e3, "1 kHz"), (f0, "346 kHz")):
    for dnu_db, tname in ((2 * K_CS2 * 1.0, "clock @ 1 G"), (DNU_DB_SENS, "sensitive")):
        dnu_ok = 0.01 * f_hz / 2
        dB_ok = dnu_ok / dnu_db
        dI_ok = dB_ok / 50.0
        say(f"    {f_hz:10.0f} Hz {dnu_ok:10.2f} Hz {dB_ok*1e3:10.3g} mG {dI_ok*1e6:11.3g} µA  {tname}")
say()
say("  At mains frequency the clock transition needs δI below ~7 µA and a magnetically")
say("  sensitive one below ~20 nA. The present measurement has an LSB of 8-16 mA. It is")
say("  three to six orders of magnitude away from being able to answer the question.")
say()
say("  This is not a criticism of the capture — it was taken to hunt a 58 kHz line and it")
say("  settled that. It does mean the qubit-relevant measurement has not been made yet.")
say()

# ----------------------------------------------------------------- verdict
say("=" * 92)
say("VERDICT")
say("=" * 92)
say("  ✅  58 kHz ground loop: gone on all four coils, all four drivers. Closed.")
say("  ✅  3D MOT top, 3D MOT bottom, along-cell shim: at the scope's resolution floor.")
say("      Nothing further can be said about them without a finer capture, and nothing")
say("      in this data suggests anything is wrong with them.")
say("  ✅  DC setpoint: all four inside the ±0.64 % FS monitor tolerance.")
say("  🔴  LD5CHA 2 (small bias coil): a 346 kHz limit cycle, 320x the floor, 99 % of the")
say("      channel's noise power, confined to that one driver. A hardware fault to fix.")
say("      By the inductive ceiling it is ≲1 mA of real current: harmless to a CLOCK qubit")
say("      (φ~2e-4 rad), but 0.02-0.1 rad on a first-order-sensitive transition.")
say("  ⚠️  The qubit-relevant band (DC to a few kHz) has never been measured on any coil.")
say("      At mains the clock pair needs δI ≲ 7 µA. The scope's LSB here is 8-16 mA.")

# ------------------------------------------------------------------------- figure
BG, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e1"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
                     "axes.facecolor": BG, "figure.facecolor": BG})

def style(a, t, xl, yl):
    a.set_title(t, loc="left", fontsize=11, color=INK, fontweight="bold")
    a.set_xlabel(xl); a.set_ylabel(yl)
    a.grid(True, color=GRID, lw=0.8); a.set_axisbelow(True)
    for s in ("top", "right"):
        a.spines[s].set_visible(False)

fig = plt.figure(figsize=(16, 11.4))
gs = fig.add_gridspec(3, 2, hspace=0.42, wspace=0.19,
                      left=0.055, right=0.985, top=0.915, bottom=0.055)

# (1) I MON time traces, offset
a = fig.add_subplot(gs[0, :])
off = 0.0
for c in COILS:
    d = c["d"]["I MON"]
    t = (d["t"] - d["t"][0]) * 1e6
    a.plot(t, (d["v"] - d["v"].mean()) * 1e3 + off, lw=0.85, color=c["color"],
           label=f"{c['coil']} · {c['drv']}  ({d['ptp']*1e3:.0f} mV pk-pk, {d['i_rms']*1e3:.1f} mA rms)")
    off -= 150
a.set_xlim(0, 239.8); a.set_ylim(-540, 215)
a.set_yticks([])
style(a, "① I MON, all four coils — 240 µs, mean removed, traces offset for clarity",
      "time  [µs]", "")
a.legend(frameon=False, fontsize=9, loc="upper left", ncol=2)
a.text(236, -350, "one coherent 346 kHz tone — 9× the pk-pk of any other coil",
       ha="right", va="bottom", fontsize=9.5, color="#d6336c", fontweight="bold")

# (2) spectra
a = fig.add_subplot(gs[1, 0])
for c in COILS:
    d = c["d"]["I MON"]
    m = (d["fr"] > 3e3) & (d["fr"] < 1.2e6)
    a.semilogy(d["fr"][m] / 1e3, d["A"][m] * 1e3, lw=1.0, color=c["color"], label=c["coil"])
a.axvspan(54, 61, color="#888", alpha=0.16)
a.text(57.5, 0.013, "57.5 kHz\n(old loop)", ha="center", fontsize=8.5, color=INK2)
a.annotate("346 kHz\n320× floor", xy=(346, 44), xytext=(560, 22), fontsize=9.5,
           color="#d6336c", fontweight="bold",
           arrowprops=dict(arrowstyle="->", color="#d6336c", lw=1.3))
a.set_ylim(8e-3, 120)
style(a, "② I MON spectra — one coil is unlike the other three", "frequency  [kHz]", "amplitude  [mV]")
a.legend(frameon=False, fontsize=9, loc="upper right")

# (3) 57.5 kHz check
a = fig.add_subplot(gs[1, 1])
xs = np.arange(4); w = 0.38
for k, role in enumerate(("SET MON", "I MON")):
    vals = [c["d"][role]["snr57"] for c in COILS]
    a.bar(xs + (k - 0.5) * w, vals, w, edgecolor=BG, lw=1.4,
          color=("#9aa0a6" if k == 0 else "#2f7fd1"), label=role)
    for x, v in zip(xs + (k - 0.5) * w, vals):
        a.text(x, v + 0.05, f"{v:.1f}×", ha="center", fontsize=9, color=INK2)
a.axhline(1.0, color=INK2, lw=1.4, ls=(0, (5, 3)))
a.text(-0.42, 1.08, "broadband floor — no line present", ha="left", fontsize=9, color=INK2)
a.axhline(4.2, color="#d6336c", lw=1.4, ls=(0, (5, 3)))
a.text(1.5, 4.3, "2026-12-23, before the ground fix", ha="center", fontsize=9,
       color="#d6336c", fontweight="bold")
a.set_xticks(xs)
a.set_xticklabels([c["coil"].replace(" ", "\n", 1) for c in COILS], fontsize=9)
a.set_ylim(0, 5.0)
style(a, "③ Is the 58 kHz back? amplitude at 57.5 kHz ÷ floor", "", "ratio to floor")
a.legend(frameon=False, fontsize=9, loc="upper left")

# (4) amplitude bars vs resolution floor
a = fig.add_subplot(gs[2, 0])
for k, role in enumerate(("SET MON", "I MON")):
    vals = [c["d"][role]["i_rms"] * 1e3 for c in COILS]
    a.bar(xs + (k - 0.5) * w, vals, w, edgecolor=BG, lw=1.4,
          color=("#9aa0a6" if k == 0 else "#2f7fd1"), label=role)
    for x, v in zip(xs + (k - 0.5) * w, vals):
        a.text(x, v + 1.2, f"{v:.0f}", ha="center", fontsize=9, color=INK2)
for k, c in enumerate(COILS):
    q = c["d"]["I MON"]["qn"] * c["gain"] * 1e3
    a.plot([k - 0.5, k + 0.5], [q, q], color="#d6336c", lw=2.0)
a.plot([], [], color="#d6336c", lw=2.0, label="pure quantisation noise (LSB/√12)")
a.set_xticks(xs)
a.set_xticklabels([c["coil"].replace(" ", "\n", 1) for c in COILS], fontsize=9)
a.set_ylim(0, 85)
style(a, "④ Apparent current noise — note the per-driver gain differs",
      "", "rms  [mA]   (2 A/V on LD5CHA, 4 A/V on LD10CHA)")
a.legend(frameon=False, fontsize=9, loc="upper left")

# (5) qubit phase bound vs frequency
a = fig.add_subplot(gs[2, 1])
f = np.logspace(1, 6.5, 400)
for dnu_db, tname, col, ls in ((DNU_DB_SENS, "magnetically sensitive  (350 kHz/G)", "#d6336c", "-"),
                              (2 * K_CS2 * 1.0, "clock @ 1 G bias  (855 Hz/G)", "#1baf7a", "-")):
    for di, lw, alpha in ((1e-3, 2.2, 1.0),):
        dnu = dnu_db * di * 50.0
        a.loglog(f, 2 * dnu / f, color=col, lw=lw, ls=ls, alpha=alpha, label=tname)
a.axhline(0.01, color=INK2, lw=1.3, ls=(0, (5, 3)))
a.text(1.1e5, 0.014, "φ = 0.01 rad", ha="left", fontsize=9, color=INK2)
a.axvspan(10, 1 / Tlen, color="#d6336c", alpha=0.10)
a.text(90, 1e-6, "below 4.2 kHz:\nNOT MEASURED\nby this record", ha="center", fontsize=9.5,
       color="#d6336c", fontweight="bold")
a.axvline(f0, color="#2f7fd1", lw=1.6)
a.text(f0 * 1.25, 2e-7, "346 kHz\nobserved", fontsize=9, color="#2f7fd1", fontweight="bold")
a.set_xlim(10, 3e6); a.set_ylim(1e-7, 1e3)
style(a, "⑤ Qubit phase error  φ=2δν/f  for δI = 1 mA at 50 G/A",
      "noise frequency  [Hz]", "accumulated phase  [rad]")
a.legend(frameon=False, fontsize=9, loc="upper right")

fig.suptitle("2026-12-28 final characterisation — the 58 kHz is gone on all four coils; "
             "one driver is oscillating; the qubit-relevant band is still unmeasured",
             x=0.006, ha="left", fontsize=13.5, fontweight="bold", color=INK)
fig.savefig(os.path.join(HERE, "figures", "final-characterization.png"), dpi=140,
            bbox_inches="tight")
plt.close(fig)

open(os.path.join(HERE, "outputs", "final-analysis.txt"), "w").write("\n".join(L) + "\n")
print("\nwrote figures/final-characterization.png and outputs/final-analysis.txt")
