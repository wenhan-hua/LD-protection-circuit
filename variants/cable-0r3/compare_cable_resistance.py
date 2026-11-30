"""Variant study: what changes if the cable resistance drops from 0.8 ohm to 0.3 ohm.

Baseline (the main repo):  R_cable = 0.80 ohm  ->  R_loop = 0.99 ohm
Variant  (this folder):    R_cable = 0.30 ohm  ->  R_loop = 0.49 ohm

Only the cables change. L, I0, the TVS and D1 are identical, so the clamp threshold
and the commanded ramp-down are untouched -- see result (c) in design-summary section 4:
for a commanded linear ramp, LDC peaks at the END, where i -> 0 and the i*R term has
vanished, so R drops out of the peak entirely.

What R DOES move:
    LDC_steady = V+ - I0 R          -> less drop in the cables, so LDC sits HIGHER
    P_driver   = LDC_steady * I0    -> and the driver therefore runs HOTTER
    tau        = L / R              -> doubles
    ramp-up    = tau ln(i_f/(i_f-I0)),  i_f = (V+ - 2)/R
    fault      = tau ln((I0+A)/(0.1 I0+A)),  A = (Vf+Vtvs)/R
    P_total    = V+ * I0            -> UNCHANGED. R only decides how it splits.

Writes figures/cable-resistance-comparison.png and prints the table captured in
outputs/comparison.txt.
Run from this folder: ../../.venv/bin/python compare_cable_resistance.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

L, I0, VP = 0.38e-3, 2.5, 12.0
R_COIL = 0.19
VBR, RDYN, VF0, VFK = 10.0, 0.05, 0.70, 0.10
DV_RAMP = 8.95                       # Vwm + Vf(leakage); sets the commanded ramp
FRAC = 0.10
P25, P35 = 25.0, 35.0

CASES = [("baseline", 0.80), ("variant", 0.30)]

def model(rc, vp=VP):
    R = R_COIL + rc
    ldc = vp - I0*R
    i_f = (vp - 2.0)/R
    tau = L/R
    Vc = (VF0 + VFK*I0) + (VBR + RDYN*I0)
    A = Vc/R
    return dict(
        rc=rc, R=R, vp=vp, ldc=ldc, margin=ldc-2.0,
        p_drv=ldc*I0, p_coil=I0**2*R_COIL, p_cab=I0**2*rc, p_tot=vp*I0,
        tau=tau,
        t_up=tau*np.log(i_f/(i_f-I0)) if i_f > I0 else float("nan"),
        t_dn=0.9*L*I0/DV_RAMP,                       # commanded ramp: independent of R
        t_fault=tau*np.log((I0+A)/(FRAC*I0+A)),
        v_floor=2.0 + I0*R,
        v_25=P25/I0 + I0*R, v_35=P35/I0 + I0*R,
        ldc_pk=vp + DV_RAMP, clamp=vp + Vc,
    )

b, v = model(0.80), model(0.30)

def row(label, key, unit, fmt="{:.2f}", better=None, scale=1.0):
    xb, xv = b[key]*scale, v[key]*scale
    d = xv - xb
    arrow = "" if abs(d) < 1e-9 else ("  " + ("+" if d > 0 else "") + fmt.format(d))
    tag = ""
    if better == "low":  tag = "  worse" if d > 1e-9 else ("  better" if d < -1e-9 else "")
    if better == "high": tag = "  better" if d > 1e-9 else ("  worse" if d < -1e-9 else "")
    if abs(d) < 1e-9: tag = "  same"
    print(f"  {label:34s} {fmt.format(xb):>8s} {unit:4s} {fmt.format(xv):>8s} {unit:4s}{arrow:>10s}{tag}")

print("CABLE RESISTANCE VARIANT STUDY".center(78))
print(f"L = {L*1e3:.2f} mH | coil R = {R_COIL} ohm | I0 = {I0} A | V+ = {VP:.0f} V"
      f" | TVS 1.5KE10A\n")
print(f"  {'':34s} {'baseline':>8s}      {'variant':>8s}        {'delta':>8s}")
print(f"  {'':34s} {'0.80 ohm':>8s}      {'0.30 ohm':>8s}")
print("  " + "-"*74)
row("loop resistance R",          "R",       "ohm")
row("electrical tau = L/R",       "tau",     "us",  "{:.0f}", better="low", scale=1e6)
print()
row("LDC steady at 2.5 A",        "ldc",     "V")
row("compliance margin",          "margin",  "V",   "{:.2f}", better="high")
row("driver dissipation",         "p_drv",   "W",   "{:.2f}", better="low")
row("   as % of the 25 W rating", "p_drv",   "%",   "{:.1f}") if False else None
print(f"  {'   as % of the 25 W rating':34s} {b['p_drv']/P25*100:7.1f} %    "
      f"{v['p_drv']/P25*100:7.1f} %    "
      f"{'+' if v['p_drv']>b['p_drv'] else ''}{(v['p_drv']-b['p_drv'])/P25*100:.1f}   "
      f"{'worse' if v['p_drv']>b['p_drv'] else 'better'}")
row("cable dissipation",          "p_cab",   "W",   "{:.2f}", better="low")
row("coil dissipation",           "p_coil",  "W")
row("TOTAL dissipation",          "p_tot",   "W")
print()
row("ramp-up 0 -> 2.5 A",         "t_up",    "us",  "{:.0f}", better="low", scale=1e6)
row("ramp-down to 10 % (commanded)","t_dn",  "us",  "{:.0f}", better="low", scale=1e6)
row("fault freewheel to 10 %",    "t_fault", "us",  "{:.0f}", better="low", scale=1e6)
print()
row("peak LDC on the working ramp","ldc_pk",  "V")
row("clamp threshold",            "clamp",   "V")
print()
row("hard compliance floor on V+", "v_floor", "V",   "{:.2f}", better="low")
row("V+ that hits 25 W",          "v_25",    "V",   "{:.2f}", better="high")
row("V+ that hits 35 W",          "v_35",    "V",   "{:.2f}", better="high")

# equal-driver-heat comparison: what rail gives the variant the baseline's 23.8 W?
vp_eq = b["p_drv"]/I0 + I0*v["R"]
v_eq = model(0.30, vp_eq)
print(f"\n  To put the SAME {b['p_drv']:.1f} W in the driver, the variant must run at "
      f"V+ = {vp_eq:.2f} V")
print(f"  and then its ramp-up is {v_eq['t_up']*1e6:.0f} us versus the baseline's "
      f"{b['t_up']*1e6:.0f} us"
      f"  ({(v_eq['t_up']/b['t_up']-1)*100:+.0f} %)")
print(f"\n  VERDICT: total heat is fixed at V+*I0 = {b['p_tot']:.0f} W either way. Removing")
print(f"  0.5 ohm of cable moves {b['p_cab']-v['p_cab']:.2f} W OUT of the cables and INTO the")
print(f"  driver, and lowers the thermal ceiling on V+ from {b['v_25']:.2f} V to {v['v_25']:.2f} V.")
print(f"  At V+ = 12 V the variant sits at {v['p_drv']/P25*100:.0f} % of the no-airflow rating,")
print(f"  so the fan stops being advisable and becomes mandatory.")

# ----------------------------------------------------------------- figure
BG, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e1"
CB, CV, CR = "#2a78d6", "#1baf7a", "#eb6834"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
                     "axes.facecolor": BG, "figure.facecolor": BG})
fig, ax = plt.subplots(1, 3, figsize=(16.5, 5.4))
def style(a, t, xl, yl):
    a.set_title(t, loc="left", fontsize=11.5, color=INK, fontweight="bold")
    a.set_xlabel(xl); a.set_ylabel(yl)
    a.grid(True, color=GRID, lw=0.8); a.set_axisbelow(True)
    for s in ("top","right"): a.spines[s].set_visible(False)

vp = np.linspace(4.0, 17, 400)

a = ax[0]
for (nm, rc), c in zip(CASES, (CB, CV)):
    R = R_COIL + rc
    a.plot(vp, (vp - I0*R)*I0, lw=2.3, color=c, label=f"R_cable = {rc:.2f} Ω")
a.axhline(P25, color=CR, lw=1.3, ls=(0,(5,3))); a.text(4.2, P25+0.8, "25 W, no airflow", fontsize=9, color=CR)
a.axhline(P35, color=CR, lw=1.0, ls=(0,(2,3))); a.text(4.2, P35+0.8, "35 W, 5.5 CFM", fontsize=9, color=CR)
a.axvline(VP, color=INK2, lw=1.0, ls=(0,(4,3))); a.text(VP+0.15, 2, "V+ = 12 V", fontsize=9, color=INK2, rotation=90)
a.plot([VP],[b["p_drv"]], 'o', color=CB, ms=8); a.plot([VP],[v["p_drv"]], 'o', color=CV, ms=8)
a.annotate(f"{v['p_drv']:.1f} W\n{v['p_drv']/P25*100:.0f} % of 25 W", xy=(VP, v["p_drv"]),
           xytext=(12.9, 16.5), fontsize=9.5, color=CV,
           arrowprops=dict(arrowstyle="->", color=CV, lw=1.1))
a.annotate(f"{b['p_drv']:.1f} W\n{b['p_drv']/P25*100:.0f} %", xy=(VP, b["p_drv"]),
           xytext=(8.0, 27.5), fontsize=9.5, color=CB,
           arrowprops=dict(arrowstyle="->", color=CB, lw=1.1))
a.set_ylim(0, 42); style(a, "① Driver dissipation — thinner cables run it HOTTER", "V+  [V]", "driver power  [W]")
a.legend(frameon=False, fontsize=10, loc="lower right")

a = ax[1]
for (nm, rc), c, ls in zip(CASES, (CB, CV), ("-","-")):
    R = R_COIL + rc; tau = L/R; i_f = (vp-2.0)/R
    t = np.where(i_f > I0, tau*np.log(np.maximum(i_f,I0+1e-9)/np.maximum(i_f-I0,1e-9)), np.nan)
    a.plot(vp, t*1e6, lw=2.3, color=c, ls=ls, label=f"ramp-up, R_cable = {rc:.2f} Ω")
a.axhline(b["t_dn"]*1e6, color=INK2, lw=1.6, ls=(0,(5,3)))
a.text(16.8, b["t_dn"]*1e6+26, "ramp-DOWN = 96 µs for BOTH,\nat every V+", ha="right", fontsize=9, color=INK2)
a.axvline(VP, color=INK2, lw=1.0, ls=(0,(4,3)))
a.set_ylim(0, 520); style(a, "② Ramp times — barely moves", "V+  [V]", "time to 10 %  [µs]")
a.legend(frameon=False, fontsize=10, loc="upper right")

a = ax[2]
w = 0.34
for k, (nm, rc) in enumerate(CASES):
    m = model(rc)
    bot = 0.0
    for lbl, val, col in (("driver", m["p_drv"], "#d6336c"), ("cables", m["p_cab"], "#eb6834"),
                          ("coil", m["p_coil"], "#1baf7a")):
        a.bar(k, val, w, bottom=bot, color=col, edgecolor=BG, lw=1.5,
              label=lbl if k == 0 else None)
        if val > 1.0:
            a.text(k, bot+val/2, f"{val:.1f} W", ha="center", va="center",
                   fontsize=10, color="white", fontweight="bold")
        bot += val
    a.text(k, bot+0.7, f"{bot:.0f} W total", ha="center", fontsize=10, color=INK, fontweight="bold")
a.set_xticks(range(len(CASES)))
a.set_xticklabels([f"{nm}\nR_cable = {rc:.2f} Ω" for nm, rc in CASES])
a.set_ylim(0, 42); style(a, "③ Where the 30 W goes — same total, different split", "", "power  [W]")
a.set_xlim(-0.6, 1.6)
a.legend(frameon=False, fontsize=10, loc="upper center", ncol=3)

fig.tight_layout()
fig.savefig("figures/cable-resistance-comparison.png", dpi=140, bbox_inches="tight")
