# The bias coil: the supply drops into CC, which settles it

**New fact:** all coils were swept with the same −1 → +1 V MOD INPUT command. Only the small
bias coil breaks the driver — and the moment it touches **LDA**, the bench supply jumps out of
constant voltage into **constant current**.

That one fact is decisive.

## Why

**LDA is internally V+** (datasheet p. 4: "This pin is internally connected to V+"). So
connecting the coil to LDA puts one end of the winding directly on the rail. For current to
flow, the far end must reach GND — and it is *not* reaching it through LDC.

```
V+ ──┬── J1:3 ──────────────────────────── bench supply (+)
     └── J1:2 LDA ──[ coil ]──▶ ??? ──▶ GND ── bench supply (−)
                                 │
                                 └── the pass element and the current sense
                                     are nowhere in this loop
```

**There is an unintended conductive path from the far end of the winding to ground.** The
driver has not lost control of the current — it cannot see the current at all.

| Observed | Explained by |
|---|---|
| Happens the instant it is connected | Connecting closes the loop |
| Swapping drivers changes nothing | The fault is on the load side |
| Only this one coil | Only this one has the path |
| Supply in CC | Low-resistance path, current above the limit |

CV is the correct mode: in normal operation the LDxCHA is the only thing metering current.

## This demotes compliance saturation

|  | Needs | Current |
|---|---|---|
| Compliance saturation | **high** R | **small** |
| Supply in CC | **low** R | **large** |

Both cannot be true, and CC is the harder evidence. The earlier "many turns → high R → hits
the V+ − 2 V ceiling" reasoning assumed this coil draws *little* current. It draws a lot.

## Two candidates, both external to the driver

1. **A short from the winding or its leads to earthed metal** — chamber, mount, shield, or the
   enclosure itself, whose case is bonded to circuit ground.
2. **The far end sitting on a shared return bus** that reaches ground through another coil.

## Measurements

**Free, right now, while the supply is in CC:** read its voltage display.
`R_path = V_displayed / I_limit`. A few Ω = hard short; tens of Ω = leakage.

> ⚠️ Do not leave the supply in CC. If the return runs through the chamber or a mount, that is
> unmetered current through the apparatus, bypassing every protection in this project.

**Powered down, coil fully disconnected from the driver:**

| Probe | Expect | If not |
|---|---|---|
| Each lead → chamber / mount / enclosure | **open, >10 MΩ** | candidate 1 confirmed |
| Each lead → every other coil's leads | **open** | candidate 2 confirmed |
| Lead → lead | the winding's R | near 0 Ω = shorted turns |

The first two readings almost certainly close this out.

## One consequence worth noting

If it is a short to the chamber, the path exists whenever *any* coil is energised — the others
just never put V+ straight across it, so they never tripped CC. **The same short may be the
third ground loop behind the 58 kHz monitor noise.** Fix this before pulling the J5–J2 jumper:
it is both a fault and a safety issue.
