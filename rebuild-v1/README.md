# Car energy optimisation over undulating terrain (clean-room build)

> **Rebuild v1 (9 Dec 2026).** Built by a separate Claude Code session from [the brief](../briefs/original-method-brief.md) alone, with no access to my original code, the older rebuilds or this repo. It replaces the first rebuild from 25 Nov 2026, which was built from my memory of the project; that version is still in the git history (commit `b848726`). How it compares with my original code is on the [main page](../README.md).

This is an independent rebuild of the model and optimiser described in `../briefs/original-method-brief.md`, written from the brief alone. A car starts from rest and has to cover a route in a set time. The route is split into N equal sections with one throttle per section, and a two-level Nelder-Mead search looks for the section throttles that hit the time using the least energy. That result is then compared with a single constant throttle that hits the same time.

Choices the brief left open are in `DECISIONS.md`.

## Layout

```
carsim/            the package
  vehicle.py       car constants, torque/power curves, efficiency curve
  terrain.py       the four courses (one grade per 10 m)
  simulate.py      one simulation, the 10-step loop in section 4 of the brief
  optimise.py      inner and outer Nelder-Mead, fallback scan, supplementary scan
  plots.py         throttle/position, speed/time and saving/N plots
run.py             runs everything in section 7
tests/             pytest tests
demos/fragility.py short demonstrations of weak spots in the method
results/           everything the runs produced
```

## Running it

You need Python 3 with numpy, scipy, matplotlib and pytest.

```
python -m pytest tests          # 25 tests, under a second
python run.py --jobs 2          # every run; about 25 minutes on 2 cores
python run.py --runs B C_160    # just some runs
python demos/fragility.py       # the demonstrations
```

Options for `run.py`: `--g` (starting throttle, default 0.5), `--terrain-lookup start-only` (the accidental behaviour of the original script), and two fix switches that are off by default, `--upshift-units w` and `--no-reverse`. Use `--out` to send results somewhere other than `results/`.

Each run writes `results/<run>/results.json` (settings, then energy, time, throttles, simulation count, runtime and hit/miss for each N), `summary.md` and `summary.csv` (saving against N), a log, and, where something hit the target, plots of the best result. `results/summary.md` collects every table.

## Results

Saving is `1 − E_N / E_1` against the brief's N = 1 baseline from the same starting throttle. A dash means the target was missed (or the baseline was missed, so there's nothing to compare with). Simulation counts are the optimiser's calls for that N.

| Run | Start g | N=1 | N=2 | N=4 | N=8 | N=16 |
| --- | --- | --- | --- | --- | --- | --- |
| A, 1000 m, 75 s, flat | 0.5 | miss (21) | miss (323) | | | |
| | 0.99 (fallback) | miss (15) | miss (205) | | | |
| B, 2000 m, 200 s, flat | 0.5 | miss (27) | miss (363) | miss (533) | miss (1002) | |
| | 0.725 (fallback) | miss (10) | hit, no baseline (660) | hit, no baseline (1434) | hit, no baseline (5154) | |
| C, 1 mile, 130 s, flat | 0.5 | miss (20) | hit, no baseline (724) | hit, no baseline (1017) | miss (941) | miss (1697) |
| | 0.93 (fallback) | 0 % (16) | 25.3 % (767) | 29.1 % (1617) | 11.5 % (2004) | 6.1 % (5639) |
| C, 1 mile, 160 s, flat | 0.5 | miss (20) | hit, no baseline (772) | miss (586) | miss (941) | miss (1697) |
| | 0.78 (fallback) | 0 % (12) | 26.6 % (814) | 17.4 % (1335) | 7.3 % (2092) | 1.6 % (1669) |
| C, 1 mile, 200 s, flat | 0.5 | miss (20) | hit, no baseline (508) | hit, no baseline (819) | miss (941) | miss (1697) |
| | 0.645 (fallback) | 0 % (18) | 6.7 % (440) | 6.6 % (1208) | 5.7 % (1992) | 3.0 % (4051) |
| D, 1 mile, 160 s, 3 % uphill | 0.5 / 0.8 | miss | miss | miss | miss | |
| D, 1 mile, 160 s, 3 % downhill | 0.5 / 0.3 | miss | miss | miss | miss | |
| E, 10 km, 1100 s, mixed | 0.5 | 0 % (67) | 3.4 % (11,831) | 7.8 % (25,768) | 12.1 % (93,409) | |
| E_1000 (supplementary), 1000 s | 0.5 | miss | miss | miss | miss | |
| | 0.7 (fallback) | miss (19) | hit, no baseline (7176) | hit, no baseline (29,529) | hit, no baseline (81,601) | |

Energies, times and throttles are in each run's `summary.md` and `results.json`.

## Things that surprised me

**Several targets can't be met by this model at all.** With the gearbox exactly as described, the car changes up very early and spends most of its time in 6th gear at well under 1000 rpm. Its best time over 1000 m is about 95.6 s, so run A's 75 s is out of reach. On the 3 % climb its best mile is about 263 s, so 160 s is out of reach. Going downhill, even the lowest legal throttle (just over 0.1) covers the mile in about 134 s, so it can't be made to take 160 s. These aren't optimiser failures; no throttle setting gets there.

**The upshift test is the cause.** It compares full-load power in kW × 0.1 s with the step's energy in J, which is almost always true, so the only real condition is "the next gear still accelerates the car". With the power in W (the `--upshift-units w` switch) the car does a mile in about 53 s instead of 135 s, and the brief's targets would mostly need throttles below 0.1. So the brief's targets only make sense with the kW-vs-J behaviour, which suggests the original numbers came from that model too.

**Journey time jumps about with throttle.** Because of the gear changes, a small change in throttle can change the time by several seconds either way, and time isn't even monotonic in throttle (on the 2 km flat, 0.57 is slower than 0.50). The 0.1 s window around a target is often hit by only one to three isolated constant throttles in the whole range. This is why the inner search so often misses from the default g = 0.5: it starts in a local dip and stops there.

**The baseline is only as good as the inner search.** For run E (1100 s), the brief's baseline is a constant throttle of 0.585 at 5875 kJ. A fine scan of constant throttles finds that 0.409 also hits 1100 s, at 4983 kJ. Against that, every multi-section result for E uses *more* energy than a constant throttle, so the 12 % "saving" at N = 8 comes from a poor baseline rather than from varying the throttle. On the flat runs the fallback baseline is close to the best constant throttle, so those savings stand up.

**More sections doesn't mean more saving.** An 8 or 16-section answer could copy the best 4-section answer, but Nelder-Mead in 8-16 dimensions over this jagged surface stops early, so savings usually peak at N = 2 or 4 and then fall.

**Best results look sensible.** The best flat-road answers are "drive hard, then coast": for the 130 s mile at N = 4, throttles of about 0.97, 0.96, 0.89 and then 0.1 for the last quarter.

`results/fragility.txt` has short demonstrations of these and the smaller issues below.

## Smaller weak spots in the method

* If the car can't move (for example throttle 0.5 on the 3 % climb), speed is clamped at zero but the position update still goes backwards, and energy goes negative. Without clamping, a negative position would read the last terrain cell and the last throttle section through Python's negative indexing. This build clamps the indices; `--no-reverse` stops the backwards creep.
* The position step uses the new speed plus ½ a dt², which counts the acceleration twice (about 2 m too far over a mile at full throttle).
* The clock is built by adding 0.1 again and again; with a strict 0.1 s test, about half of all journeys that end exactly one step late would fail at random. This build allows 1e-9 s of slack.
* The outer search has one direction that does nothing (multiplying all ratios by the same number is undone by the inner scale).
* The energy is wheel work, drive force × distance, not fuel. The "efficiency" curve reduces the drive force rather than raising fuel use, so it doesn't enter the energy directly.
