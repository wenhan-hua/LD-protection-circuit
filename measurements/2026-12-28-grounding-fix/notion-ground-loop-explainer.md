# Why earth gets connected in exactly ONE place

## The thing that confuses everyone

The LD10CHA has **one ground**. It is brought out on five pins — J1:4, J2:2, J2:6, J3:4,
J5:2 — but inside the board they are all the same piece of copper. You cannot separate
them, and you don't need to.

So the question is **not** "which GND is the real one?"

The question is: **how many separate paths run from that ground to earth?**

- **Two or more paths → you have a loop → noise.**
- **Exactly one path → no loop.**

---

## BEFORE — two earth connections

```
   J1:4 ─────── G  (one ground node inside the board) ─────── J5:2
     │                                                          │
   wire A                                                    wire B
     │                                                          │
 [ 12 V supply ]                                       [ 5 V supply ]
     │                                                          │
     │  (−) tied to earth                    (−) tied to earth  │
     │                                                          │
     └──────────────── EARTH / rack ground ─────────────────────┘

                      ↑  the loop closes here  ↑
```

Both supplies tie their negative terminal to earth inside the box. That gives two ways from
the board's ground to earth. Together with the board's own copper, they close a ring.

---

## AFTER — one earth connection

```
   J1:4 ─────── G  (exactly the same, nothing changed) ─────── J5:2
     │                                                           │
   wire A                                                     wire B
     │                                                           │
 [ 12 V supply ]                                        [ 5 V supply ]
     │                                                           │
     │  (−) tied to earth                   (−) NOT tied to earth
     │                                              (strap removed)
     │
     └──────── EARTH / rack ground      ← the only path
```

---

## The whole point

**G is identical in both pictures. Nothing inside the board changed.** The only difference
is how many paths lead from it to earth.

> **Analogy.** Two points on one piece of wire are obviously the same node. But run a long
> cable from each point down to earth, and you have built a loop — made of
> [the wire] + [cable 1] + [earth] + [cable 2]. Cut one cable and the loop is gone. The
> wire itself never changed.

## Why the loop hurts *us* in particular

A loop behaves like an antenna: switching noise nearby drives a current around it. To get
from J5:2 to J1:4, that current has to flow **through the board's ground copper** — and
that copper is the zero reference for SET MON, I MON, LIM MON and P MON.

So the noise appears on **every monitor at the same instant**. Which is exactly what we
measured on 12/23: all channel pairs correlated, every one at zero time lag.

## The rule

> Circuit ground should touch earth in **exactly one place**, and that place is
> **J1:4 — the GND next to V+** — the only pin the datasheet permits to carry current.

Everything else must not add a second path: the 5 V supply, the enclosure, BNC shells, the
scope.

## Three practical notes

- A **2-prong wall adapter has no earth pin at all**, so it is already floating. There is
  nothing to remove.
- If a supply **cannot** be floated, don't fight it — **delete the second supply**. Generate
  the 5 V locally from the 12 V rail with a small linear regulator. One supply = one earth =
  no loop, permanently, with nothing for anyone to accidentally undo.
- **The scope counts too.** Its ground clip is an earth connection. Clip it to the board and
  it becomes path number two. Measure differentially instead.
