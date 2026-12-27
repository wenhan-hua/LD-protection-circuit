# Why is SET MON as noisy as I MON?

The premise is right: SET MON depends only on the SET trimpot and MOD INPUT, both of which
we measured and both of which are clean. That is exactly what makes this answerable — and
the answer is that **the noise is not in either signal path**.

## The measurement that settles it

The 4-channel capture has SET MON and I MON of **both** drivers at once. Cross-correlating
the envelopes:

| Pair | r | Lag |
|---|---|---|
| SET MON ↔ I MON, same driver | 0.93 / 0.95 | 0 |
| SET MON ↔ SET MON, *different drivers* | 0.97 | 0 |
| I MON ↔ I MON, *different drivers* | 0.92 | 0 |

**All six pairs: r = 0.92–0.97, every one peaking at zero lag**, within one 200 ns sample.

It is **one event, hitting all four pins simultaneously, across two separate drivers.** Two
independent signal paths — in two independent boxes — cannot pick up the same disturbance at
the same frequency, the same phase and the same instant. The noise must enter through
something they share.

They share exactly three things:

1. **The ground / reference** the monitor buffers sit on
2. **The supply rails**
3. **The cable bundle and the scope**

Nothing else is common to both. The setpoint chain is innocent, and so is the sense
resistor.

## The board says the same thing

From the datasheet pin descriptions (p. 4), stated twice:

> **J1:4 GND** — "Used for high current return. *This pin is internally connected to pin
> J5:2.*"

And J2:2, J2:6, J3:4 and J5:2 each carry the warning "*Not to be used for high current
return*".

**There is one ground node on this board, brought out on five pins.** The split is a Kelvin
partition — it exists so the load current flows only through J1:4 and the monitor reference
stays quiet. SET MON, I MON, LIM MON and P MON are four independent buffers, but all four are
measured *against that one node*. Any current flowing between two of the five pins drops
I·R + L·di/dt along the node itself, and that appears on every monitor at once, same sign,
same instant.

## What the as-built wiring shows

Checked against the enclosure photo and the as-built description (2026-12-27):

**Correct:** both monitor BNC returns land on **J3:4**, the pin the datasheet designates
"the ground reference for the monitors on connector J3". That is exactly right, and it means
the monitor readout reference is *not* the fault.

**The fault is an external GND–GND jumper between J5 and J2.** Those two pins are already
one node inside the module, so the wire adds a second, parallel path — a closed loop around
the internal copper. Current then divides between the two paths in inverse proportion to
impedance, and at 58 kHz that is set by inductance, not resistance.

Why this particular pair is the worst one on the board:

- **J5:2 is internally connected to J1:4** — the high-current return. One end of the jumper
  therefore hangs off the dirtiest node on the board.
- **J2:2 is the modulation reference.** MOD INPUT is not a passive pin: it is a live command
  input that *sums with the trimpot*, at **2 A/V**.

So the disturbance does not merely corrupt the readout — it is injected as a **real current
command**:

> SET = trimpot + 2 A/V × [ V(J2:1) − V(J2:2) ]

50 mV on J2:2 is a 100 mA command. The setpoint genuinely moves; SET MON is reporting it
honestly.

**The datasheet concedes the mechanism itself.** JP1 shorts MOD INPUT to GND (J2:1–J2:2) and
is specified to *"minimize output current noise"*. Shorting an unused input to its own
reference can only reduce *output current* noise if that path carries gain. External
modulation requires JP1 removed, so the configuration we need is the exposed one.

**Second loop: the BNC bulkheads.** Three panel feedthroughs carry MOD INPUT, SET MON and
I MON. If the shells are bonded to the aluminium case, circuit ground touches the chassis at
three points landing on three *different* board GND pins, and the case becomes a parallel
conductor bridging them. Isolated bulkheads leave one path and no loop.

This predicts everything we see: one event, zero lag, all four monitor pins, **both drivers**
(wired identically), only while conducting, and nothing when probing the expt-ctrl box
directly, where probe ground and source ground sit together.

A further check points the same way: SET MON / I MON = **2.0× rms on the bottom driver and
2.1× on the top** — the same fixed ratio, reproduced on an independent driver. That is one
disturbance seen through two different coupling factors, not two noise sources.

## So what does "noisy SET MON" actually mean

The monitor outputs are referenced to the **driver's signal ground**. The scope references
them to **earth**. What we are plotting is the difference between those two, and it lands on
every monitor pin equally — which is precisely what the correlation shows.

This also explains why probing expt ctrl directly looked clean. That was a different node
with a different ground path: at the box output, probe ground and source ground sit
together. At the driver's monitor terminal, the loop encloses the driver, its supply, the
expt-ctrl box and the scope.

The board photos support this. There is **no inductor or transformer anywhere on the
LD10CHA** — it is a linear driver and has no 58 kHz of its own. Whatever is at 58 kHz was
made somewhere else and conducted in.

## One more sanity check

The LD10CHA's own specified noise is **22 µA RMS at 100 kHz** (datasheet p. 6) — **5.5 µV**
on I MON. We see 92 mV, about **17 000×** the driver's entire rated output noise.

Also worth knowing: **JP1** ties MOD INPUT to GND, and the datasheet says fitting it
"minimizes output current noise". External modulation requires removing it, so the
configuration we need is the noisier one by design, and MOD INPUT is a 2.5 kΩ node on a long
unshielded lead. That does not explain the zero-lag coincidence, but it is a second reason to
use shielded twisted pair for the command.

## Why this is good news, not bad

If the setpoint really were moving by 368 mA, the field would be moving. It is not: at
58 kHz a 3.8 mH coil is **1.38 kΩ**, so from a 12 V rail the current cannot ripple by more
than **8.7 mA**. The field is stable to better than 0.8 %. The problem is that we **cannot
read the monitors**, not that the current is bad.

## Next, in this order

**Power down before touching any ground wire.** Opening a return path while coil current is
flowing produces an inductive kick, and no output clamp is fitted yet.

- [ ] **Remove the J5–J2 GND jumper.** The pins are internally connected, so nothing is disconnected by removing it
- [ ] **Continuity: BNC shell ↔ case.** Isolated is what we want. If bonded, fit shoulder washers or isolated bulkheads
- [ ] **Count the circuit-ground-to-case contacts and reduce them to exactly one**, taken at the V+ supply return
- [ ] **Re-measure SET MON and I MON** at identical scope settings; keep before/after screenshots
- [ ] **Measure differentially** — CH1 − CH2 with two matched probes, tips on SET MON and J3:4. Whatever survives is real; whatever cancels was common-mode
- [ ] **AC-couple V+ and the +5 V control rail**, 20 mV/div. 58 kHz on a rail means it is conducted and the culprit is a supply
- [ ] **Unpowered continuity:** driver A J1:4 ↔ driver B J1:4, all cables off — **must be open**

**Standing rule: never wire two board GND pins to each other externally.** The module already
joins them internally as a Kelvin partition; every external link undoes that design.

The fix is topology, not filtering. **Never put a capacitor across the coil** — it tanks with
the winding and can push the loop into oscillation.
