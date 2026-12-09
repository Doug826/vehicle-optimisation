# The original university code

`uni-code/` is the project folder exactly as I found it in my OneDrive (Dec 2026). Nothing in it has been edited, renamed or tidied. It shows how the project developed:

| Folder | Stage |
| --- | --- |
| `Inital Car Model/` | First forward simulation of the car, then gradients |
| `Car (Gradient)/`, `Car (Throttle)/` | Terrain (flat, uphill, downhill, mixed) and throttle input |
| `Optimisation/Code/1. Initial Optimsation/` | Sweeping throttle by hand |
| `Optimisation/Code/2. Minimize function/` | Grid search, then Nelder-Mead on 1, 2 and N throttle inputs to hit a time |
| `Optimisation/Code/3. Minimise Energy/` | Energy minimisation, ending with the nested search in `New folder/power curve/` |
| `Optimisation/Plots*/` | Figures saved along the way (folder names are dates, e.g. `Plots 02.01`) |

## Which script is the final one

The files have no reliable dates, so I picked the final version by its contents. `uni-code/Optimisation/Code/3. Minimise Energy/New folder/power curve/investigation 2a.py` is the only script with everything in my account of the finished project:

* a 0.1 s time step;
* an outer Nelder-Mead over the throttle ratios of each section, with an inner Nelder-Mead that scales the whole profile to hit the target time;
* throttles kept strictly between 0.1 and 1, with a 1e10 penalty outside that or outside +/-0.1 s of the target;
* a gear check that predicts whether the next gear can still accelerate and would use less energy.

Earlier scripts use `basinhopping`, a 0.05 s step, or older gear logic. `project code (energy minimisation).txt` is a copy of an earlier version.

As found, the script is set to a 2 km route, a 200 s target, a single section and the flat course. I didn't find a saved copy of the settings behind the 34% in my write-up.

## How I ran it

[`run_original.py`](run_original.py) loads `investigation 2a.py` and runs its own functions (`simulate`, the gear checks and `timeObjective`) unchanged. Like the bottom of the original file, it only supplies the run settings: a 1-mile route, the target time, the number of sections and the course. It then runs the outer Nelder-Mead with the original's options (`xatol` 0.01, `fatol` 1000 J, starting from equal ratios).

I needed two workarounds to get results. Both are in the runner, not in the files:

1. **Starting throttle.** The original hard-codes a starting throttle of 0.5. From there its inner Nelder-Mead often gets stuck on the jumps that gear changes cause in the time curve. Asked for 160 s, it stops at about 222 s and every profile gets the penalty. By default the runner starts from the constant throttle that comes closest to the target instead (0.93, 0.78 and 0.645 for 130, 160 and 200 s). `--guess 0.5` runs it as written.
2. **Penalty return.** When a throttle leaves (0.1, 1), the inner `scaling()` returns a tuple `(1e10, None)` instead of a number, and scipy stops with an error. By default the runner changes that one line, in memory only, to return `1e10`, which is clearly what was meant. `--as-written-penalty` keeps the tuple: the runner then catches the error and scores the whole ratio vector as 1e10. That throws out any profile whose time match strays past full throttle along the way, which rules out most profiles with a section near full throttle and lowers the savings a lot. Those results are in `results/as-written-penalty/`.

## Things to know about the original model

* **It can't do a mile in 120 s.** The throttle multiplies the torque by an efficiency curve as well, so even full throttle only gives 18-78% of the engine's torque, depending on rpm. Full throttle (0.99) takes 122 s. I ran it at 130, 160 and 200 s instead.
* **Hills never act.** The gradient is looked up with `contUpdate(p_initial)`, but `p_initial` stays at 0 (the car's position is kept in `distance`). So every step uses the first terrain cell, and only the flat course or a constant slope give meaningful results. The mixed course also puts its hill at 2.5-7.5 km, past the end of a 1-mile route.
* Energy is wheel force × distance travelled, not engine shaft energy as in the rebuilds.
* The car is a 1144 kg, 6-speed model with a 92 kW / 170 N m engine. The rebuilds use the Fiesta 1.25 82 PS from Ford's 2012 press pack.

## Results (`results/`)

Flat mile, saving against the time-matched constant throttle (penalty fixed, start from the closest constant throttle):

| Target | N = 2 | N = 4 | N = 8 | N = 16 | Simulations (N = 16) |
| --- | --- | --- | --- | --- | --- |
| 130 s | 25.1% | 29.0% | 11.4% | 5.6% | 5,107 |
| 160 s | 26.5% | 17.3% | 13.6% | 2.1% | 2,813 |
| 200 s | 6.6% | 9.1% | 5.6% | 2.8% | 3,907 |

With the penalty as written (`results/as-written-penalty/`), the best savings are 16.9%, 20.6% and 9.1%.

More sections should never do worse than fewer, because a finer profile can copy a coarser one. These results get worse as N goes up, which shows the search stopping early rather than a real effect. The outer search ends as soon as an iteration improves by less than 1 kJ.

`results/brief-runs/` has the other runs from the [build brief](../briefs/original-method-brief.md), each from the default 0.5 start (`_g0.5`) and from the closest constant throttle (`_gscan`). 1 km in 75 s can't be reached at all: the fastest this model covers 1 km is about 95 s, so the saved 1 km / 75 s plots in `uni-code/Optimisation/Code/3. Minimise Energy/Results/` probably come from an earlier version of the model. The uphill mile isn't there, because the original loops forever once the car stalls on the hill (it has no time limit).

Each JSON file has the energy, final throttles, journey time, simulation count and runtime for every N. To re-run (about 1-2 minutes each):

```powershell
python run_original.py "uni-code/Optimisation/Code/3. Minimise Energy/New folder/power curve/investigation 2a.py" results/flat_160.json --target 160
```
