# Measurements

Bench sessions. One folder per session, named `<date>-<topic>`, each holding the raw
instrument files, the script that analyses them, and the figures that come out.

Nothing here is design. The design lives in [../docs/](../docs/); these folders are the
evidence it has to answer to, and they are the reason several numbers in `docs/` now carry
corrections.

| Session | What it established |
|---|---|
| [2026-12-23-driver-noise/](2026-12-23-driver-noise/) | The 11 Hz distortion was the **wall adapter** — fixed by bench supplies. Found instead a **58 kHz spike train on every monitor pin** (not coil current: 42× the physical ceiling) and **one coil the driver cannot control at all** |
| [2026-12-28-grounding-fix/](2026-12-28-grounding-fix/) | **The 58 kHz spike train is gone** — killed by bonding earth to **J1:4 only**, and already absent with the adapter still fitted, so it was the grounding and not the supply. SET MON 92 → 14 mV pk-pk. A clean 5 V adds 2× on SET MON but **nothing** on I MON, which is now dominated by a separate ~100–160 kHz line that predates both fixes |
| [2026-12-28-final-characterization/](2026-12-28-final-characterization/) | **All four coils at once.** The 58 kHz is gone on every one of them — closed. The **bias shim coil fault was scratched enamel**, not inductance. Three coils sit at the scope's 4 mV resolution floor. **LD5CHA 2 is oscillating at 346 kHz**, 320× its floor and 99 % of that channel's noise power — but ≲1 mA of real current by the inductive ceiling. **The qubit-relevant band (DC–4 kHz) has still never been measured on any coil** |

## Conventions

```
<date>-<topic>/
  README.md        the session: what was done, the transcript, what it showed
  data/            RAW instrument output, never edited
    screenshots/   scope captures as saved by the instrument
  analyze_*.py     the analysis, re-runnable from the repository's shared .venv
  figures/         generated — safe to delete and regenerate
  outputs/         captured script output, so docs can cite exact numbers
```

- **`data/` is immutable.** If a file needs cleaning, the script cleans it on the way in.
- **Keep a local copy of everything**, including what came from a lab notebook. Notion
  attachment URLs are signed and expire; a link is not an archive.
- **Write down the instrument's own settings** — sample rate, timebase, probe attenuation,
  coupling, channel assignment. The 2026-12-23 records are the scope's *screen* export,
  decimated to 5 MS/s, and that one fact bounds what can be concluded from them.
- Record what was *not* measured as plainly as what was.
