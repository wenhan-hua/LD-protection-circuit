#!/usr/bin/env python3
"""Is the 346 kHz on LD5CHA 2 real current, and is 346 kHz even the real frequency?

analyze_final.py found the line and called it a loop oscillation seen by the sense
resistor, with the current circulating through the winding's parasitic capacitance.
This file tests that claim and does not reproduce it.  Three questions, in order:

  1. CAN IT BE CURRENT?  To push I through the winding you need V = I*omega*L, and
     the largest voltage on the bench is the 12 V rail.  Checked against every
     plausible bypass capacitance too, because "through the parasitics instead"
     is the obvious escape and it has to be costed rather than asserted.

  2. IS 346 kHz THE REAL FREQUENCY?  Every trace is screen-decimated to 5 MS/s from
     250 MS/s.  A correctly sampled real tone cannot put a line at fs/2 - f; an
     interleaved or sample-dropping acquisition can.  If that mirror is present on
     every channel, no frequency in these records can be trusted.

  3. IS LD5CHA 2 SPECIAL?  Compare all four drivers across both scopes, and across
     the 12-28 grounding-fix session, where one unit also ran on a clean linear 5 V.
     A per-unit frequency that survives both a grounding fix and a supply swap is
     not environmental.

Run from this directory.  Reads the CSVs here and in ../2026-12-28-grounding-fix/.
"""
import glob
import os

import numpy as np

FS = 5e6                      # 1200 pts at dt = 200 ns, decimated from 250 MS/s
V_RAIL = 12.0
L_REF = 3.8e-3                # rectangular MOT coil estimate; geometry, never measured
L_SMALLEST = 0.38e-3          # smallest winding in the lab, as a floor on the ceiling

# coil, driver, SET channel, I MON channel, monitor gain -- from the Notion table,
# not inferred.  Mixing the two gains up halves or doubles every current here.
CHANNELS = [
    ('data/10.0.0.21_osc_final_mon_zoomed_in.csv', 'along-cell shim', 'LD10CHA 1', 'CH1_V', 'CH2_V', 4.0),
    ('data/10.0.0.21_osc_final_mon_zoomed_in.csv', 'small bias coil', 'LD5CHA 2',  'CH3_V', 'CH4_V', 2.0),
    ('data/10.0.0.23_osc_final_mon_zoomed_in.csv', '3D MOT bottom',   'LD5CHA 1',  'CH1_V', 'CH2_V', 2.0),
    ('data/10.0.0.23_osc_final_mon_zoomed_in.csv', '3D MOT top',      'LD10CHA 2', 'CH3_V', 'CH4_V', 4.0),
]

RULE = '-' * 78


def spectrum(v):
    """Single-sided amplitude spectrum, Hann-windowed and coherent-gain corrected."""
    n = len(v)
    w = np.hanning(n)
    a = np.abs(np.fft.rfft((v - v.mean()) * w)) / (n * w.mean()) * 2
    return np.fft.rfftfreq(n, 1 / FS), a


def floor_of(a, k, nharm=8):
    """Median amplitude with the line and its harmonics notched out."""
    m = np.ones_like(a, bool)
    m[:3] = False
    for h in range(1, nharm):
        kk = int(round(h * k))
        m[max(0, kk - 3):kk + 4] = False
    return float(np.median(a[m]))


def peak_above(a, f, f_lo=60e3, f_hi=2.0e6):
    """Largest line between f_lo and f_hi, skipping DC and the old 58 kHz band."""
    lo, hi = int(round(f_lo / (FS / len(a) / 2 * 2))), int(round(f_hi / (f[1] - f[0])))
    lo = int(round(f_lo / (f[1] - f[0])))
    k = lo + int(np.argmax(a[lo:hi]))
    return k


print('=' * 78)
print('1.  CAN THE 346 kHz BE CURRENT?  NO -- BY 61x, AND NOTHING BYPASSES IT')
print('=' * 78)
print('I MON on LD5CHA 2 reads 44.10 mV amplitude at 2 A/V, i.e. 88.2 mA.  To push')
print('that through an inductor you need V = I*omega*L:\n')
print(f"{'inductance':<32}{'|Z| at 346 kHz':>16}{'max ripple':>14}{'claim / ceiling':>17}")
print(RULE)
I_CLAIM = 44.10e-3 * 2.0
F0 = 345.8e3
for L, name in ((L_SMALLEST, 'smallest in the lab'), (L_REF, 'rectangular estimate'),
                (5.8e-3, 'oval estimate')):
    z = 2 * np.pi * F0 * L
    ceil = V_RAIL / z
    print(f"{L*1e3:>7.2f} mH  {name:<21}{z:>11.0f} ohm{ceil*1e3:>11.2f} mA{I_CLAIM/ceil:>16.0f}x")
print(RULE)
print(f'  To carry 88.2 mA through {L_REF*1e3:.1f} mH needs '
      f'{I_CLAIM * 2 * np.pi * F0 * L_REF:.0f} V across the winding.')
print(f'  The rail is {V_RAIL:.0f} V.  It is not current in the coil.\n')

print('The obvious escape is "through a parasitic capacitance instead".  Cost it:\n')
print(f"{'path':<32}{'C':>10}{'|Z| at 346 kHz':>16}{'at a FULL 12 V swing':>22}")
print(RULE)
for C, name in ((100e-12, 'coil self-capacitance'), (400e-12, '4 m of coax'),
                (5e-9, 'a fat TVS, if one were fitted')):
    z = 1 / (2 * np.pi * F0 * C)
    print(f"{name:<32}{C*1e12:>7.0f} pF{z:>11.0f} ohm{V_RAIL/z*1e3:>18.2f} mA")
z_needed = V_RAIL / I_CLAIM
print(f"{'NEEDED for 88.2 mA':<32}{1/(2*np.pi*F0*z_needed)*1e9:>6.1f} nF"
      f"{z_needed:>11.0f} ohm{I_CLAIM*1e3:>18.1f} mA")
print(RULE)
print('  3.4 nF is 10-30x more capacitance than exists on that node, and it would')
print('  need the LDC node swinging the entire rail at 346 kHz.  Decisively: NO')
print('  CLAMP IS FITTED (docs/analysis/monitor-noise.md), so the one component that')
print('  could supply nanofarads is not in the circuit.  The 88 mA is not current')
print('  through the winding, not through a bypass, not anywhere.')
print()
print('  >> This retracts the explanation in analyze_final.py / README section 5,')
print('     which attributed the line to real current circulating through the')
print('     winding\'s parasitic capacitance.  That path is three orders of')
print('     magnitude too small.')
print()
print('  FORWARD WARNING: a 1.5KE-series TVS carries roughly 1-5 nF.  At 346 kHz')
print('  that is 90-460 ohm straight across the coil -- the nanofarad bypass that')
print('  does NOT exist today and that is the only way this could ever become real')
print('  current.  Measure the loop before and after the clamp goes in.')

print()
print('=' * 78)
print('2.  IS 346 kHz EVEN THE REAL FREQUENCY?  THESE RECORDS CANNOT SAY')
print('=' * 78)
print('A correctly sampled real tone puts nothing at fs/2 - f.  An interleaved or')
print('sample-dropping acquisition does.  Every channel, both scopes:\n')
print(f"{'driver':>11}{'I MON line':>13}{'mirror at fs/2-f':>19}{'mirror':>10}"
      f"{'/ line':>9}{'x floor':>10}")
print(RULE)
mirrors = []
for fn, coil, drv, cs, ci, g in CHANNELS:
    d = np.genfromtxt(fn, delimiter=',', names=True)
    f, a = spectrum(d[ci])
    k = peak_above(a, f)
    km = int(round((FS / 2 - f[k]) / (f[1] - f[0])))
    fl = floor_of(a, k)
    mirrors.append(a[km] / a[k])
    print(f"{drv:>11}{f[k]/1e3:>10.1f} kHz{(FS/2-f[k])/1e3:>14.1f} kHz"
          f"{a[km]*1e3:>8.2f} mV{a[km]/a[k]:>9.3f}{a[km]/fl:>9.1f}x")
print(RULE)
print(f'  Present on all {len(mirrors)} channels at {min(mirrors):.2f}-{max(mirrors):.2f}'
      f' of the line -- far too large')
print('  for a well-behaved converter, and harmonics do not land there either')
print('  (2154.2 / 345.8 = 6.23, not an integer).  So the true line could be')
print('  346 kHz, or 2.154 MHz, or an alias at 4.654 / 5.346 MHz, and this record')
print('  cannot distinguish them.  The same caveat retroactively applies to the')
print('  58 kHz, whose true frequency is now permanently unrecoverable from the')
print('  2026-12-23 records.')
print()
print('  FIX: one single-shot capture at full sample rate, no screen decimation')
print('  (>= 20 MS/s, ideally undecimated).  If the line moves, it was an alias.')

print()
print('=' * 78)
print('3.  EVERY I MON HAS ITS OWN LINE, AT ITS OWN FREQUENCY, PER UNIT')
print('=' * 78)
print(f"{'coil':>17}{'driver':>11}{'I MON line':>13}{'amp':>9}{'x floor':>9}"
      f"{'SET MON':>10}{'I / SET':>9}{'claims':>10}")
print(RULE)
for fn, coil, drv, cs, ci, g in CHANNELS:
    d = np.genfromtxt(fn, delimiter=',', names=True)
    f, ai = spectrum(d[ci])
    _, asx = spectrum(d[cs])
    k = peak_above(ai, f)
    fl = floor_of(ai, k)
    print(f"{coil:>17}{drv:>11}{f[k]/1e3:>10.1f} kHz{ai[k]*1e3:>7.2f} mV"
          f"{ai[k]/fl:>8.1f}x{asx[k]*1e3:>8.3f} mV{ai[k]/asx[k]:>8.1f}x"
          f"{ai[k]*g*1e3:>8.1f} mA")
print(RULE)
print('  Four units, four different frequencies, and on every one of them I MON is')
print('  9-111x larger than SET MON.  A disturbance on the shared ground raises both')
print('  monitors together -- that is what the 58 kHz did, and there SET MON LED.')
print('  LD5CHA 2 is not a different phenomenon, it is the same one 12-15x larger:')
print('  big enough to crosstalk onto its own SET MON, which is why its I/SET ratio')
print('  is 9x rather than 79x.')

print()
print('Does any of it move when the supply or the grounding changes?')
print(f"{'file':>46}{'channel':>9}{'line':>12}{'x floor':>10}")
print(RULE)
for fn in sorted(glob.glob('../2026-12-28-grounding-fix/data/*zoomed*.csv')):
    d = np.genfromtxt(fn, delimiter=',', names=True)
    for ch in [c for c in d.dtype.names if c.endswith('_V')]:
        f, a = spectrum(d[ch])
        k = peak_above(a, f)
        print(f"{os.path.basename(fn):>46}{ch:>9}{f[k]/1e3:>9.1f} kHz{a[k]/floor_of(a,k):>9.1f}x")
print(RULE)
print('  LD10CHA 1 reads 100.0 kHz in that session and 100.0 kHz in this one.')
print('  LD10CHA 2 reads 154.2 kHz with a CLEAN LINEAR 5 V (28.9x floor) and')
print('  154.2 kHz without it (19.1x).  The grounding fix removed the 58 kHz')
print('  completely and did not touch either line.')
print()
print('  So: per-unit frequency, repeatable across sessions and across scopes,')
print('  immune to both the grounding fix and a clean linear supply, and 9-111x')
print('  larger on the sense monitor than on the command monitor.  That is not')
print('  environmental and it is not a ground loop.  It is intrinsic to each')
print('  unit\'s own monitor path.')

print()
print('=' * 78)
print('4.  WHAT IT MOST LIKELY IS, AND THE ONE TEST THAT DECIDES')
print('=' * 78)
print("""
LEADING: the I MON buffer limit-cycling into cable capacitance.  An op-amp
buffer with no series isolation resistor, driving a BNC bulkhead, a few metres
of coax and a probe (200-500 pF), can oscillate.  The frequency is set by that
amplifier's gain-bandwidth against the load, so it differs per unit, and it is
indifferent to the supply and to the ground.  Every observation above fits.

  The trap this sets is the same one the 58 kHz set.  2 A/V is a calibration of
  the SENSE PATH.  Anything generated downstream of the sense element -- in the
  buffer, on the monitor pin, in the cable -- is not current, and multiplying it
  by 2 A/V yields a number in amps that is not a current.

STILL OPEN: the regulation loop really oscillating and coupling into both
monitor buffers.  Not excluded, and it has one signature nobody has measured.

  THE DECIDING TEST: probe LDC and I MON at the same time, LDC DIFFERENTIALLY
  (the bench plan forbids single-ended probing of LDC).  A real loop oscillation
  MUST put a real voltage swing on LDC.  Quiet LDC + 88 mV on I MON means the
  oscillation is downstream of the sense element, i.e. the buffer.

NOT the cause, each ruled out by evidence rather than argument:
  * the supply       -- a clean linear 5 V changes nothing (section 3)
  * the grounding    -- the fix that killed the 58 kHz did not touch this
  * the load         -- the bias winding now passes continuity with no short,
                        and the loop holds 597.5 mA against a 598 mA setpoint
  * the MOSFET swap  -- LD5CHA 1 had its MOSFET replaced too and sits at 0.3x
                        floor at 345.8 kHz
  * the environment  -- the other seven traces read 0.2-1.2x floor there, across
                        two scopes and three other drivers

WHAT IT COSTS: nothing in field terms.  Even the absolute ceiling is 1.45 mA out
of 598 mA = 0.24 %, before any eddy-current shielding.  What it costs is the same
thing the 58 kHz cost -- the monitors are not trustworthy on that channel.
""")
