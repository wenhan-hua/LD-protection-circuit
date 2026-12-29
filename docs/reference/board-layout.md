# LDxCHA board layout, and what it says about the monitor noise

Reconstructed 2026-12-26 from the bench photographs in
[measurements/2026-12-23-driver-noise/data/photos/](../../measurements/2026-12-23-driver-noise/data/photos/)
cross-checked against the **LDxCHA series datasheet (2024)** — Figure 1, Figure 2,
Table 1 (p. 4) and Table 3 (p. 5).

Figures: [board-map.png](../../figures/board-map.png) ·
[ground-topology.png](../../figures/ground-topology.png) ·
script: [draw_board_map.py](../../scripts/draw_board_map.py)

---

## ⚠️ What the photographs can and cannot give

Read this before trusting anything below.

**They can give** — connector identification and position, which parts are fitted, component
types and packages, readable designators, and the one structural fact that matters most
(below).

**They cannot give a netlist or a trace map, and nothing here is traced from pixels.** Three
reasons, all fatal:

1. **The board is assembled on both sides.** `R68`, `R83` and `FB1` appear in both
   photographs, and designators are unique per board — so these are two sides of one PCB, not
   two units. Each photograph therefore hides the routing of the side facing away.
2. **Most copper is under a component or on an inner layer.** The whole centre of the board
   is covered by ICs, electrolytics and the TO-220.
3. **Oblique angle and specular glare.** Most SMD markings are unreadable, and apparent trace
   continuity across a highlight cannot be trusted.

So the pin assignments below are **the datasheet's**, not a photographic reading. The
photographs confirm the physical placement and that the connectors match.

**A third photograph (2026-12-27) is different in kind.** `ld10cha-enclosure-wiring.jpg`
shows the whole assembly inside its enclosure, and *external* wiring between screw terminals
and panel connectors is the one thing a camera reads well: it is all on the surface. Even
there, screw-by-screw assignment on the 6-way `J2` is not reliably readable, so the as-built
table below rests on the bench description, with the photograph as corroboration.

> If a real connectivity map is ever needed, it takes a multimeter, not a camera: 20 minutes
> of continuity checks from the terminal blocks with the board unpowered gives the ground
> topology exactly, which is the part that matters here. See "The measurement" below.

---

## Connector map — from the datasheet, confirmed against the photographs

| Connector | Pins | Assignment |
|---|---|---|
| **J1** — power + output | 4 | 1 `LDC` → coil · 2 `LDA` (internally tied to V+) · 3 `V+` · 4 **`GND` — "Used for high current return"** |
| **J2** — modulation + status | 6 | 1 `MOD INPUT` · 2 `GND` (mod ref) · 3 `ENABLE` · 4 `LIM MON` · 5 `LD STATUS` · 6 `GND` (status ref) |
| **J3** — monitors | 4 | 1 `SET MON` · 2 `I MON` · 3 `P MON` · 4 `GND` (monitor ref) |
| **J4** — photodiode | 2 | 1 `PDC` · 2 `PDA` |
| **J5** — control electronics | 2 | 1 `+5V` · 2 `GND` (+5 V ref) |

Jumpers: **JP1** = MOD INPUT→GND (J2:1–J2:2) · **JP2** = V+→+5V (J1:3–J5:1) ·
**JP3** = PDC→LDA (J4:1–J1:2).
Switches: **S1** = operating mode CC/CP · **S2** = photodiode range (silkscreen `RPD1/2/3`).
Trimpots: **SET** (blue, 1 kΩ) and **LIM** (beige, 2 kΩ).

### Read off the photographs

- **Screw** terminal blocks, so this is **Revision B** (the datasheet notes Revision A used
  spring-loaded blocks).
- Both DIP switches are 3-position `SDA03` parts. **Positions are not legible at this angle —
  do not take mode or PD range from the photo, read the switches on the bench.**
- **There is no inductor and no transformer anywhere on either side.** Only a TO-220 pass
  element, a power device on a small raised daughter card, op-amps, three 100 µF
  electrolytics and 4.7 µF/10 V parts. The LDxCHA is a linear driver and **cannot generate
  58 kHz**.
- The two board photographs show the bare PCB on standoffs. **The 2026-12-27 enclosure
  photograph supersedes that reading**: in service the driver is mounted on its heatsink
  inside an aluminium case, with three panel BNC bulkheads for MOD INPUT, SET MON and I MON.
- Two axial devices with heavy tinned leads are soldered in free air between the `J1` output
  screws and the panel feedthroughs — consistent with a series diode + TVS pair already
  fitted. **Unconfirmed**; the markings are not readable. Verify on the bench before assuming
  the output is clamped.

---

## The structural fact that answers the question

The datasheet states it twice, in two separate pin descriptions on p. 4:

> **J1:4 GND** — "Used for high current return. **This pin is internally connected to pin
> J5:2.**"
>
> **J5:2 GND** — "This pin is the ground reference for +5V. Not to be used for high current
> return. **This pin is internally connected to pin J1:4.**"

And every other ground pin carries the same warning:

| Pin | Datasheet wording |
|---|---|
| J1:4 | "Used for high current return" |
| J2:2 | "ground reference for modulation. **Not to be used for high current return**" |
| J2:6 | "ground reference for ENABLE, LIM MON, and LD STATUS. **Not to be used for high current return**" |
| J3:4 | "ground reference for the monitors on connector J3. **Not to be used for high current return**" |
| J5:2 | "ground reference for +5V. **Not to be used for high current return**" |

**There is one ground node on this board, brought out on five pins.** The split is a Kelvin
partition: it exists so that the load current flows *only* through J1:4, leaving the other
four pins as quiet taps on the same copper. The four warnings are the manufacturer telling
you that the board's monitor accuracy depends on the user keeping current out of those pins.

### Why that makes SET MON noisy

`SET MON`, `I MON`, `LIM MON` and `P MON` are four independent buffers — but all four are
measured **against that one node**. So:

> Any current flowing between two of the five ground pins drops **I·R + L·di/dt** along the
> node itself, and that drop appears on **every monitor output at once, with the same sign
> and the same timing.**

Which is exactly what the 2026-12-23 data shows: envelope cross-correlation **r = 0.92–0.97
on all six channel pairs, every one peaking at zero lag**, across two different drivers. See
[analysis/monitor-noise.md](../analysis/monitor-noise.md).

### As built — confirmed 2026-12-27

A third photograph (`data/photos/ld10cha-enclosure-wiring.jpg`) shows the driver installed in
an aluminium enclosure with three panel BNC bulkheads on one wall. Combined with the
as-built description from the bench:

| Connection | Verdict |
|---|---|
| SET MON → `J3:1`, I MON → `J3:2`, **both BNC returns → `J3:4`** | ✅ **correct** — `J3:4` is "the ground reference for the monitors on connector J3" |
| MOD INPUT → `J2:1`, return → `J2:2` | ✅ correct |
| Supply A → `J1:3` / `J1:4`, supply B → `J5:1` / `J5:2` | ✅ required (V+ = 12 V, and `J5:1` is limited to 5.5 V, so JP2 must stay out) |
| **External GND–GND jumper, `J5` ↔ `J2`** | ❌ **this is the fault** |
| One ground wire bonded to the enclosure | ⚠️ depends on whether the BNC shells are already bonded — see below |

**Why the J5–J2 jumper is the worst pair on the board.** Those pins are already one node
inside the module, so the wire adds a parallel path and closes a loop around the internal
copper; return current then divides between the two in inverse proportion to impedance, which
at 58 kHz means inductance, not resistance. And:

- **`J5:2` is internally connected to `J1:4`** — the high-current return. One end of the
  jumper hangs off the dirtiest node on the board.
- **`J2:2` is the modulation reference**, and MOD INPUT is a *live* command input that sums
  with the trimpot at **2 A/V**:
  > `SET = trimpot + 2 A/V × [ V(J2:1) − V(J2:2) ]`

  50 mV of noise on `J2:2` is a **100 mA current command**. The setpoint genuinely moves —
  SET MON is reporting it honestly, and this is not only a readout artefact.

**The datasheet concedes the mechanism.** `JP1` shorts MOD INPUT to GND (`J2:1`–`J2:2`) and
Table 3 says fitting it *"minimizes output current noise"*. Shorting an unused input to its
own reference can only reduce **output current** noise if that path carries gain. External
modulation requires `JP1` removed, so the configuration we need is the exposed one.

**Second loop — the BNC bulkheads.** If the three shells are bonded to the aluminium panel,
circuit ground touches the chassis at three points that land on three *different* board GND
pins, and the case becomes a parallel conductor bridging them. Isolated bulkheads (or
shoulder washers) leave one path and no loop. **Measure shell ↔ case before anything else.**

**Standing rule:** never wire two board GND pins to each other externally. The module already
joins them internally as a Kelvin partition; every external link undoes that design.

### The supply-return loop, which is unavoidable

The bench note records *"using bench power supply for control power for bottom coil"* — so
**JP2 is removed and two separate supplies are in use**:

- Supply A → `J1:3` (V+), returning through `J1:4`
- Supply B → `J5:1` (+5 V), returning through `J5:2`
- and **J1:4 and J5:2 are the same node inside the board**

The two supply returns are therefore shorted together *on the PCB* — **confirmed by
continuity check 1 on 2026-12-28**. If both supplies are also earth-referenced — which bench
supplies normally are, but a 2-prong wall adapter is **not** — the loop closes:

> earth → supply A return → J1:4 → **internal ground node** → J5:2 → supply B return → earth

Any high-frequency content on either supply's return drives circulating current around that
loop, and the path runs straight through the copper the monitors use as their reference. Add
the scope's own earth via its ground clip and there is a second loop in parallel.

This predicts everything observed: one event, zero lag, all four monitor pins, **both
drivers** (they share the supplies), present only when the system is powered and conducting,
and invisible when probing the expt-ctrl box directly, where probe ground and source ground
sit together.

> **Status 2026-12-28.** The structural premise is now measured, not assumed: J1:4 and J5:2
> *are* one node. Whether the loop actually closes depends on check 5, which is unresolved.
> Independently, **the fix behaves as this section predicts**: LD10CHA 2 was rewired so earth
> touches circuit ground only at J1:4, and against an unchanged LD10CHA 1 it came out
> **5.5× quieter on I MON** with the SET↔I MON zero-lag correlation collapsing from +0.24 to
> +0.02 — i.e. the shared-ground term is gone. That comparison has a scope confound that has
> not been closed yet. See
> [measurements/2026-12-28-grounding-fix/](../../measurements/2026-12-28-grounding-fix/).

> **A second mechanism, if the 5 V really is a wall adapter.** A 2-prong adapter is a
> *floating switch-mode converter*, and small flybacks run at 50–150 kHz — 58 kHz sits in
> that band. Two ways it couples without needing any earth loop: its 250 mA return crosses
> the internal ground node by design (J5:1 in, J5:2 out), and its transformer interwinding
> capacitance swings the whole board's ground against earth at the switching rate, which a
> single-ended scope reads directly as monitor noise. **Test: scope the adapter output
> AC-coupled at 20 mV/div, loaded.** If 58 kHz is there, replace it with a linear 5 V — or
> derive 5 V from the 12 V rail locally, which removes the second supply, the second earth
> path and the converter in one move.

### The sanity check that closes it

The datasheet's own noise spec for the LD10CHA (p. 6):

> **RMS noise current: 22 µA at 100 kHz**, at 500 mA output

At the 4 A/V monitor gain that is **5.5 µV** on I MON. We are looking at **92 mV** — about
**17 000×** the driver's entire specified output noise. Whatever is on those pins, the
driver's output stage did not make it.

---

## One more thing the datasheet says, and we are on the wrong side of it

**JP1** ties MOD INPUT to GND. Table 3, p. 5:

> "If installed, ties modulation input to ground, disabling modulation functionality **and
> minimizing output current noise**. Remove this jumper if external modulation is required.
> Unit ships with JP1 installed."

Using external modulation *requires* removing JP1, and the manufacturer says that is the
noisier configuration. MOD INPUT is a **2.5 kΩ** input — a moderately high-impedance node on
an unshielded, unenclosed board, now connected to a long lead running back to the
experiment-control rack.

That does not explain the zero-lag coincidence across both drivers, so it is not the main
mechanism. But it is a second, independent reason the command path deserves twisted,
shielded cable.

---

## The measurement — done 2026-12-27/28

Board unpowered, everything disconnected. DMM on continuity / low ohms.

| # | Check | Expect | **Result** |
|---|---|---|---|
| 1 | J1:4 ↔ J5:2 | **short** (datasheet says internally connected) | ✅ **short** — see the screw-terminal note below |
| 2 | J1:4 ↔ J2:2, J2:6, J3:4 | short, but **record the milliohms** | ✅ **0 Ω** on all three (milliohms not recorded) |
| 3 | J3:4 ↔ chassis / heatsink | expect open (the case is isolated) | ✅ **open** |
| 4 | Driver A J1:4 ↔ driver B J1:4, all cables unplugged | **must be open.** If not, the two drivers share a return | ⬜ not yet done |
| 5 | Each supply's return ↔ earth, at the supply | tells you which loops can close | ⚠️ **ambiguous — see below** |
| 6 | Scope probe ground ↔ earth | it is earthed — this is the third loop | ⬜ not yet done |

**Checks 1–3 confirm the structure this page predicted.** The five GND pins are one node;
the case is isolated from it. Nothing is damaged and nothing is wired unexpectedly.

> ⚠️ **Screw terminals read false-open.** Check 1 first came back **inf**, which would have
> meant a broken board. It was a probe-contact artefact: the clamp plate in these blocks is
> recessed, so a probe tip pushed into the throat may touch nothing. **Clamp a wire into the
> terminal and measure wire-to-wire.** Note the asymmetry — a loose screw can only
> manufacture a false *open*, never a false *short*, so the 0 Ω readings in check 2 were
> always trustworthy and did not need repeating.

**Check 5 is not settled.** A reading of 0 Ω from a supply's negative to earth means nothing
if the supplies are still connected to the board — the board's own J1:4↔J5:2 copper will
short them together and give 0 Ω regardless. **Check 5 must be done with the supplies
disconnected from the board.** There is also an open question about what the 5 V actually
is: the 2026-12-23 bench note says *"using bench power supply for control power"*, but a
later report says an ordinary 2-prong 5 V wall adapter. **These imply opposite conclusions**
— a bench supply is earth-referenced and closes the loop below, a 2-prong adapter has no
earth pin at all and cannot. Settle which it is before acting.

Check 4 is still worth doing, and bears on the undrivable bias coil — see
[analysis/undrivable-coil.md](../analysis/undrivable-coil.md), candidate 5.
