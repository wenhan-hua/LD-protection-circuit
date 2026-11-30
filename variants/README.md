# Variants

Self-contained "what if" studies. Each study changes **one** parameter of the main design,
recomputes everything that parameter touches, and compares against the baseline in
[../docs/design-summary.md](../docs/design-summary.md).

Nothing here is the design. The baseline is, and it stays in `docs/`.

| Study | Question | Verdict |
|---|---|---|
| [cable-resistance/](cable-resistance/) | How much does the resistance of the cables between the driver and the coil matter? One folder per value: [r-0r80/](cable-resistance/r-0r80/) (measured baseline) and [r-0r30/](cable-resistance/r-0r30/) | **Don't re-cable** — lower cable resistance moves 3.1 W out of the copper and into the driver, taking it to 108 % of its no-airflow rating, and ramp-down doesn't change at all |

Each study holds its own script, figures and captured output, and regenerates with the
repository's shared `.venv`. A study that sweeps one parameter keeps **one folder per value**
of it, so cases sit side by side and a new one is cheap to add — see the study's own README for
how.
