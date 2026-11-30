"""Cable-resistance family: one model, one case folder per R_cable.

The coil is fixed (L = 0.38 mH, R_coil = 0.19 ohm, I0 = 2.5 A) and so are D1 and the
TVS. The ONLY thing that changes between cases is the resistance of the cables between
the driver's J1 terminal block and the coil.

To add a case, put one more entry in CASES below and re-run. The script creates the
folder, writes its figure and its captured numbers, and adds it to the cross-case
comparison. Nothing else needs editing.

    cd variants/cable-resistance
    ../../.venv/bin/python cable_resistance.py

What R_cable moves
------------------
    R          = R_coil + R_cable
    LDC_steady = V+ - I0 R            less drop in the cables -> LDC sits HIGHER
    P_driver   = LDC_steady * I0      -> and the driver therefore runs HOTTER
    P_total    = V+ * I0              UNCHANGED. R only decides how the heat splits.
    tau        = L / R
    ramp-up    = tau ln(i_f/(i_f-I0)),            i_f = (V+ - 2)/R
    fault      = tau ln((I0+A)/(0.1 I0+A)),       A   = (Vf + Vtvs)/R

What it does NOT move
---------------------
    the commanded ramp-down. See result (c) in docs/design-summary.md section 4: for a
    commanded linear ramp, LDC peaks at the END, where i -> 0 and the i*R term has
    already vanished. R drops out of the peak entirely, so every case ramps down in the
    same 96 us.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ----------------------------------------------------------------- the cases
# slug          R_cable    how it was arrived at                      reference?
CASES = [
    dict(slug="r-0r80", rc=0.80, note="measured: ~2 ohm whole circuit minus the 0.19 ohm coil",
         ref=True),
    dict(slug="r-0r30", rc=0.30, note="assumed: shorter run or heavier gauge",
         ref=False),
]

# ----------------------------------------------------------------- fixed load
L, I0, VP = 0.38e-3, 2.5, 12.0
R_COIL = 0.19
VBR, RDYN, VF0, VFK = 10.0, 0.05, 0.70, 0.10
DV_RAMP = 8.95                       # Vwm + Vf(leakage); sets the commanded ramp
FRAC = 0.10
P25, P35 = 25.0, 35.0


def model(rc, vp=VP):
    R = R_COIL + rc
    ldc = vp - I0 * R
    i_f = (vp - 2.0) / R
    tau = L / R
    Vc = (VF0 + VFK * I0) + (VBR + RDYN * I0)
    A = Vc / R
    return dict(
        rc=rc, R=R, vp=vp, ldc=ldc, margin=ldc - 2.0,
        p_drv=ldc * I0, p_coil=I0**2 * R_COIL, p_cab=I0**2 * rc, p_tot=vp * I0,
        tau=tau,
        t_up=tau * np.log(i_f / (i_f - I0)) if i_f > I0 else float("nan"),
        t_dn=0.9 * L * I0 / DV_RAMP,                 # commanded ramp: independent of R
        t_fault=tau * np.log((I0 + A) / (FRAC * I0 + A)),
        v_floor=2.0 + I0 * R,
        v_25=P25 / I0 + I0 * R, v_35=P35 / I0 + I0 * R,
        ldc_pk=vp + DV_RAMP, clamp=vp + Vc,
    )


for c in CASES:
    c["m"] = model(c["rc"])
    c["label"] = f"{c['rc']:.2f} Ω"
REF = next(c for c in CASES if c["ref"])

ROWS = [
    ("loop resistance R",            "R",       "ohm", "{:.2f}", None,   1.0),
    ("electrical tau = L/R",         "tau",     "us",  "{:.0f}", "low",  1e6),
    (None, None, None, None, None, None),
    ("LDC steady at 2.5 A",          "ldc",     "V",   "{:.2f}", None,   1.0),
    ("compliance margin",            "margin",  "V",   "{:.2f}", "high", 1.0),
    ("driver dissipation",           "p_drv",   "W",   "{:.2f}", "low",  1.0),
    ("   as % of the 25 W rating",   "pct25",   "%",   "{:.0f}", "low",  1.0),
    ("cable dissipation",            "p_cab",   "W",   "{:.2f}", "low",  1.0),
    ("coil dissipation",             "p_coil",  "W",   "{:.2f}", None,   1.0),
    ("TOTAL dissipation",            "p_tot",   "W",   "{:.2f}", None,   1.0),
    (None, None, None, None, None, None),
    ("ramp-up 0 -> 2.5 A",           "t_up",    "us",  "{:.0f}", "low",  1e6),
    ("ramp-down to 10 % (commanded)", "t_dn",   "us",  "{:.0f}", "low",  1e6),
    ("fault freewheel to 10 %",      "t_fault", "us",  "{:.0f}", "low",  1e6),
    (None, None, None, None, None, None),
    ("peak LDC on the working ramp", "ldc_pk",  "V",   "{:.2f}", None,   1.0),
    ("clamp threshold",              "clamp",   "V",   "{:.2f}", None,   1.0),
    (None, None, None, None, None, None),
    ("hard compliance floor on V+",  "v_floor", "V",   "{:.2f}", "low",  1.0),
    ("V+ that hits 25 W",            "v_25",    "V",   "{:.2f}", "high", 1.0),
    ("V+ that hits 35 W",            "v_35",    "V",   "{:.2f}", "high", 1.0),
]


def get(m, key):
    return m["p_drv"] / P25 * 100 if key == "pct25" else m[key]


def header(lines, cases, title):
    lines.append(title.center(78))
    lines.append(f"L = {L*1e3:.2f} mH | coil R = {R_COIL} ohm | I0 = {I0} A | "
                 f"V+ = {VP:.0f} V | TVS 1.5KE10A")
    lines.append("")
    lines.append("  " + f"{'':32s}" + "".join(f"{c['label']:>13s}" for c in cases))
    tags = ["(reference)" if c["ref"] else "" for c in cases]
    lines.append("  " + f"{'':32s}" + "".join(f"{t:>13s}" for t in tags))
    lines.append("  " + "-" * (32 + 13 * len(cases)))


def table(lines, cases):
    """One column per case; a delta column whenever a non-reference case is present."""
    show_delta = len(cases) == 2 and cases[0] is REF
    for label, key, unit, fmt, better, scale in ROWS:
        if label is None:
            lines.append("")
            continue
        cells = ""
        for c in cases:
            cells += f"{fmt.format(get(c['m'], key) * scale) + ' ' + unit:>13s}"
        tail = ""
        if show_delta:
            d = (get(cases[1]["m"], key) - get(cases[0]["m"], key)) * scale
            if abs(d) < 5e-3:
                tail = "    same"
            else:
                word = {"low": ("worse", "better"), "high": ("better", "worse")}.get(better)
                tail = f"   {'+' if d > 0 else ''}{fmt.format(d)}"
                if word:
                    tail += f"  {word[0] if d > 0 else word[1]}"
        lines.append("  " + f"{label:32s}" + cells + tail)


def equal_heat(lines, case):
    """What rail would this case need to put the reference's heat in the driver?"""
    if case is REF:
        return
    vp_eq = REF["m"]["p_drv"] / I0 + I0 * case["m"]["R"]
    eq = model(case["rc"], vp_eq)
    lines.append("")
    lines.append(f"  To put the SAME {REF['m']['p_drv']:.1f} W in the driver as the "
                 f"{REF['label']} reference,")
    lines.append(f"  the {case['label']} case must run at V+ = {vp_eq:.2f} V, and its "
                 f"ramp-up is then")
    lines.append(f"  {eq['t_up']*1e6:.0f} us against the reference's "
                 f"{REF['m']['t_up']*1e6:.0f} us "
                 f"({(eq['t_up']/REF['m']['t_up']-1)*100:+.0f} %) -- slower at the one "
                 f"thing it was")
    lines.append(f"  meant to improve.")


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"  -> {path}\n")


# ----------------------------------------------------------------- style
BG, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e1"
CR = "#eb6834"
PALETTE = ["#2a78d6", "#1baf7a", "#a855c7", "#d6a000", "#0f8a8a"]
for i, c in enumerate(CASES):
    c["color"] = PALETTE[i % len(PALETTE)]
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
                     "axes.facecolor": BG, "figure.facecolor": BG})
vp = np.linspace(4.0, 17, 400)


def style(a, t, xl, yl):
    a.set_title(t, loc="left", fontsize=11.5, color=INK, fontweight="bold")
    a.set_xlabel(xl)
    a.set_ylabel(yl)
    a.grid(True, color=GRID, lw=0.8)
    a.set_axisbelow(True)
    for s in ("top", "right"):
        a.spines[s].set_visible(False)


def p_drv_curve(rc):
    return (vp - I0 * (R_COIL + rc)) * I0


def t_up_curve(rc):
    R = R_COIL + rc
    i_f = (vp - 2.0) / R
    return np.where(i_f > I0,
                    (L / R) * np.log(np.maximum(i_f, I0 + 1e-9)
                                     / np.maximum(i_f - I0, 1e-9)), np.nan) * 1e6


def heat_bars(a, cases):
    w = 0.34 if len(cases) <= 2 else 0.6 / len(cases) * 2
    for k, c in enumerate(cases):
        m, bot = c["m"], 0.0
        for lbl, val, col in (("driver", m["p_drv"], "#d6336c"),
                              ("cables", m["p_cab"], "#eb6834"),
                              ("coil", m["p_coil"], "#1baf7a")):
            a.bar(k, val, w, bottom=bot, color=col, edgecolor=BG, lw=1.5,
                  label=lbl if k == 0 else None)
            if val > 2.0:
                a.text(k, bot + val / 2, f"{val:.1f} W", ha="center", va="center",
                       fontsize=10, color="white", fontweight="bold")
            bot += val
        a.text(k, bot + 1.2, f"{bot:.0f} W total", ha="center", fontsize=10,
               color=INK, fontweight="bold")
    a.set_xticks(range(len(cases)))
    a.set_xticklabels([f"R_cable\n= {c['label']}" for c in cases])
    a.set_xlim(-0.6, len(cases) - 0.4)
    a.set_ylim(0, 42)
    a.legend(frameon=False, fontsize=10, loc="upper center", ncol=3)


# ----------------------------------------------------------------- per-case output
for c in CASES:
    m, col = c["m"], c["color"]
    lines = []
    header(lines, [c], f"CABLE RESISTANCE {c['label']}"
                       + ("  (reference)" if c["ref"] else ""))
    table(lines, [c])
    lines.append("")
    lines.append(f"  R_cable = {c['rc']:.2f} ohm -- {c['note']}")
    equal_heat(lines, c)
    write(os.path.join(c["slug"], "outputs", f"{c['slug']}.txt"), lines)

    fig, ax = plt.subplots(1, 3, figsize=(16.5, 5.4))

    a = ax[0]
    a.plot(vp, p_drv_curve(c["rc"]), lw=2.4, color=col)
    a.axhline(P25, color=CR, lw=1.3, ls=(0, (5, 3)))
    a.text(4.2, P25 + 0.8, "25 W, no airflow", fontsize=9, color=CR)
    a.axhline(P35, color=CR, lw=1.0, ls=(0, (2, 3)))
    a.text(4.2, P35 + 0.8, "35 W, 5.5 CFM", fontsize=9, color=CR)
    a.axvline(VP, color=INK2, lw=1.0, ls=(0, (4, 3)))
    a.plot([VP], [m["p_drv"]], "o", color=col, ms=9)
    a.annotate(f"{m['p_drv']:.1f} W at V+ = 12 V\n{m['p_drv']/P25*100:.0f} % of the "
               f"25 W rating",
               xy=(VP, m["p_drv"]), xytext=(16.8, 6.0), ha="right", fontsize=10, color=col,
               arrowprops=dict(arrowstyle="->", color=col, lw=1.2))
    a.set_ylim(0, 42)
    style(a, "① Driver dissipation", "V+  [V]", "driver power  [W]")

    a = ax[1]
    a.plot(vp, t_up_curve(c["rc"]), lw=2.4, color=col, label="ramp-up 0 → 2.5 A")
    a.axhline(m["t_dn"] * 1e6, color=INK2, lw=1.6, ls=(0, (5, 3)),
              label=f"ramp-down = {m['t_dn']*1e6:.0f} µs, every V+")
    a.axhline(m["t_fault"] * 1e6, color=CR, lw=1.4, ls=(0, (2, 3)),
              label=f"fault freewheel = {m['t_fault']*1e6:.0f} µs")
    a.axvline(VP, color=INK2, lw=1.0, ls=(0, (4, 3)))
    a.set_ylim(0, 520)
    style(a, "② Ramp times", "V+  [V]", "time to 10 %  [µs]")
    a.legend(frameon=False, fontsize=9.5, loc="upper right")

    heat_bars(ax[2], [c])
    style(ax[2], "③ Where the 30 W goes", "", "power  [W]")

    fig.suptitle(f"Cable resistance {c['label']}"
                 + ("  — the design baseline" if c["ref"] else "  — variant"),
                 x=0.005, ha="left", fontsize=13, fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(os.path.join(c["slug"], "figures", f"{c['slug']}.png"),
                dpi=140, bbox_inches="tight")
    plt.close(fig)

# ----------------------------------------------------------------- cross-case output
lines = []
header(lines, CASES, "CABLE RESISTANCE — ALL CASES")
table(lines, CASES)
lines.append("")
for c in CASES:
    lines.append(f"  {c['label']:>8s}  {c['note']}")
for c in CASES:
    equal_heat(lines, c)
lines.append("")
lines.append(f"  VERDICT: total heat is fixed at V+*I0 = {REF['m']['p_tot']:.0f} W in every")
lines.append(f"  case. Cable resistance only decides how it splits, and the driver gets")
lines.append(f"  whatever the cables do not. Lower cable resistance therefore buys a little")
lines.append(f"  ramp-UP speed and pays for it in driver heat, while ramp-DOWN -- the thing")
lines.append(f"  this whole repository exists to fix -- does not move at all.")
write(os.path.join("outputs", "all-cases.txt"), lines)

fig, ax = plt.subplots(1, 3, figsize=(16.5, 5.4))

a = ax[0]
for c in CASES:
    a.plot(vp, p_drv_curve(c["rc"]), lw=2.3, color=c["color"],
           label=f"R_cable = {c['label']}" + ("  (baseline)" if c["ref"] else ""))
a.axhline(P25, color=CR, lw=1.3, ls=(0, (5, 3)))
a.text(4.2, P25 + 0.8, "25 W, no airflow", fontsize=9, color=CR)
a.axhline(P35, color=CR, lw=1.0, ls=(0, (2, 3)))
a.text(4.2, P35 + 0.8, "35 W, 5.5 CFM", fontsize=9, color=CR)
a.axvline(VP, color=INK2, lw=1.0, ls=(0, (4, 3)))
a.text(VP + 0.15, 36.3, "V+ = 12 V", fontsize=9, color=INK2, rotation=90, va="bottom")
for c in CASES:
    a.plot([VP], [c["m"]["p_drv"]], "o", color=c["color"], ms=8)
lo = min(CASES, key=lambda c: c["m"]["p_drv"])
hi = max(CASES, key=lambda c: c["m"]["p_drv"])
a.annotate(f"{hi['m']['p_drv']:.1f} W\n{hi['m']['p_drv']/P25*100:.0f} % of 25 W",
           xy=(VP, hi["m"]["p_drv"]), xytext=(12.9, 16.5), fontsize=9.5,
           color=hi["color"], arrowprops=dict(arrowstyle="->", color=hi["color"], lw=1.1))
a.annotate(f"{lo['m']['p_drv']:.1f} W\n{lo['m']['p_drv']/P25*100:.0f} %",
           xy=(VP, lo["m"]["p_drv"]), xytext=(7.6, 28.0), fontsize=9.5,
           color=lo["color"], arrowprops=dict(arrowstyle="->", color=lo["color"], lw=1.1))
a.set_ylim(0, 42)
style(a, "① Driver dissipation — thinner cables run it HOTTER",
      "V+  [V]", "driver power  [W]")
a.legend(frameon=False, fontsize=10, loc="lower right")

a = ax[1]
for c in CASES:
    a.plot(vp, t_up_curve(c["rc"]), lw=2.3, color=c["color"],
           label=f"ramp-up, R_cable = {c['label']}")
a.axhline(REF["m"]["t_dn"] * 1e6, color=INK2, lw=1.6, ls=(0, (5, 3)),
          label=f"ramp-DOWN = {REF['m']['t_dn']*1e6:.0f} µs — EVERY case, every V+")
a.axvline(VP, color=INK2, lw=1.0, ls=(0, (4, 3)))
a.set_ylim(0, 520)
style(a, "② Ramp times — barely moves", "V+  [V]", "time to 10 %  [µs]")
a.legend(frameon=False, fontsize=10, loc="upper right")

heat_bars(ax[2], CASES)
style(ax[2], "③ Where the 30 W goes — same total, different split", "", "power  [W]")

fig.tight_layout()
fig.savefig(os.path.join("figures", "all-cases-comparison.png"),
            dpi=140, bbox_inches="tight")
plt.close(fig)
print("wrote figures/all-cases-comparison.png and one figure per case folder")
