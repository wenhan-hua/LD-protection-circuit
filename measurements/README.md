# Measurements

Bench sessions. One folder per session, named `<date>-<topic>`, each holding the raw
instrument files, the script that analyses them, and the figures that come out.

Nothing here is design. The design lives in [../docs/](../docs/); these folders are the
evidence it has to answer to, and they are the reason several numbers in `docs/` now carry
corrections.

| Session | What it established |
|---|---|
| [2026-12-23-driver-noise/](2026-12-23-driver-noise/) | The 11 Hz distortion was the **wall adapter** — fixed by bench supplies. Found instead a **58 kHz spike train on every monitor pin** (not coil current: 42× the physical ceiling) and **one coil the driver cannot control at all** |
| [2026-12-28-grounding-fix/](2026-12-28-grounding-fix/) | Earth bonded to **J1:4 only**, then a **clean 5 V** on top, against an unchanged control: **7.0× quieter on I MON**, 3.8× overall, SET↔I MON correlation +0.24 → +0.02. **Grounding did 5.5× of it, the clean supply 1.3×.** Confounded by a different scope on the control; the intended SET/I swap control did not take effect |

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
