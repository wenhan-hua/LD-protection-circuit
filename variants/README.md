# Variants

Self-contained "what if" studies. Each folder changes **one** parameter of the main design,
recomputes everything that parameter touches, and compares against the baseline in
[../docs/design-summary.md](../docs/design-summary.md).

Nothing here is the design. The baseline is, and it stays in `docs/`.

| Variant | Question | Verdict |
|---|---|---|
| [cable-0r3/](cable-0r3/) | What if the cable resistance were 0.3 Ω instead of 0.8 Ω? | **Don't fit it** — the driver runs 3.1 W hotter, 108% of its no-airflow rating, and ramp-down doesn't change at all |

Each folder holds its own script, figures and captured output, and regenerates with the
repository's shared `.venv`.
