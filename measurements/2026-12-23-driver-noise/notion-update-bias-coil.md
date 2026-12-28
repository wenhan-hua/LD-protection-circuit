# The bias coil: the supply drops into CC

All coils got the same −1 → +1 V MOD INPUT sweep. Only this one breaks the driver, and the
moment it touches **LDA** the bench supply jumps from CV into **CC**.

**LDA is internally V+** (datasheet p. 4). So connecting the coil to LDA puts one end of the
winding straight on the rail, and for current to flow the far end must reach GND — not through
LDC. **There is an unintended low-resistance path from the far end of the winding to ground,
carrying current through neither the pass element nor the current sense.** The driver has not
lost control of the current; it cannot see it. That explains all four facts at once: instant
onset, immunity to swapping drivers, this coil only, and CC.

This **demotes compliance saturation** — that needs high R drawing *small* current; CC means
low R drawing *large* current. Both cannot be true, and CC is the harder evidence.

**Two candidates, both external:** a short to earthed metal (chamber, mount, shield, or the
enclosure, whose case is bonded to circuit ground), or a shared return bus reaching ground
through another coil.

**Check:** while in CC, `R_path = V_displayed / I_limit` (free). Then power down, disconnect
the coil, and ohm each lead → chamber/mount/enclosure and → every other coil's leads; both
should be open. ⚠️ Don't leave it in CC — if the return runs through the chamber, that is
unmetered current through the apparatus.
