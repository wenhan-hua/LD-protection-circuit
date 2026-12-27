"""Draw the LDxCHA board map and its ground topology.

Two figures:

  figures/board-map.png        connector / zone floorplan, top view
  figures/ground-topology.png  the one internal ground node, its five pins,
                               and the loop that puts noise on the monitors

Sources, both required -- neither alone is enough:

  * Pin assignments, jumper functions and the "internally connected" statements
    come from the LDxCHA series datasheet (2024), Figure 1, Figure 2 and
    Table 1 on p. 4, Table 3 on p. 5. Those are authoritative.
  * Physical placement, orientation, which parts are fitted, and the fact that
    the board is assembled on BOTH sides come from the bench photographs in
    measurements/2026-12-23-driver-noise/data/photos/.

Nothing here is traced from the photographs. Routing is not recoverable from
two oblique phone pictures of a double-sided assembly -- see
docs/reference/board-layout.md for what the photos do and do not establish.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGS = os.path.join(ROOT, "figures")
os.makedirs(FIGS, exist_ok=True)

INK = "#0b0b0b"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
RED = "#d1495b"
GREEN = "#2e8b57"
MUTED = "#6b6a67"
BOARD = "#f3e4e4"

plt.rcParams.update({"figure.dpi": 150, "font.size": 8.5})


# ======================================================== figure 1: board map
def board_map():
    fig, ax = plt.subplots(figsize=(11.5, 6.4))
    ax.set_xlim(0, 104)
    ax.set_ylim(-4, 60)
    ax.axis("off")

    ax.add_patch(FancyBboxPatch((6, 10), 76, 40, boxstyle="round,pad=0.6,rounding_size=1.2",
                                fc=BOARD, ec="#a33", lw=1.6, zorder=0))
    ax.text(44, 57.0, "LDxCHA — top view (component side), as fitted on the bench",
            ha="center", fontsize=11, fontweight="bold")
    ax.text(44, 53.6, "screw terminal blocks → Revision B · assembled on BOTH sides · "
                      "no inductor or transformer anywhere on the board",
            ha="center", fontsize=7.6, color=MUTED, style="italic")

    def term(x, y, w, h, pins, name, sub, color, labels, side="left"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.5",
                                    fc="#cfe8d2", ec=GREEN, lw=1.3, zorder=2))
        for i in range(pins):
            yy = y + h - (i + 0.5) * h / pins
            ax.add_patch(plt.Circle((x + w / 2, yy), 0.72, fc="#d9c27a", ec="#8a7a3a",
                                    lw=0.7, zorder=3))
            tx = x - 1.2 if side == "left" else x + w + 1.2
            ax.text(tx, yy, labels[i], ha="right" if side == "left" else "left",
                    va="center", fontsize=7.4,
                    color=color[i] if isinstance(color, list) else color,
                    fontweight="bold" if "GND" in labels[i] else "normal")
        ax.text(x + w / 2, y - 1.8, name, ha="center", fontsize=9, fontweight="bold")
        ax.text(x + w / 2, y - 3.5, sub, ha="center", fontsize=6.8, color=MUTED)

    # ---- left edge: J3 monitors, J2 modulation/status
    term(13, 35, 5, 11, 4, "J3", "monitors",
         [BLUE, BLUE, MUTED, ORANGE],
         ["1  SET MON", "2  I MON", "3  P MON", "4  GND  (monitor ref)"])
    term(13, 15, 5, 15, 6, "J2", "modulation + status",
         [BLUE, ORANGE, MUTED, MUTED, MUTED, ORANGE],
         ["1  MOD INPUT", "2  GND  (mod ref)", "3  ENABLE", "4  LIM MON",
          "5  LD STATUS", "6  GND  (status ref)"])

    # ---- right edge: J4 / J5 (2-pin each), J1 power + output
    term(70, 40, 5, 6, 2, "J4 / J5", "photodiode · control +5 V",
         [MUTED, ORANGE], ["PDC / +5V", "PDA / GND  (+5 V ref)"], side="right")
    term(70, 15, 5, 13, 4, "J1", "power + output",
         [RED, RED, RED, "#8a1c2b"],
         ["1  LDC   → coil", "2  LDA   (= V+)", "3  V+", "4  GND  ⚡ HIGH CURRENT RETURN"],
         side="right")

    # ---- interior blocks
    def blk(x, y, w, h, t, s, fc="#ffffff", ec=MUTED):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.4",
                                    fc=fc, ec=ec, lw=1.0, zorder=2))
        ax.text(x + w / 2, y + h / 2 + 0.9, t, ha="center", va="center",
                fontsize=8, fontweight="bold")
        ax.text(x + w / 2, y + h / 2 - 1.4, s, ha="center", va="center",
                fontsize=6.4, color=MUTED)

    blk(24, 39, 13, 7, "S2  DIP ×3", "PD range (RPD1-3)")
    blk(24, 30, 13, 7, "S1  DIP ×3", "mode  CC / CP")
    blk(24, 19, 6.2, 7, "SET", "1 kΩ")
    blk(30.8, 19, 6.2, 7, "LIM", "2 kΩ")
    blk(41, 29, 14, 12, "ANALOG\nFRONT END", "setpoint sum, error amp,\nmonitor buffers",
        fc="#e8f0fb", ec=BLUE)
    blk(41, 15, 14, 10, "SENSE +\nPASS ELEMENT", "TO-220, reverse side",
        fc="#fdeae9", ec=RED)
    blk(58.5, 30, 8.5, 11, "BULK\nCAPS", "100 µF ×3", fc="#fdeae9", ec=RED)
    blk(58.5, 43, 8.5, 4, "JP2 / JP3", "")

    # jumper JP1 note at J2
    ax.annotate("JP1 (J2:1–J2:2) must be REMOVED to modulate. The datasheet\n"
                "says fitting it \"minimises output current noise\" — so the\n"
                "configuration we need is the noisier one by design.",
                xy=(18.5, 27.5), xytext=(22, 5.5), fontsize=7.2, color=ORANGE,
                ha="left", va="center",
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0,
                                connectionstyle="arc3,rad=0.2"))

    # high-current path
    ax.add_patch(Rectangle((55, 18.5), 15, 3.0, fc=RED, alpha=0.22, zorder=1))
    ax.text(62.5, 23.0, "wide copper", ha="center", fontsize=6.6, color=RED, style="italic")

    # the key annotation
    ax.annotate("", xy=(71.5, 16.8), xytext=(71.5, 41.0),
                arrowprops=dict(arrowstyle="<->", color="#8a1c2b", lw=2.0,
                                connectionstyle="arc3,rad=0.45"))
    ax.text(93.5, 29, "J1:4  and  J5:2\nare INTERNALLY\nCONNECTED\n\n— datasheet p. 4,\nstated in both\npin descriptions",
            ha="center", va="center", fontsize=8, color="#8a1c2b", fontweight="bold",
            bbox=dict(fc="#fdeae9", ec="#8a1c2b", lw=1.2, boxstyle="round,pad=0.5"))

    ax.text(52, -3.6,
            "Every GND pin except J1:4 is labelled \"Not to be used for high current return\". They are one node, tapped in five places — the split\n"
            "exists so the load current flows only through J1:4 and the monitor reference stays quiet. Break that, and every monitor moves together.",
            fontsize=7.4, color=INK, va="bottom", ha="center")

    fig.savefig(os.path.join(FIGS, "board-map.png"), bbox_inches="tight")
    plt.close(fig)


# =================================================== figure 2: ground topology
def ground_topology():
    fig, ax = plt.subplots(figsize=(11, 5.4))
    ax.set_xlim(0, 100)
    ax.set_ylim(-9, 50)
    ax.axis("off")
    ax.text(50, 47.6, "Why SET MON is as noisy as I MON", ha="center",
            fontsize=11.5, fontweight="bold")
    ax.text(50, 45.3, "The monitors do not share a signal path. They share a ground.",
            ha="center", fontsize=8.6, color=MUTED, style="italic")

    # the single internal ground node
    ax.add_patch(FancyBboxPatch((30, 18), 40, 4.2,
                                boxstyle="round,pad=0.3,rounding_size=0.6",
                                fc="#8a1c2b", ec="#8a1c2b", zorder=3))
    ax.text(50, 20.1, "ONE internal ground node on the PCB", ha="center", va="center",
            color="white", fontsize=9.5, fontweight="bold", zorder=4)

    pins = [(34, "J1:4", "high current\nRETURN", RED),
            (43, "J5:2", "+5 V\nreference", ORANGE),
            (50, "J2:2", "MOD\nreference", ORANGE),
            (57, "J2:6", "status\nreference", ORANGE),
            (66, "J3:4", "MONITOR\nreference", BLUE)]
    for x, nm, sub, c in pins:
        ax.plot([x, x], [13.6, 18], color=c, lw=2.0, zorder=2)
        ax.add_patch(plt.Circle((x, 13.2), 0.8, fc=c, ec=c, zorder=3))
        ax.text(x, 11.6, nm, ha="center", va="top", fontsize=8, fontweight="bold", color=c)
        ax.text(x, 9.4, sub, ha="center", va="top", fontsize=6.6, color=MUTED)

    # monitor buffers on top
    for x, nm in ((36, "SET MON"), (46, "I MON"), (56, "LIM MON"), (66, "P MON")):
        ax.add_patch(FancyBboxPatch((x - 4.4, 27), 8.8, 4.4,
                                    boxstyle="round,pad=0.2,rounding_size=0.4",
                                    fc="#e8f0fb", ec=BLUE, lw=1.1, zorder=3))
        ax.text(x, 29.2, nm, ha="center", va="center", fontsize=7.6, fontweight="bold",
                color=BLUE, zorder=4)
        ax.plot([x, x], [22.2, 27], color=BLUE, lw=1.1, ls=":", zorder=2)
    ax.text(50, 33.2, "all four monitor buffers are measured AGAINST that node",
            ha="center", fontsize=8, color=BLUE)

    # independent signal sources
    ax.add_patch(FancyBboxPatch((8, 36), 17, 7, boxstyle="round,pad=0.25,rounding_size=0.5",
                                fc="white", ec=GREEN, lw=1.2))
    ax.text(16.5, 40.7, "SET trimpot + MOD IN", ha="center", fontsize=7.6, fontweight="bold")
    ax.text(16.5, 38.1, "measured clean ✓", ha="center", fontsize=7, color=GREEN)
    ax.add_patch(FancyBboxPatch((75, 36), 17, 7, boxstyle="round,pad=0.25,rounding_size=0.5",
                                fc="white", ec=GREEN, lw=1.2))
    ax.text(83.5, 40.7, "sense resistor", ha="center", fontsize=7.6, fontweight="bold")
    ax.text(83.5, 38.1, "coil is 1.4 kΩ at 58 kHz ✓", ha="center", fontsize=7, color=GREEN)
    ax.annotate("", xy=(33, 31.4), xytext=(25, 38.5),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2))
    ax.annotate("", xy=(68, 31.4), xytext=(75, 38.5),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2))
    ax.text(50, 40, "two INDEPENDENT signal paths,\nboth verified clean", ha="center",
            fontsize=8, color=GREEN, fontweight="bold")

    # the injected loop
    ax.add_patch(FancyArrowPatch((34, 0.0), (66, 0.0),
                                 connectionstyle="arc3,rad=-0.26",
                                 arrowstyle="-|>", color=ORANGE, lw=2.2, zorder=2,
                                 mutation_scale=16))
    ax.text(50, -8.2,
            "Any current that flows between two of these pins — a second supply return, a scope ground clip,\n"
            "a shared return between the two drivers — drops I·R + L·di/dt along the node itself.",
            ha="center", fontsize=7.8, color=ORANGE)

    ax.text(4.5, 24,
            "Measured:\nr = 0.92–0.97,\nzero lag,\nall four pins,\nboth drivers",
            ha="center", va="center", fontsize=8, fontweight="bold", color="#8a1c2b",
            bbox=dict(fc="#fdeae9", ec="#8a1c2b", lw=1.2, boxstyle="round,pad=0.45"))
    ax.text(95, 24,
            "LD10CHA spec:\n22 µA RMS\nat 100 kHz\n= 5.5 µV\non I MON\n\nobserved 92 mV\n= 17 000×",
            ha="center", va="center", fontsize=7.6, fontweight="bold", color=GREEN,
            bbox=dict(fc="#eaf5ee", ec=GREEN, lw=1.2, boxstyle="round,pad=0.45"))

    fig.savefig(os.path.join(FIGS, "ground-topology.png"), bbox_inches="tight")
    plt.close(fig)


board_map()
ground_topology()
print("wrote figures/board-map.png")
print("wrote figures/ground-topology.png")
